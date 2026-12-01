"""Checks of the governance axis against figures computed independently from the raw 2026 file.

The reference figures were computed with a scratch script that reads the CSV directly, without the code
of the repository. They need the survey files: uv run python get_data.py
"""
from functools import cache

import pandas as pd

from logic import common, data, governance as g


@cache
def population():
    return data.load_respondents(2026)


def check_mistakes_reference():
    """AI users who answered Disruption: 9,759 (all countries), Plausible but wrong code 70.7%; France 323, 68.1%."""
    table, n = g.mistakes(population())
    assert n == 9759
    assert table.iloc[0]["option"] == "Plausible but wrong code" and table.iloc[0]["respondents"] == 6898
    assert round(100 * g.share_of(table, g.PLAUSIBLE_WRONG), 1) == 70.7
    assert round(100 * table.iloc[1]["share"], 1) == 56.2          # Hard-to-review generated code
    table_fr, n_fr = g.mistakes(g.filter_selection(population(), "France"))
    assert n_fr == 323
    assert round(100 * g.share_of(table_fr, g.PLAUSIBLE_WRONG), 1) == 68.1


def check_checks_reference():
    """AI users who answered AIWorkNext: 11,163; Run it locally 8,609 (77.1%); Use as-is 1,017 (9.1%)."""
    table, n = g.checks(population())
    assert n == 11163
    assert g.share_of(table, "Run it locally") == 8609 / 11163
    assert round(100 * g.share_of(table, "Use as-is"), 1) == 9.1
    assert table.set_index("option").loc["I do not use AI tools.", "respondents"] == 154


def check_policy_reference():
    """Respondents in work who answered AIUse: 12,620; 'Measured in performance' 1,321 (10.5%)."""
    table, n = g.policies(population())
    assert n == 12620
    assert table.set_index("policy").loc["Measured in performance", "respondents"] == 1321
    assert round(100 * g.share_of(table, "Measured in performance", "policy"), 1) == 10.5
    assert table["respondents"].sum() == n
    france, n_france = g.policies(g.filter_selection(population(), "France"))
    assert n_france >= 100 and france["share"].notna().all()  # a policy few chose keeps its share when n is large


def check_policy_by_size_reference():
    """Answered AIUse and gave the size: 12,359; 'Fewer than 20' answered 3,150, 'Measured' among them 116."""
    table, n = g.policy_by_size(population())
    assert n == 12359
    small = table[(table["org_size"] == "Fewer than 20") & (table["policy"] == "Measured in performance")]
    assert small["respondents"].iloc[0] == 3150
    assert round(100 * small["share"].iloc[0], 1) == round(100 * 116 / 3150, 1)
    per_size = table.groupby("org_size")["share"].sum()
    assert ((per_size - 1).abs() < 1e-9).all()


def check_policy_by_size_matrix():
    """The matrix of policy by size has the same shares as the long table, in the order of the scales."""
    table, n = g.policy_by_size(population())
    matrix, sizes = g.policy_by_size_matrix(table)
    assert matrix.shape == (7, 4)
    assert list(matrix.index) == list(g.POLICY_LABELS.values()) and list(matrix.columns) == list(common.ORG_SIZE_GROUPS)
    assert sizes.sum() == n and sizes["Fewer than 20"] == 3150
    assert round(100 * matrix.loc["Measured in performance", "Fewer than 20"], 1) == round(100 * 116 / 3150, 1)
    assert ((matrix.sum() - 1).abs() < 1e-9).all()       # each size group adds up to 100%
    empty_matrix, empty_sizes = g.policy_by_size_matrix(g.policy_by_size(population().iloc[0:0])[0])
    assert empty_matrix.isna().all().all() and (empty_sizes == 0).all()   # nobody answered: no share, never 0


def check_check_by_group_reference():
    """Use as-is among AI users who gave their policy: 'Measured in performance' 13.5% on 1,229 respondents."""
    by_policy = g.check_by_group(population(), "Use as-is", "policy")[0].set_index("group")
    assert by_policy.loc["Measured in performance", "respondents"] == 1229
    assert round(100 * by_policy.loc["Measured in performance", "share"], 1) == 13.5
    assert by_policy.loc["Optional, left to individuals", "respondents"] == 3062
    assert round(100 * by_policy.loc["Optional, left to individuals", "share"], 1) == 7.9


def check_tables_add_up():
    """Single-answer counts add up to n; group counts add up to the respondents who gave the grouping answer."""
    table, n = g.policies(population())
    assert table["respondents"].sum() == n
    users = g.ai_users(population())
    groups, n_groups = g.check_by_group(population(), "Run it locally", "org_size")
    expected = (users["AIWorkNext"].notna() & users["org_size_group"].notna()).sum()
    assert groups["respondents"].sum() == expected == n_groups
    assert ((groups["share"].dropna() >= 0) & (groups["share"].dropna() <= 1)).all()


def check_filters_are_filters():
    """A filter returns a subset; an empty selection is no filter; the table received is untouched."""
    base = population()
    before = len(base)
    france = g.filter_selection(base, "France")
    assert len(france) == 661 and set(france.index) <= set(base.index)
    measured = g.filter_selection(base, policies=("Measured in performance",))
    assert set(measured["AIUse"]) == {"My organization measures or evaluates AI use as part of employee or team performance"}
    assert len(g.filter_selection(base)) == len(base)
    assert len(base) == before


def check_empty_and_tiny_selections():
    """An empty selection gives no share (NaN, never 0) and does not fail; a tiny one is flagged, not drawn."""
    empty = g.filter_selection(population(), "France", org_sizes=("Fewer than 20",), policies=("Not sure",),
                               experience=("20 years or more",))
    table, n = g.mistakes(empty)
    assert n < common.MIN_RESPONDENTS
    assert table["share"].isna().all() or table.empty
    assert g.top_mistake_claim_holds(table, n) is False
    by_group, _ = g.check_by_group(empty, "Use as-is", "policy")
    assert not by_group["enough"].any() and by_group["share"].isna().all()
    assert g.policy_by_size(empty)[1] < common.MIN_RESPONDENTS


def check_claim_only_when_it_holds():
    """The title claim is true on the default view and in France, false below 100 respondents."""
    table, n = g.mistakes(population())
    assert g.top_mistake_claim_holds(table, n)
    table_fr, n_fr = g.mistakes(g.filter_selection(population(), "France"))
    assert g.top_mistake_claim_holds(table_fr, n_fr)
    assert not g.top_mistake_claim_holds(table, 99)


def main():
    """Run every check of this module, print one line each, return how many passed."""
    checks = [value for name, value in globals().items() if name.startswith("check_")]
    for check in checks:
        check()
        print(f"  ok  {check.__name__}: {check.__doc__.splitlines()[0]}")
    return len(checks)


if __name__ == "__main__":
    main()
