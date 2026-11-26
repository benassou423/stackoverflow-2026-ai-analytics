"""Filters and share computations shared by every page. No Streamlit inside.

Every table of shares comes with the number of respondents who answered the question,
because that number is the population of the figure.
"""
import pandas as pd

# Below this number of respondents, a share is not drawn. For a share near 50% on n respondents,
# the margin is about 2 * sqrt(0.5 * 0.5 / n): +/- 10 points at n = 100, the widest we accept
# when comparing groups (see docs/FRAMING.md).
MIN_RESPONDENTS = 100

ALL_COUNTRIES = "All countries"
COUNTRY_CHOICES = [ALL_COUNTRIES, "France"]

# Years of professional experience (WorkExp), in the order shown to the reader.
EXPERIENCE_BANDS = ["Under 5 years", "5 to 9 years", "10 to 19 years", "20 years or more"]
EXPERIENCE_EDGES = [0, 5, 10, 20, float("inf")]       # [0, 5) [5, 10) [10, 20) [20, inf)

# Organisation size (OrgSize): the nine answers of the survey grouped in four. "I don’t know"
# belongs to no group (typographic apostrophe, as in the data).
ORG_SIZE_GROUPS = {
    "Fewer than 20": ["Just me - I am a freelancer, sole proprietor, etc.", "Less than 20 employees"],
    "20 to 499": ["20 to 99 employees", "100 to 499 employees"],
    "500 to 4,999": ["500 to 999 employees", "1,000 to 4,999 employees"],
    "5,000 or more": ["5,000 to 9,999 employees", "10,000 or more employees"],
}

# Order of the groups of a column, for the tables returned by share_by_group.
GROUP_ORDER = {"experience_band": EXPERIENCE_BANDS, "org_size_group": list(ORG_SIZE_GROUPS)}

# Answers of the 2026 survey that several pages rely on.
NON_USER = "I don’t use AI tools"                          # AISelect (typographic apostrophe)
CODING_ASSISTANT = "AI coding assistants or coding agents"  # AISelect
TRUST_IMPORTANT = "I trust it for many tasks, including important work decisions"   # AITrust
TRUST_VERIFY = "I trust it when I can easily verify the output"                     # AITrust


def filter_respondents(respondents: pd.DataFrame, countries: str = ALL_COUNTRIES,
                       org_sizes=(), experience=(), roles=()) -> pd.DataFrame:
    """The respondents who match every filter. An empty selection (org_sizes, experience, roles)
    means no filter on that column. Returns a subset; the table received is never modified.
    The roles filter needs the Role column, which only the 2026 table has."""
    if countries not in COUNTRY_CHOICES:
        raise ValueError(f"countries must be one of {COUNTRY_CHOICES}, not {countries!r}")
    keep = pd.Series(True, index=respondents.index)
    if countries == "France":
        keep &= respondents["in_france"]
    if len(org_sizes):
        keep &= respondents["org_size_group"].isin(org_sizes)
    if len(experience):
        keep &= respondents["experience_band"].isin(experience)
    if len(roles):
        keep &= respondents["Role"].isin(roles)
    return respondents[keep]


def selected(respondents: pd.DataFrame, column: str, option: str) -> pd.Series:
    """For a multiple-answer column (options separated by ";"): true when the respondent ticked
    exactly this option. The index holds only the respondents who answered the question, so the
    length of the result is the number of respondents who answered. "Google" does not match "Google AI"."""
    answers = respondents[column].dropna()
    return answers.str.split(";").apply(lambda options: option in options).astype(bool)


def single_choice_shares(respondents: pd.DataFrame, column: str, order=None):
    """Shares of a single-answer column, among the respondents who answered it.
    Returns (table, n): the table has the columns answer, respondents, share (between 0 and 1);
    n is the number of respondents who answered. With order, the table has one row per answer of
    the list, in that order, including answers nobody gave (0 respondents); other answers are left
    out of the table but stay in n. When n is 0 the shares are NaN, never 0."""
    answers = respondents[column].dropna()
    n = len(answers)
    counts = answers.value_counts()
    if order is not None:
        counts = counts.reindex(order, fill_value=0)
    table = pd.DataFrame({"answer": counts.index.astype(str), "respondents": counts.to_numpy(dtype=int)})
    table["share"] = table["respondents"] / n if n else float("nan")
    return table, n


def multi_choice_shares(respondents: pd.DataFrame, column: str):
    """Shares of each option of a multiple-answer column, among the respondents who answered it
    (the shares add up to more than 1: a respondent ticks several options). Returns (table, n):
    the table has the columns option, respondents, share, most ticked first; n is the number of
    respondents who answered. When n is 0 the table is empty."""
    answers = respondents[column].dropna()
    n = len(answers)
    counts = answers.str.split(";").explode().value_counts()
    counts = counts[counts.index != ""]
    table = pd.DataFrame({"option": counts.index.astype(str), "respondents": counts.to_numpy(dtype=int)})
    table["share"] = table["respondents"] / n if n else float("nan")
    return table, n


def share_by_group(respondents: pd.DataFrame, flag: pd.Series, by: str) -> pd.DataFrame:
    """Share of respondents with flag true, for each value of the column `by`.
    flag is a boolean Series with a missing value for the respondents who did not answer; they
    are not counted. Returns one row per group present in the table, with the columns group,
    respondents (those who answered), share (NaN when nobody answered, never 0) and enough
    (true when respondents >= MIN_RESPONDENTS: a share with enough false must not be drawn).
    Known groups (experience_band, org_size_group) come in their natural order, others sorted."""
    pairs = pd.DataFrame({"group": respondents[by], "flag": flag.astype("boolean")}).dropna()
    present = respondents[by].dropna().unique().tolist()
    order = [g for g in GROUP_ORDER.get(by, sorted(present)) if g in present]
    per_group = pairs.groupby("group")["flag"].agg(respondents="size", share="mean")
    table = per_group.reindex(order)
    table["respondents"] = table["respondents"].fillna(0).astype(int)
    table["share"] = table["share"].astype(float)
    table["enough"] = table["respondents"] >= MIN_RESPONDENTS
    return table.rename_axis("group").reset_index()
