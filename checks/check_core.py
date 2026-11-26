"""Checks of the common core against the figures computed independently from the raw files.

They need the survey files: uv run python get_data.py
"""
import tempfile
from functools import cache
from pathlib import Path

import pandas as pd

from logic import common, dashboard, data, harmonise


@cache
def population(year=2026):
    return data.load_respondents(year)


def pct(share):
    """A share as a percentage with one decimal, as printed in docs/FRAMING.md."""
    return round(100 * share, 1)


def check_population_sizes():
    """2026: 24,866 respondents in work, 661 in France; 2025: 40,458 and 1,190."""
    assert len(population()) == 24866
    assert population().in_france.sum() == 661
    assert len(population(2025)) == 40458
    assert population(2025).in_france.sum() == 1190
    assert set(population().year) == {2026} and set(population(2025).year) == {2025}


def check_funnel():
    """The funnel starts at the 30,903 answers of the file and ends at the questions answered."""
    funnel = data.population_funnel()
    assert funnel["respondents"].tolist() == [30903, 24866, 14159, 12099]
    assert funnel["removed"].tolist() == [0, 6037, 10707, 2060]
    assert funnel["respondents"].iloc[0] - funnel["removed"].sum() == funnel["respondents"].iloc[-1]
    assert data.population_funnel(2025)["respondents"].tolist() == [49191, 40458, 28632]


def check_columns_read():
    """Every column named for the app exists in the 2026 file; only these are in the table."""
    header = pd.read_csv(data.DATA_DIR / "survey_2026.csv", nrows=0).columns
    assert set(data.COLUMNS_2026) <= set(header)
    assert set(data.COLUMNS_2026) <= set(population().columns)
    assert len(data.COLUMNS_2026) == len(set(data.COLUMNS_2026))


def check_derived_columns():
    """Derived columns only hold the documented values."""
    for year in (2026, 2025):
        table = population(year)
        assert set(table["experience_band"].dropna()) <= set(common.EXPERIENCE_BANDS)
        assert set(table["org_size_group"].dropna()) <= set(common.ORG_SIZE_GROUPS)
        assert table["in_france"].dtype == bool
    assert population()["uses_ai"].isna().equals(population()["AISelect"].isna())
    assert population(2025)["uses_ai"].notna().sum() == 28632


def check_dashboard_all_countries():
    """The indicators of docs/FRAMING.md, all countries."""
    k = dashboard.compute_kpis(population())
    assert k["n_respondents"] == 24866
    assert (k["n_ai_answered"], pct(k["share_uses_ai"]), pct(k["share_coding_assistant"])) == (14159, 86.7, 71.3)
    assert (k["n_assistant_users"], pct(k["share_daily"])) == (10099, 75.0)
    assert k["n_daily_answered"] == 10041
    assert (k["n_trust_answered"], pct(k["share_trust_important"]), pct(k["share_trust_verify"])) == (12099, 6.8, 48.6)


def check_dashboard_france():
    """The indicators of docs/FRAMING.md, France."""
    k = dashboard.compute_kpis(common.filter_respondents(population(), "France"))
    assert k["n_respondents"] == 661
    assert (k["n_ai_answered"], pct(k["share_uses_ai"]), pct(k["share_coding_assistant"])) == (535, 77.9, 62.6)
    assert pct(k["share_daily"]) == 72.5
    assert (k["n_trust_answered"], pct(k["share_trust_important"]), pct(k["share_trust_verify"])) == (412, 5.6, 48.5)


def check_key_figure_table():
    """Four rows, from adoption to trust, each with the n of its question; the claim holds."""
    table = dashboard.adoption_trust_gap(population())
    assert table["label"].tolist()[-1] == dashboard.KEY_BAR
    assert table["n"].tolist() == [14159, 14159, 12099, 12099]
    assert table["share"].round(3).tolist() == [0.867, 0.713, 0.486, 0.068]
    assert dashboard.claim_holds(dashboard.compute_kpis(population()))


def check_year_comparison():
    """The three harmonised indicators of 2025 and 2026, with their n (attitude and complex tasks: AI users only)."""
    table = dashboard.compare_years(population(), population(2025)).set_index("indicator")
    expected = {
        "Uses at least one AI tool": (86.7, 14159, 80.0, 28632),
        "Favourable attitude towards AI tools": (63.5, 12186, 73.5, 22716),
        "Handles complex tasks well or good": (56.0, 12120, 35.8, 22630),
    }
    assert list(table.index) == list(expected)
    for name, (share_2026, n_2026, share_2025, n_2025) in expected.items():
        row = table.loc[name]
        assert (pct(row["share_2026"]), row["n_2026"]) == (share_2026, n_2026), name
        assert (pct(row["share_2025"]), row["n_2025"]) == (share_2025, n_2025), name
        assert row["enough_2026"] and row["enough_2025"] and row["limit"]
        assert abs(row["change"] - (row["share_2026"] - row["share_2025"])) < 1e-12


def check_comparison_same_population():
    """The attitude and complex-tasks questions are compared among AI users: 2026 asked only them."""
    for column in ("AISentiment", "AIComplex"):
        assert population()[column][population()["uses_ai"] == False].notna().sum() == 0
        assert population(2025)[column][population(2025)["uses_ai"] == False].notna().sum() > 5000
    table = dashboard.compare_years(population(), population(2025)).set_index("indicator")
    assert table.loc["Favourable attitude towards AI tools", "change"] < 0       # not +2.0 points
    assert table.loc["Handles complex tasks well or good", "change"] > 0.2


def check_year_comparison_partial():
    """When only some indicators have enough respondents, the others have a missing change (NaN)."""
    selection = [common.filter_respondents(population(y), "France", experience=["5 to 9 years"]) for y in (2026, 2025)]
    table = dashboard.compare_years(*selection)
    assert table["enough_2026"].tolist() == [True, False, False] and table["enough_2025"].all()
    assert table["change"].notna().tolist() == [True, False, False]
    assert table["change"].dtype == float


def check_harmonised_2025():
    """The 2025 table has the 2026 column names, the 2026 labels and the 2026 vendors."""
    table, vendors_2026 = population(2025), population(2026)
    assert {"uses_ai", "AISentiment", "AIComplex", "LLMHaveWorkedWith"} <= set(table.columns)
    assert not {"AISelect", "AISent", "AIModelsHaveWorkedWith"} & set(table.columns)
    assert set(table["AISentiment"].dropna()) <= set(vendors_2026["AISentiment"].dropna())
    assert set(table["AIComplex"].dropna()) == set(vendors_2026["AIComplex"].dropna())
    labels_2025 = set(";".join(table["LLMHaveWorkedWith"].dropna()).split(";")) - {""}
    labels_2026 = set(";".join(vendors_2026["LLMHaveWorkedWith"].dropna()).split(";"))
    assert labels_2025 <= labels_2026 and len(labels_2025) == 11
    assert set(harmonise.VENDOR_OF_FAMILY.values()) == labels_2025
    assert len(harmonise.COMPARISONS) == 4


def check_filters_are_filters():
    """A filter returns a subset, an empty selection is no filter, the table received is untouched."""
    table = population()
    before = table.copy()
    assert common.filter_respondents(table).index.equals(table.index)
    assert common.filter_respondents(table, "All countries", [], [], []).index.equals(table.index)
    small = common.filter_respondents(table, "France", ["20 to 499"], ["10 to 19 years"])
    assert 0 < len(small) < 661 and set(small.index) <= set(table.index)
    assert small["in_france"].all() and (small["org_size_group"] == "20 to 499").all()
    assert (small["experience_band"] == "10 to 19 years").all()
    assert table.equals(before)
    sizes = [len(common.filter_respondents(table, org_sizes=[g])) for g in common.ORG_SIZE_GROUPS]
    assert sum(sizes) == table["org_size_group"].notna().sum()
    bands = [len(common.filter_respondents(table, experience=[b])) for b in common.EXPERIENCE_BANDS]
    assert sum(bands) == table["experience_band"].notna().sum()
    two_sizes = common.filter_respondents(table, org_sizes=["Fewer than 20", "20 to 499"])
    assert len(two_sizes) == sizes[0] + sizes[1]
    try:
        common.filter_respondents(table, "Germany")
        raise AssertionError("an unknown country must be refused")
    except ValueError:
        pass


def check_selected_is_exact():
    """An option matches exactly after splitting on ";", never as a substring."""
    answers = pd.DataFrame({"tools": ["Google AI;OpenAI", "Google", None, "OpenAI;Google;xAI", "Goo"]})
    assert common.selected(answers, "tools", "Google").to_dict() == {0: False, 1: True, 3: True, 4: False}
    assert common.selected(answers, "tools", "Google AI").to_dict() == {0: True, 1: False, 3: False, 4: False}
    assert len(common.selected(answers, "tools", "Google")) == 4         # those who answered


def check_tables_add_up():
    """Counts add up to n, shares of a single-answer question to 1, shares of a group are real shares."""
    table = population()
    trust, n = common.single_choice_shares(table, "AITrust")
    assert n == 12099 and trust["respondents"].sum() == n and abs(trust["share"].sum() - 1) < 1e-9
    ordered, n_ordered = common.single_choice_shares(table, "AITrust", [common.TRUST_IMPORTANT, "nobody said this"])
    assert n_ordered == n and ordered["respondents"].tolist() == [(table["AITrust"] == common.TRUST_IMPORTANT).sum(), 0]
    options, n_tools = common.multi_choice_shares(table, "AISelect")
    assert n_tools == 14159 and options["respondents"].max() <= n_tools
    assert options["share"].is_monotonic_decreasing
    assert options.set_index("option").loc[common.CODING_ASSISTANT, "respondents"] == 10099
    flag = table["uses_ai"]
    by_size = common.share_by_group(table, flag, "org_size_group")
    assert by_size["group"].tolist() == list(common.ORG_SIZE_GROUPS)
    both = table["org_size_group"].notna() & flag.notna()
    assert by_size["respondents"].sum() == both.sum()
    assert by_size["share"].between(0, 1).all() and by_size["enough"].all()
    rebuilt = (by_size["share"] * by_size["respondents"]).sum() / by_size["respondents"].sum()
    assert abs(rebuilt - flag[both].astype(float).mean()) < 1e-9


def check_empty_and_tiny_selections():
    """An empty selection gives None or NaN (never 0) and does not fail; a tiny one is flagged."""
    empty = population().iloc[0:0]
    k = dashboard.compute_kpis(empty)
    assert k["n_respondents"] == 0 and k["share_uses_ai"] is None and k["share_daily"] is None
    assert k["share_trust_important"] is None and not dashboard.claim_holds(k)
    assert dashboard.adoption_trust_gap(empty)["share"].isna().all()
    assert common.single_choice_shares(empty, "AITrust", [common.TRUST_IMPORTANT])[0]["share"].isna().all()
    assert common.multi_choice_shares(empty, "AISelect")[1] == 0
    assert common.share_by_group(empty, empty["uses_ai"], "org_size_group").empty
    assert common.filter_respondents(empty, "France", ["20 to 499"]).empty
    compared = dashboard.compare_years(empty, population(2025).iloc[0:0])
    assert compared["share_2026"].isna().all() and not compared["enough_2025"].any()
    assert compared["change"].isna().all()
    nobody = common.filter_respondents(population(), "France", ["5,000 or more"], ["Under 5 years"])
    assert 0 <= len(nobody) < common.MIN_RESPONDENTS
    tiny = dashboard.compute_kpis(nobody)
    assert tiny["n_ai_answered"] <= len(nobody) < common.MIN_RESPONDENTS
    assert not dashboard.claim_holds(tiny), "the message is never claimed on fewer than 100 respondents"
    by_band = common.share_by_group(common.filter_respondents(population(), "France"),
                                    population()["uses_ai"], "experience_band")
    assert not by_band["enough"].all(), "France is too small for some bands: they must be flagged"


def check_download_without_network():
    """download_data fetches only the missing files, never overwrites, leaves no temporary file."""
    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder) / "source.csv"
        source.write_text("a,b\n1,2\n")
        target = Path(folder) / "data"
        files = {"one.csv": source.as_uri(), "two.csv": source.as_uri()}
        assert data.missing_files(target, files) == ["one.csv", "two.csv"]
        (target.mkdir() or target / "one.csv").write_text("already there")
        assert data.download_data(target, files) == ["two.csv"]
        assert (target / "one.csv").read_text() == "already there"
        assert (target / "two.csv").read_text() == "a,b\n1,2\n"
        assert data.download_data(target, files) == []
        broken = {"three.csv": (Path(folder) / "does_not_exist.csv").as_uri()}
        try:
            data.download_data(target, broken)
            raise AssertionError("a failed download must raise")
        except OSError:
            pass
        assert sorted(p.name for p in target.iterdir()) == ["one.csv", "two.csv"]


def main():
    """Run every check of this module, print one line each, return how many passed."""
    checks = [value for name, value in globals().items() if name.startswith("check_")]
    for check in checks:
        check()
        print(f"  ok  {check.__name__}: {check.__doc__.splitlines()[0]}")
    return len(checks)


if __name__ == "__main__":
    main()
