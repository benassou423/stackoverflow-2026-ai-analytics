"""Checks of the Trust axis against figures computed independently from the raw survey files
(a scratch script that counts the answers of the CSV with pandas, without calling logic/trust.py).

They need the survey files: uv run python get_data.py
"""
import math
from functools import cache

from logic import common, data, trust


# Survey table loaded once (cached); 2026 by default.
@cache
def population(year=2026):
    return data.load_respondents(year)


def pct(share):
    """A share as a percentage with one decimal."""
    return round(100 * share, 1)


def counts(table):
    """The respondents of a table of shares as {answer: respondents}."""
    return dict(zip(table["answer"], table["respondents"]))


# Reference numbers: counted from the raw CSV by a separate script that does not call logic/trust.py,
# so a bug in the app code cannot hide itself in the checks.
# Reference counts of AITrust, in the order of the ladder then "Not sure".
ALL_COUNTS = [1480, 1872, 5881, 2004, 822, 40]          # n = 12,099
FRANCE_COUNTS = [69, 57, 200, 61, 23, 2]                # n = 412
DAILY_COUNTS = [621, 908, 3593, 1633, 729, 6]           # n = 7,490

# Reference (n, respondents for whom the indicator is true) of each indicator, by group.
BY_FREQUENCY = {
    "Favourable attitude towards AI tools": {"Daily": (7539, 5636), "Weekly": (1942, 985), "Monthly or Infrequent": (514, 163)},
    "Trusts AI output for many tasks": {"Daily": (7490, 2362), "Weekly": (1927, 212), "Monthly or Infrequent": (512, 33)},
    "Handles complex tasks well or good": {"Daily": (7501, 5223), "Weekly": (1931, 782), "Monthly or Infrequent": (512, 117)},
}
BY_EXPERIENCE = {      # first and last band
    "Favourable attitude towards AI tools": {"Under 5 years": (1744, 947), "20 years or more": (3957, 2796)},
    "Trusts AI output for many tasks": {"Under 5 years": (1722, 351), "20 years or more": (3932, 961)},
    "Handles complex tasks well or good": {"Under 5 years": (1733, 876), "20 years or more": (3939, 2315)},
}
BY_ORG_SIZE = {        # first group
    "Favourable attitude towards AI tools": {"Fewer than 20": (2999, 1989)},
    "Trusts AI output for many tasks": {"Fewer than 20": (2977, 767)},
    "Handles complex tasks well or good": {"Fewer than 20": (2983, 1775)},
}


def check_who_was_asked():
    """Nobody who does not use an AI tool answered the trust, attitude or complex-tasks question;
    12,279 respondents in work use one, 12,099 of them answered the trust question."""
    table = population()
    # uses_ai can be missing; a missing value counts as not a user.
    users = table["uses_ai"].fillna(False).astype(bool)
    assert users.sum() == 12279
    # Non-users have no answer: this confirms the three questions were asked to users only.
    for column in ("AITrust", "AISentiment", "AIComplex"):
        assert table.loc[~users, column].notna().sum() == 0, column
    assert table.loc[users, "AITrust"].notna().sum() == 12099
    # AIAvoid is different: it was also asked to non-users.
    assert table["AIAvoid"].notna().sum() == 12388
    assert table.loc[~users, "AIAvoid"].notna().sum() == 1807         # 1,752 non-users and 55 who skipped AISelect


def check_ladder_all_countries():
    """The six answers of AITrust, with the counts of the raw file; the shares add up to one."""
    # Order of the answers, counts against the raw file, and shares adding up to one.
    table, n = trust.trust_ladder(population())
    assert n == 12099
    assert table["answer"].tolist() == trust.TRUST_LADDER + [trust.NOT_SURE]
    assert table["respondents"].tolist() == ALL_COUNTS
    assert table["respondents"].sum() == n and abs(table["share"].sum() - 1) < 1e-12
    assert table["label"].notna().all()


def check_ladder_france_and_frequency():
    """France (412) and daily users (7,490), counted from the raw file."""
    table, n = trust.trust_ladder(common.filter_respondents(population(), "France"))
    assert (n, table["respondents"].tolist()) == (412, FRANCE_COUNTS)
    table, n = trust.trust_ladder(trust.filter_by_frequency(population(), ["Daily"]))
    assert (n, table["respondents"].tolist()) == (7490, DAILY_COUNTS)


def check_summary_and_claim():
    """The figures of the finding, all countries and France; the claim holds for both."""
    k = trust.ladder_summary(population())
    assert k["n"] == 12099
    # 6.8 / 76.3 / 23.4 / 48.6 are the percentages of the ladder table in docs/axes/trust.md.
    assert (pct(k["share_top"]), pct(k["share_verify_or_less"]), pct(k["share_many_tasks"]), pct(k["share_verify"])) == (6.8, 76.3, 23.4, 48.6)
    # First three rungs + two top rungs = everybody except 'Not sure' (40 respondents).
    assert abs(k["share_verify_or_less"] + k["share_many_tasks"] - (1 - 40 / 12099)) < 1e-12
    assert trust.claim_holds(k)
    france = trust.ladder_summary(common.filter_respondents(population(), "France"))
    assert france["n"] == 412
    assert (pct(france["share_top"]), pct(france["share_verify_or_less"]), pct(france["share_many_tasks"])) == (5.6, 79.1, 20.4)
    assert trust.claim_holds(france)


def check_claim_rule():
    """The claim fails when the top rung is common, when no majority stops at verification, or when n is small."""
    # One valid case, then each assert breaks one condition of the claim.
    base = {"n": 500, "share_top": 0.07, "share_verify_or_less": 0.76}
    assert trust.claim_holds(base)
    assert not trust.claim_holds({**base, "share_top": 0.30})
    assert not trust.claim_holds({**base, "share_verify_or_less": 0.40})
    assert not trust.claim_holds({**base, "n": 99})
    assert not trust.claim_holds({"n": 0, "share_top": None, "share_verify_or_less": None})


def check_frequency_filter():
    """The filter behaves like a filter: empty keeps all, it keeps a subset, choices add up, it is
    matched exactly, and the table received is not modified."""
    table = population()
    # Keep a copy to prove the filter does not modify the table it receives.
    before = table["AIFreq_1"].copy()
    assert len(trust.filter_by_frequency(table)) == len(table)
    sizes = {f: len(trust.filter_by_frequency(table, [f])) for f in trust.FREQUENCY_CHOICES}
    # Counts of AIFreq_1 among respondents in work, not only among those who answered the trust question.
    assert sizes == {"Daily": 7577, "Weekly": 1948, "Monthly or Infrequent": 516}
    assert len(trust.filter_by_frequency(table, ["Daily", "Weekly"])) == 7577 + 1948
    assert len(trust.filter_by_frequency(table, trust.FREQUENCY_CHOICES)) == 10041
    # Exact match: 'Monthly' is not 'Monthly or Infrequent'.
    assert len(trust.filter_by_frequency(table, ["Monthly"])) == 0           # not "Monthly or Infrequent"
    assert len(trust.filter_by_frequency(table, ["daily"])) == 0
    assert table["AIFreq_1"].equals(before)
    france = common.filter_respondents(table, "France")
    assert len(trust.filter_by_frequency(france, ["Weekly"])) < len(france)
    both, n = trust.trust_ladder(trust.filter_by_frequency(france, ["Weekly"]))      # France and weekly: 69
    assert n == 69 and both["respondents"].tolist()[:5] == [14, 11, 37, 6, 1]


def check_other_filters_on_the_ladder():
    """Experience and organisation size of the shared filter change the ladder as in the raw file."""
    table = population()
    ladder, n = trust.trust_ladder(common.filter_respondents(table, experience=["20 years or more"]))
    assert (n, ladder["respondents"].tolist()) == (3932, [454, 500, 2006, 618, 343, 11])
    ladder, n = trust.trust_ladder(common.filter_respondents(table, org_sizes=["5,000 or more"]))
    assert (n, ladder["respondents"].tolist()) == (2435, [317, 386, 1182, 383, 156, 11])
    ladder, n = trust.trust_ladder(common.filter_respondents(table, experience=["5 to 9 years"]))
    assert (n, ladder["respondents"].tolist()) == (2256, [291, 386, 1058, 403, 111, 7])


def check_indicators_by_group():
    """Each indicator by frequency, experience and organisation size, against the raw counts; the
    indicators are matched on exact answers (the two top rungs make 2,826 of 12,099)."""
    for dimension, reference in [("AIFreq_1", BY_FREQUENCY), ("experience_band", BY_EXPERIENCE), ("org_size_group", BY_ORG_SIZE)]:
        # For each dimension: n and number of true answers against the raw counts.
        for indicator, groups in reference.items():
            table, n = trust.indicator_by_group(population(), indicator, dimension)
            assert n == table["respondents"].sum()
            rows = table.set_index("group")
            for group, (answered, true) in groups.items():
                assert rows.loc[group, "respondents"] == answered, (indicator, group)
                # share x n gives back the number of respondents for whom the indicator is true.
                assert round(rows.loc[group, "share"] * answered) == true, (indicator, group)
                assert rows.loc[group, "enough"]
    table, n = trust.indicator_by_group(population(), "Trusts AI output for many tasks", "AIFreq_1")
    # Groups come in natural order and trust falls from daily to infrequent users.
    assert table["group"].tolist() == trust.FREQUENCY_CHOICES                  # from daily to infrequent
    assert table["share"].is_monotonic_decreasing
    table, _ = trust.indicator_by_group(population(), "Favourable attitude towards AI tools", "experience_band")
    assert table["group"].tolist() == common.EXPERIENCE_BANDS


def check_groups_below_the_minimum():
    """France and weekly users: 69 respondents, the group is kept in the table with enough false."""
    france = common.filter_respondents(population(), "France")
    # France: weekly users are 69 respondents, under 100, so 'enough' is false but the group stays in the table.
    table, n = trust.indicator_by_group(france, "Trusts AI output for many tasks", "AIFreq_1")
    rows = table.set_index("group")
    assert rows["respondents"].tolist() == [rows.loc["Daily", "respondents"], 69, rows.loc["Monthly or Infrequent", "respondents"]]
    assert rows.loc["Weekly", "respondents"] == 69 and not rows.loc["Weekly", "enough"]
    assert rows.loc["Daily", "enough"] and not rows.loc["Monthly or Infrequent", "enough"]
    assert n == rows["respondents"].sum()


def check_avoid_reasons():
    """The seven answers of AIAvoid, all countries and France, counted from the raw file."""
    table, n = trust.avoid_reasons(population())
    assert n == 12388 and table["respondents"].sum() == n
    assert table["respondents"].tolist() == [5470, 1961, 1718, 1639, 1007, 308, 285]
    assert table["answer"].iloc[0] == "I do not avoid using AI at work or school"
    table, n = trust.avoid_reasons(common.filter_respondents(population(), "France"))
    assert n == 483 and counts(table)["Environmental concerns"] == 92 and counts(table)["Moral or ethical concerns"] == 88
    assert table["respondents"].sum() == n


def check_compare_attitude():
    """The six levels in both years among AI users, with the 2025 labels renamed: counts from the raw files."""
    table, n_2026, n_2025 = trust.compare_attitude(population(), population(2025))
    assert (n_2026, n_2025) == (12186, 22716)
    assert table["level"].tolist() == trust.SENTIMENT_LEVELS
    assert table["respondents_2026"].tolist() == [4039, 3698, 1770, 1749, 823, 107]
    assert table["respondents_2025"].tolist() == [6588, 10118, 3748, 1581, 467, 214]
    assert abs(table["share_2026"].sum() - 1) < 1e-12 and abs(table["share_2025"].sum() - 1) < 1e-12
    france = [common.filter_respondents(population(y), "France") for y in (2026, 2025)]
    table, n_2026, n_2025 = trust.compare_attitude(*france)
    assert n_2025 == 825 and n_2026 == 416
    assert table["respondents_2025"].tolist() == [231, 351, 121, 82, 22, 18]


def check_compare_indicators():
    """Favourable attitude and complex tasks in both years, among AI users, all countries and France."""
    table = trust.compare_indicators(population(), population(2025))
    assert table["indicator"].tolist() == ["Favourable attitude towards AI tools", "Handles complex tasks well or good"]
    first, second = table.iloc[0], table.iloc[1]
    assert (pct(first["share_2026"]), first["n_2026"], pct(first["share_2025"]), first["n_2025"]) == (63.5, 12186, 73.5, 22716)
    assert (pct(second["share_2026"]), second["n_2026"], pct(second["share_2025"]), second["n_2025"]) == (56.0, 12120, 35.8, 22630)
    assert first["change"] < 0 < second["change"]
    france = trust.compare_indicators(*(common.filter_respondents(population(y), "France") for y in (2026, 2025)))
    assert (pct(france.loc[0, "share_2026"]), france.loc[0, "n_2026"], pct(france.loc[0, "share_2025"]), france.loc[0, "n_2025"]) == (56.0, 416, 70.5, 825)
    assert (pct(france.loc[1, "share_2026"]), france.loc[1, "n_2026"], pct(france.loc[1, "share_2025"]), france.loc[1, "n_2025"]) == (54.4, 412, 31.1, 824)
    senior = trust.compare_indicators(*(common.filter_respondents(population(y), experience=["20 years or more"]) for y in (2026, 2025)))
    assert (pct(senior.loc[0, "share_2026"]), senior.loc[0, "n_2026"], pct(senior.loc[0, "share_2025"]), senior.loc[0, "n_2025"]) == (70.7, 3957, 74.0, 5850)


def check_empty_and_tiny_selections():
    """An empty selection and a selection of 30 respondents do not fail: n is 0 or small, shares are
    NaN or None (never 0), and no group is enough."""
    # An empty table and a 30-row table must never crash or give a 0% share.
    empty, tiny = population().iloc[:0], population().head(30)
    for selection in (empty, tiny):
        ladder, n = trust.trust_ladder(selection)
        assert n <= 30 and len(ladder) == 6
        summary = trust.ladder_summary(selection)
        assert not trust.claim_holds(summary)
        for indicator in trust.INDICATORS:
            for by in trust.DIMENSIONS.values():
                table, n_groups = trust.indicator_by_group(selection, indicator, by)
                assert not table["enough"].any() and n_groups == table["respondents"].sum()
        assert trust.avoid_reasons(selection)[1] <= 30
        assert len(trust.filter_by_frequency(selection, ["Daily"])) <= 30
        trust.compare_attitude(selection, selection)
        trust.compare_indicators(selection, selection)
    ladder, n = trust.trust_ladder(empty)
    assert n == 0 and ladder["share"].isna().all()
    assert all(value is None for key, value in trust.ladder_summary(empty).items() if key != "n")
    table, n = trust.indicator_by_group(empty, "Trusts AI output for many tasks", "AIFreq_1")
    assert n == 0 and table.empty
    attitude, n_2026, n_2025 = trust.compare_attitude(empty, empty)
    assert (n_2026, n_2025) == (0, 0) and attitude["share_2026"].isna().all()
    assert all(math.isnan(change) for change in trust.compare_indicators(empty, empty)["change"])


def main():
    """Run every check of this module, print one line each, return how many passed."""
    # Every function named check_* is run, so a new check is picked up without registering it.
    checks = [value for name, value in globals().items() if name.startswith("check_")]
    for check in checks:
        check()
        print(f"  ok  {check.__name__}: {check.__doc__.splitlines()[0]}")
    return len(checks)


if __name__ == "__main__":
    main()
