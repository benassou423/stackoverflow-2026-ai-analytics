"""Files, download, population and derived columns. No Streamlit inside.

The survey files are downloaded once into data/ (never committed). load_respondents reads
only the columns the app uses and keeps the respondents in work.
Check it without the app:  uv run python -c "from logic import data; print(len(data.load_respondents()))"
"""
import os
from pathlib import Path
from urllib.request import urlretrieve

import pandas as pd

from logic import common, harmonise

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# The archive of the survey on GitHub. Always the "media" link: the "raw" link of a file stored
# with Git LFS returns a small pointer text, not the data.
ARCHIVE = "https://media.githubusercontent.com/media/StackExchange/Survey/main/packages/archive"
FILES = {
    "survey_2026.csv": f"{ARCHIVE}/2026/survey_results_public.csv",
    "schema_2026.csv": f"{ARCHIVE}/2026/survey_results_schema.csv",
    "survey_2025.csv": f"{ARCHIVE}/2025/results.csv",
    "schema_2025.csv": f"{ARCHIVE}/2025/schema.csv",
}

IN_WORK = ["Employed", "Independent contractor, freelancer, or self-employed"]

# Columns of the 2026 file the app reads: the respondent, the filters, and every question named
# in docs/FRAMING.md for the dashboard and the five axes.
COLUMNS_2026 = (
    ["ResponseId", "Employment", "Country", "WorkExp", "OrgSize", "Role", "Age", "ICorPM", "Industry"]
    + ["AISelect", "AIDaily", "AITrust", "AISentiment", "AIComplex", "AIAvoid"]
    + [f"AIFreq_{i}" for i in range(1, 5)]
    + ["AICodeAgentHaveWorkedWith", "AICodeAgentWantToUseNext6Months", "AICodeAgentAdmired"]
    + ["LLMHaveWorkedWith", "LLMWantToWorkWith", "LLMUsedInAgents", "LLMAdmired"]
    + ["AIWorkCurrentlyUse", "AIWorkExpectMore", "AIWorkExpectLess", "AIWorkDoNotPlanToUse",
       "AIWorkNotInWorkflow", "AIWorkNext"]
    + [f"AIImpact_{i}" for i in range(1, 8)]
    + [f"AISat_{i}" for i in range(1, 8)]
    + ["Disruption", "AIUse", "AITry", "AIToken", "AIAdopt"]
)

# Columns of the 2025 file: only what is compared (see docs/HARMONISATION.md).
COLUMNS_2025 = ["ResponseId", "Employment", "Country", "WorkExp", "OrgSize",
                "AISelect", "AISent", "AIComplex", "AIModelsHaveWorkedWith"]

# Steps of the population funnel, by year: (label, column that must be answered).
FUNNEL_QUESTIONS = {
    2026: [("Answered the AI tools question (AISelect)", "AISelect"),
           ("Answered the trust question (AITrust)", "AITrust")],
    2025: [("Answered the AI tools question (AISelect)", "AISelect")],
}


def missing_files(data_dir: Path = DATA_DIR, files: dict = FILES) -> list[str]:
    """The names of the files of the list that are not in the folder yet."""
    return [name for name in files if not (data_dir / name).exists()]


def download_data(data_dir: Path = DATA_DIR, files: dict = FILES) -> list[str]:
    """Download the files that are missing and return their names. A file already there is never
    downloaded again. Each file is written under a temporary name and renamed at the end, so that
    an interrupted download is never mistaken for a complete file."""
    data_dir.mkdir(parents=True, exist_ok=True)
    downloaded = []
    for name in missing_files(data_dir, files):
        temporary = data_dir / f"{name}.part"
        try:
            urlretrieve(files[name], temporary)
            os.replace(temporary, data_dir / name)
        finally:
            temporary.unlink(missing_ok=True)       # nothing left behind after a failure
        downloaded.append(name)
    return downloaded


def _uses_ai_2026(aiselect: pd.Series) -> pd.Series:
    """True unless the only answer is "I don’t use AI tools"; missing when not answered.
    The respondents who ticked it together with a kind of tool count as users: they named a tool."""
    only_non_user = aiselect.str.split(";").apply(lambda options: options == [common.NON_USER])
    return (~only_non_user).where(aiselect.notna()).astype("boolean")


def _add_derived_columns(table: pd.DataFrame, year: int) -> pd.DataFrame:
    """year, in_france, experience_band and org_size_group, built the same way for both years."""
    table["year"] = year
    table["in_france"] = table["Country"] == "France"          # false when the country is missing
    table["experience_band"] = pd.cut(table["WorkExp"], common.EXPERIENCE_EDGES, right=False,
                                      labels=common.EXPERIENCE_BANDS).astype("object")
    group_of = {answer: group for group, answers in common.ORG_SIZE_GROUPS.items() for answer in answers}
    table["org_size_group"] = table["OrgSize"].map(group_of)
    return table


def load_respondents(year: int = 2026, data_dir: Path = DATA_DIR) -> pd.DataFrame:
    """The respondents in work of the year, one row per respondent, with the derived columns
    year, in_france, experience_band, org_size_group and uses_ai (true, false, or missing when
    AISelect was not answered). The 2025 table goes through harmonise.harmonise_2025, so that
    what is compared has the same column names in both years."""
    if year == 2026:
        table = pd.read_csv(data_dir / "survey_2026.csv", usecols=COLUMNS_2026)
    elif year == 2025:
        table = pd.read_csv(data_dir / "survey_2025.csv", usecols=COLUMNS_2025)
    else:
        raise ValueError("year must be 2026 or 2025")
    table = table[table["Employment"].isin(IN_WORK)].copy()
    if year == 2026:
        table["uses_ai"] = _uses_ai_2026(table["AISelect"])
    else:
        table = harmonise.harmonise_2025(table)
    return _add_derived_columns(table, year).reset_index(drop=True)


def population_funnel(year: int = 2026, data_dir: Path = DATA_DIR) -> pd.DataFrame:
    """How many respondents each condition of the population removes, step by step: all the answers
    of the file, in work, then those who answered each question of FUNNEL_QUESTIONS.
    Columns: step, respondents (left after the step), removed."""
    columns = ["Employment"] + [column for _, column in FUNNEL_QUESTIONS[year]]
    survey = pd.read_csv(data_dir / f"survey_{year}.csv", usecols=columns)
    steps = [("All the answers of the file", survey)]
    survey = survey[survey["Employment"].isin(IN_WORK)]
    steps.append(("In work (employed, or independent contractor, freelancer, self-employed)", survey))
    for label, column in FUNNEL_QUESTIONS[year]:
        survey = survey[survey[column].notna()]
        steps.append((label, survey))
    table = pd.DataFrame({"step": [s for s, _ in steps], "respondents": [len(t) for _, t in steps]})
    table["removed"] = (-table["respondents"].diff()).fillna(0).astype(int)
    return table
