"""Checks of the Adoption axis against figures computed independently from the raw survey files
(a scratch script that counts the answers of the CSV with pandas, without calling logic/adoption.py).

They need the survey files: uv run python get_data.py
"""
import math
from functools import cache

from logic import adoption, common, data

CODING, CHAT, AGENTS, INTERNAL = adoption.KINDS


@cache
def population(year=2026):
    # loaded once per year: every check reuses the same table
    return data.load_respondents(year)


def pct(share):
    """A share as a percentage with one decimal."""
    return round(100 * share, 1)


def counts(table, key):
    """The respondents of a table as {key: respondents}."""
    return dict(zip(table[key], table["respondents"]))


# Reference (n, respondents who use the kind) by group, counted from the raw file by an independent script.
CODING_BY_EXPERIENCE = {"Under 5 years": (2076, 1301), "5 to 9 years": (2622, 1869),
                        "10 to 19 years": (4692, 3546), "20 years or more": (4608, 3304)}
INTERNAL_BY_ORG_SIZE = {"Fewer than 20": (3581, 431), "20 to 499": (4907, 797),
                        "500 to 4,999": (2565, 614), "5,000 or more": (2812, 1026)}
CHAT_BY_AGE = {"18-24 years old": (1062, 661), "25-34 years old": (4352, 2757), "35-44 years old": (4682, 3067),
               "45-54 years old": (2511, 1671), "55-64 years old": (1141, 715), "65 years or older": (291, 158)}
CODING_BY_ROLE = {"Developer, full-stack": (4356, 3210), "Developer, back-end": (2135, 1648),
                  "Architect, software or solutions": (1187, 962), "AI/ML engineer": (231, 194)}
# The 12 most frequent roles, in order (the ones the page draws).
TOP_ROLES = ["Developer, full-stack", "Developer, back-end", "Architect, software or solutions",
             "Developer, desktop or enterprise applications", "Developer, embedded applications or devices",
             "Developer, front-end", "Developer, mobile", "Engineering manager", "DevOps engineer or professional",
             "Academic researcher", "Data engineer", "AI/ML engineer"]
# Reference (n, respondents who use at least one tool) by group, both years.
COMPARE_EXPERIENCE = {"Under 5 years": ((2076, 1764), (4969, 4202)), "5 to 9 years": ((2622, 2282), (6100, 5050)),
                      "10 to 19 years": ((4692, 4137), (9121, 7345)), "20 years or more": ((4608, 3981), (7874, 5878))}
COMPARE_ORG_SIZE = {"Fewer than 20": ((3581, 3026), (5204, 4223)), "20 to 499": ((4907, 4310), (9860, 8042)),
                    "500 to 4,999": ((2565, 2269), (5075, 4035)), "5,000 or more": ((2812, 2471), (5096, 3997))}


def check_who_was_asked():
    """AISelect: 14,159 answered, 1,880 of them use no tool; a frequency was only asked to those who ticked
    the kind (10,041, 9,052, 4,076, 2,869 answered); AIDaily only to daily users of some kind."""
    table = population()
    options = table["AISelect"].dropna().str.split(";")
    assert len(options) == 14159
    for kind, column, n in zip(adoption.KINDS, ("AIFreq_1", "AIFreq_2", "AIFreq_3", "AIFreq_4"),
                               (10041, 9052, 4076, 2869)):
        ticked = common.selected(table, "AISelect", kind)
        # nobody answered the frequency of a kind without having ticked it
        assert table.loc[~table.index.isin(ticked[ticked].index), column].notna().sum() == 0
        assert table[column].notna().sum() == n
    frequencies = table[[f"AIFreq_{i}" for i in range(1, 5)]]
    # nobody answered AIDaily without using at least one kind every day
    assert table.loc[~(frequencies == "Daily").any(axis=1), "AIDaily"].notna().sum() == 0
    assert table["AIDaily"].notna().sum() == 9420


def check_kind_shares():
    """The four kinds, all countries and France, with the counts of the raw file; an option is matched exactly."""
    table, n = adoption.kind_shares(population())
    assert n == 14159 and table["kind"].tolist() == adoption.KINDS
    assert table["respondents"].tolist() == [10099, 9096, 4121, 2905]
    assert [pct(s) for s in table["share"]] == [71.3, 64.2, 29.1, 20.5]
    table, n = adoption.kind_shares(common.filter_respondents(population(), "France"))
    assert n == 535 and table["respondents"].tolist() == [335, 289, 102, 89]
    assert [pct(s) for s in table["share"]] == [62.6, 54.0, 19.1, 16.6]
    # an answer that looks like a kind without being equal to it is not counted (no substring test)
    answers = population().head(300).copy()
    answers["AISelect"] = "AI coding assistants or coding agents plus"        # not an option
    assert adoption.kind_shares(answers)[0]["respondents"].sum() == 0


def check_summary_and_claim():
    """Several kinds (59.1%, France 48.8%) and the claim, which holds for all countries and for France."""
    figures = adoption.summary(population())
    assert figures["n"] == 14159 and abs(figures["share_several"] - 8368 / 14159) < 1e-12
    assert pct(figures["share_several"]) == 59.1
    assert adoption.claim_holds(figures)
    france = adoption.summary(common.filter_respondents(population(), "France"))
    assert france["n"] == 535 and pct(france["share_several"]) == 48.8
    assert adoption.claim_holds(france)
    senior = adoption.summary(common.filter_respondents(population(), "France", experience=["20 years or more"]))
    assert senior["n"] == 146 and abs(senior["share_of"][CODING] - 99 / 146) < 1e-12


def check_claim_rule():
    """The claim fails when a mainstream kind is under half, a minority kind reaches half, or n is small."""
    base = {"n": 500, "share_of": {CODING: 0.7, CHAT: 0.6, AGENTS: 0.3, INTERNAL: 0.2}, "share_several": 0.5}
    assert adoption.claim_holds(base)
    assert not adoption.claim_holds({**base, "share_of": {**base["share_of"], CHAT: 0.49}})
    assert not adoption.claim_holds({**base, "share_of": {**base["share_of"], AGENTS: 0.5}})
    assert not adoption.claim_holds({**base, "n": 99})
    assert not adoption.claim_holds({"n": 0, "share_of": {k: None for k in adoption.KINDS}, "share_several": None})


def check_filters_behave_like_filters():
    """Roles: 27 options with at least 100 respondents; an empty choice keeps all, a choice keeps a subset,
    two choices add up (603 respondents answered AISelect), the table received is not modified."""
    table = population()
    options = adoption.role_options(table)
    assert len(options) == 27 and options == sorted(options)
    assert all((table.loc[table["AISelect"].notna(), "Role"] == role).sum() >= 100 for role in options)
    before = table["Role"].copy()
    assert len(common.filter_respondents(table, roles=[])) == len(table)
    two = common.filter_respondents(table, roles=["AI/ML engineer", "Engineering manager"])
    assert adoption.kind_shares(two)[0]["respondents"].tolist() == [510, 444, 280, 219]
    assert adoption.kind_shares(two)[1] == 603
    assert len(common.filter_respondents(table, roles=["Developer"])) == 0              # exact match
    assert table["Role"].equals(before)


def check_adoption_by_group():
    """The share of a kind by experience, organisation size, age and role equals the raw counts; groups are
    in their natural order, 'Prefer not to say' is no age group, groups under 100 are not drawn."""
    for kind, by, reference in ((CODING, "experience_band", CODING_BY_EXPERIENCE),
                                (INTERNAL, "org_size_group", INTERNAL_BY_ORG_SIZE), (CHAT, "Age", CHAT_BY_AGE)):
        table, n = adoption.adoption_by_group(population(), kind, by)
        assert n == table["respondents"].sum()
        for row in table.itertuples():
            if row.group in reference:
                assert (row.respondents, round(row.share * row.respondents)) == reference[row.group], row.group
    table, n = adoption.adoption_by_group(population(), CODING, "experience_band")
    assert table["group"].tolist() == common.EXPERIENCE_BANDS and n == 13998 and table["drawn"].all()
    table, n = adoption.adoption_by_group(population(), INTERNAL, "org_size_group")
    assert table["group"].tolist() == list(common.ORG_SIZE_GROUPS) and n == 13865
    table, n = adoption.adoption_by_group(population(), CHAT, "Age")
    assert table["group"].tolist() == adoption.AGE_ORDER and n == 14086
    assert table["drawn"].tolist() == [False] + [True] * 6                              # under 18: 47 respondents
    table, n = adoption.adoption_by_group(population(), CODING, "Role")
    assert n == 14135 and table["group"].head(12).tolist() == TOP_ROLES
    assert table["drawn"].sum() == 12 and table["enough"].sum() == 27
    for row in table.itertuples():
        if row.group in CODING_BY_ROLE:
            assert (row.respondents, round(row.share * row.respondents)) == CODING_BY_ROLE[row.group]
    # France: the band "under 5 years" (74 respondents) is under the minimum
    france, n = adoption.adoption_by_group(common.filter_respondents(population(), "France"), CODING, "experience_band")
    assert france["respondents"].tolist() == [74, 122, 188, 146] and france["enough"].tolist() == [False, True, True, True]
    assert round(france.loc[3, "share"] * 146) == 99


def check_frequency_and_workday():
    """Frequency of each kind among those who ticked it and answered; the workday among daily users of the
    kind who answered AIDaily (all countries and France)."""
    for kind, daily, weekly, rare in ((CODING, 7577, 1948, 516), (CHAT, 6007, 2435, 610),
                                      (AGENTS, 2650, 1031, 395), (INTERNAL, 1384, 880, 605)):
        table, n = adoption.frequency_of_kind(population(), kind)
        assert table["answer"].tolist() == adoption.FREQUENCY_ORDER
        assert table["respondents"].tolist() == [daily, weekly, rare] and n == daily + weekly + rare
        assert abs(table["share"].sum() - 1) < 1e-12
    table, n = adoption.workday_of_daily_users(population(), CODING)
    assert n == 7532 and table["respondents"].tolist() == [237, 548, 1739, 2091, 2917]
    table, n = adoption.workday_of_daily_users(population(), INTERNAL)
    assert n == 1378 and table["respondents"].tolist() == [43, 80, 273, 312, 670]
    france = common.filter_respondents(population(), "France")
    table, n = adoption.frequency_of_kind(france, CODING)
    assert n == 335 and table["respondents"].tolist() == [243, 71, 21]
    table, n = adoption.frequency_of_kind(france, INTERNAL)
    assert n == 89 and table["respondents"].tolist() == [36, 23, 30]
    table, n = adoption.workday_of_daily_users(france, CODING)
    assert n == 242 and table["respondents"].tolist() == [10, 23, 64, 59, 86]


def check_compare_with_2025():
    """The share using at least one tool in both years, by experience and by organisation size, with the n of
    each year, equals the raw counts; a change is given only when both years have 100 respondents."""
    for by, reference in (("experience_band", COMPARE_EXPERIENCE), ("org_size_group", COMPARE_ORG_SIZE)):
        table, n_2026, n_2025 = adoption.compare_uses_ai(population(), population(2025), by)
        assert table["group"].tolist() == common.GROUP_ORDER[by]
        assert n_2026 == sum(r[0][0] for r in reference.values()) and n_2025 == sum(r[1][0] for r in reference.values())
        for row in table.itertuples():
            (n26, k26), (n25, k25) = reference[row.group]
            assert (row.respondents_2026, round(row.share_2026 * n26), row.respondents_2025, round(row.share_2025 * n25)) \
                == (n26, k26, n25, k25)
            assert abs(row.change - (k26 / n26 - k25 / n25)) < 1e-12
    # France: "under 5 years" has 74 respondents in 2026, so no change is shown for that group
    table, n_2026, n_2025 = adoption.compare_uses_ai(common.filter_respondents(population(), "France"),
                                                     common.filter_respondents(population(2025), "France"),
                                                     "experience_band")
    assert table["respondents_2026"].tolist() == [74, 122, 188, 146] and n_2026 == 530 and n_2025 == 1139
    assert math.isnan(table.loc[0, "change"]) and not math.isnan(table.loc[1, "change"])
    assert round(table.loc[3, "share_2026"] * 146) == 118 and round(table.loc[3, "share_2025"] * 302) == 209


def check_tables_add_up():
    """Frequencies add up to one, a group table never counts more than the respondents who answered, and a
    share is never above one."""
    table = population()
    for kind in adoption.KINDS:
        by_group, n = adoption.adoption_by_group(table, kind, "org_size_group")
        assert n <= adoption.kind_shares(table)[1] and by_group["share"].between(0, 1).all()
    shares, n = adoption.kind_shares(table)
    assert shares["respondents"].max() <= n and shares["share"].between(0, 1).all()


def check_empty_and_tiny_selections():
    """An empty selection and a selection of 30 respondents do not fail: n is 0 or small, shares are NaN or
    None (never 0), no claim, no group is enough."""
    empty, tiny = population().iloc[:0], population().head(30)
    for selection in (empty, tiny):
        shares, n = adoption.kind_shares(selection)
        assert n <= 30 and len(shares) == 4
        assert not adoption.claim_holds(adoption.summary(selection))
        for kind in adoption.KINDS:
            for by in adoption.DIMENSIONS.values():
                table, n_groups = adoption.adoption_by_group(selection, kind, by)
                assert not table["enough"].any() and not table["drawn"].any() and n_groups == table["respondents"].sum()
            assert adoption.frequency_of_kind(selection, kind)[1] <= 30
            assert adoption.workday_of_daily_users(selection, kind)[1] <= 30
        for by in adoption.COMPARE_DIMENSIONS.values():
            adoption.compare_uses_ai(selection, selection, by)
    # empty case: n = 0, every share is NaN or None, never 0
    shares, n = adoption.kind_shares(empty)
    assert n == 0 and shares["share"].isna().all()
    figures = adoption.summary(empty)
    assert figures["share_several"] is None and all(v is None for v in figures["share_of"].values())
    table, n_2026, n_2025 = adoption.compare_uses_ai(empty, empty, "org_size_group")
    assert (n_2026, n_2025) == (0, 0) and table["share_2026"].isna().all() and table["change"].isna().all()
    assert adoption.role_options(empty) == []


def main():
    """Run every check of this module, print one line each, return how many passed."""
    # every object of the module whose name starts with check_ is a check
    checks = [value for name, value in globals().items() if name.startswith("check_")]
    for check in checks:
        check()
        print(f"  ok  {check.__name__}: {check.__doc__.splitlines()[0]}")
    return len(checks)


if __name__ == "__main__":
    main()
