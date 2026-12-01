"""Checks of the Use cases axis against figures computed independently from the raw survey file
(a scratch script that counts the answers of the CSV with pandas, without calling logic/usecases.py).

They need the survey files: uv run python get_data.py
"""
import math
from functools import cache

from logic import common, data, usecases

FAMILIAR = "Generating code in a familiar area"
EMAILS = "Writing emails, messages, summaries, or other communication"
PRODUCTION = "Deploying, operating, or troubleshooting production systems"
COLUMNS = list(usecases.MATRIX)          # current, more, less, no_plan, not_in_workflow


# Load the population once for all the checks of this module.
@cache
def population():
    return data.load_respondents(2026)


def counts_of(table, task):
    """(respondents who placed the task, [count in each of the five columns]) from task_table."""
    row = table.set_index("task").loc[task]
    return int(row["respondents"]), [int(row[f"{key}_n"]) for key in COLUMNS]


# Reference: (answered the matrix, {task: (placed it, counts in the five columns)}), from the raw CSV.
REFERENCE = {
    "all": (10711, {FAMILIAR: (10415, [7460, 3274, 708, 844, 179]),
                    EMAILS: (9915, [2300, 2102, 788, 4674, 932]),
                    PRODUCTION: (9819, [1930, 2326, 695, 3670, 1988])}),
    "france": (359, {FAMILIAR: (354, [251, 92, 21, 50, 7]),
                     EMAILS: (340, [69, 64, 25, 180, 33]),
                     PRODUCTION: (337, [48, 63, 22, 130, 95])}),
    "backend": (1660, {FAMILIAR: (1616, [1183, 517, 106, 131, 12]),
                       EMAILS: (1519, [319, 289, 124, 750, 175]),
                       PRODUCTION: (1519, [289, 353, 84, 625, 281])}),
    "20plus": (3529, {FAMILIAR: (3430, [2520, 1101, 177, 212, 67]),
                      EMAILS: (3248, [691, 728, 228, 1555, 297]),
                      PRODUCTION: (3206, [618, 872, 202, 1123, 627])}),
    "france_fullstack": (116, {FAMILIAR: (114, [77, 32, 4, 20, 3]),
                               EMAILS: (114, [22, 21, 2, 63, 16]),
                               PRODUCTION: (111, [16, 17, 2, 44, 37])}),
    "backend_or_manager": (1972, {FAMILIAR: (1924, [1431, 622, 113, 142, 24])}),
}


# The selections the reference figures were counted on, built with the filters of the app.
def selections():
    p = population()
    return {
        "all": p,
        "france": common.filter_respondents(p, "France"),
        "backend": common.filter_respondents(p, roles=["Developer, back-end"]),
        "20plus": common.filter_respondents(p, experience=["20 years or more"]),
        "france_fullstack": common.filter_respondents(p, "France", roles=["Developer, full-stack"]),
        "backend_or_manager": common.filter_respondents(p, roles=["Developer, back-end", "Engineering manager"]),
    }


def check_who_was_asked():
    """Nobody who does not use an AI tool answered the task matrix, the usefulness or the satisfaction
    question; 10,711 of the 12,279 AI users answered the matrix."""
    table = population()
    users = table["uses_ai"].fillna(False).astype(bool)
    for columns in (list(usecases.MATRIX.values()), list(usecases.IMPACT_COLUMN.values()),
                    list(usecases.SATISFACTION_COLUMN.values())):
        assert table.loc[~users, columns].notna().sum().sum() == 0
    assert len(usecases.answered_matrix(table)) == 10711 == users[usecases.answered_matrix(table).index].sum()


def check_task_in_several_columns():
    """A task can sit in several columns for one respondent: 3,314 respondents put a task both in "currently
    use" and "expect to use more", so the five shares of a task add up to more than 1."""
    answered = usecases.answered_matrix(population())
    both = 0
    for current, more in zip(answered["AIWorkCurrentlyUse"].fillna(""), answered["AIWorkExpectMore"].fillna("")):
        both += bool((set(current.split(";")) & set(more.split(";"))) - {""})
    assert both == 3314
    table, _ = usecases.task_table(population())
    assert (table[COLUMNS].sum(axis=1) > 1 + 1e-9).all()


def check_task_table_against_the_raw_file():
    """The counts of three tasks for all countries, France, back-end developers, 20 years or more, France and
    full-stack, back-end or engineering managers."""
    for name, selection in selections().items():
        table, n = usecases.task_table(selection)
        expected_n, tasks = REFERENCE[name]
        assert n == expected_n, name
        for task, expected in tasks.items():
            assert counts_of(table, task) == expected, (name, task)


def check_tables_add_up():
    """19 tasks with their short labels; each share is its count over the respondents who placed the task;
    no task is placed by more respondents than answered the matrix; the table is sorted by current use."""
    table, n = usecases.task_table(population())
    assert len(table) == 19 and set(table["task"]) == set(usecases.TASKS)
    assert table["label"].tolist() == [usecases.TASKS[t] for t in table["task"]]
    assert len(set(table["label"])) == 19
    for key in COLUMNS:
        assert ((table[f"{key}_n"] / table["respondents"] - table[key]).abs() < 1e-12).all()
    assert (table["respondents"] <= n).all() and table["enough"].all()
    assert table["current"].is_monotonic_decreasing
    useful, n_useful = usecases.usefulness_by_activity(population())
    assert (useful["answered"] == useful["respondents"] + useful["not_applicable"]).all()
    for activity in usecases.ACTIVITIES:
        for question in ("usefulness", "satisfaction"):
            answers, n_answers = usecases.activity_answers(population(), activity, question)
            assert answers["respondents"].sum() == n_answers and abs(answers["share"].sum() - 1) < 1e-12


def check_summary_and_claim():
    """The figures of the finding, all countries and France; the claim holds for both."""
    for name, (share_used, share_out, current_out, n_out, more) in {
            "all": (7460 / 10415, 4674 / 9915, 2300 / 9915, 9915, 5),
            "france": (251 / 354, 180 / 340, 69 / 340, 340, 5)}.items():
        figures = usecases.summary(selections()[name])
        assert figures["top_used"] == FAMILIAR and figures["top_ruled_out"] == EMAILS, name
        assert abs(figures["share_top_used"] - share_used) < 1e-12
        assert abs(figures["share_ruled_out"] - share_out) < 1e-12
        assert abs(figures["current_of_ruled_out"] - current_out) < 1e-12
        assert figures["n_ruled_out"] == n_out and figures["ruled_out_more"] == more
        assert figures["most_ruled_out"] == [EMAILS, PRODUCTION]
        assert set(figures["most_used"]) <= set(usecases.CODE_TASKS)
        assert usecases.claim_holds(figures), name


def check_no_ranking_on_a_few_tasks():
    """France and 20 years or more: 102 respondents answered the matrix but only 3 tasks were placed by at least
    100, so no task is named as the most used or ruled out (emails, 98, would be the most ruled out)."""
    figures = usecases.summary(common.filter_respondents(population(), "France", experience=["20 years or more"]))
    assert figures["n"] == 102 and figures["tasks_enough"] == 3
    assert figures["top_used"] is None and figures["top_ruled_out"] is None and figures["ruled_out_more"] is None
    assert figures["most_used"] == [] and not usecases.claim_holds(figures)
    table, _ = usecases.task_table(common.filter_respondents(population(), "France", experience=["20 years or more"]))
    assert counts_of(table, EMAILS)[0] == 98 and counts_of(table, EMAILS)[1][3] == 48


def check_claim_rule():
    """The claim fails when a top task is not about code, when the most ruled-out tasks are others, when
    they are used more than ruled out, or when n is small."""
    base = usecases.summary(population())
    assert usecases.claim_holds(base)
    assert not usecases.claim_holds({**base, "most_used": [FAMILIAR, "Writing or improving tests", EMAILS]})
    assert not usecases.claim_holds({**base, "most_ruled_out": [EMAILS, "Product, UX, or visual design"]})
    assert not usecases.claim_holds({**base, "claim_tasks_ruled_out_more": False})
    assert not usecases.claim_holds({**base, "n": 99})


def check_tasks_shown():
    """The figure takes in turn the most used and the most ruled-out tasks: with 4 shown, the two most used
    and the two most ruled out; the tasks named by the claim are drawn from 5 tasks on; 19 shows them all."""
    table, _ = usecases.task_table(population())
    figures = usecases.summary(population())
    four = usecases.tasks_shown(table, 4)["task"].tolist()
    assert four == [FAMILIAR, "Debugging, troubleshooting, or refactoring code", EMAILS, PRODUCTION]
    for count in range(5, 20):
        shown = usecases.tasks_shown(table, count)
        assert len(shown) == count and shown["current"].is_monotonic_decreasing
        assert set(usecases.named_tasks(figures)) <= set(shown["task"])
    assert not set(usecases.named_tasks(figures)) <= set(four)
    assert set(usecases.tasks_shown(table, 19)["task"]) == set(usecases.TASKS)


def check_usefulness_and_satisfaction():
    """Usefulness and satisfaction counted from the raw file, all countries and France; "Not applicable" is
    left out of the denominator of the useful share only."""
    expected = {"all": ([5266, 8189, 6981, 7907, 7103, 6391, 3689], [8827, 10352, 9658, 10221, 9665, 9367, 8677], 10833),
                "france": ([155, 272, 220, 265, 238, 213, 104], [272, 350, 311, 342, 314, 307, 262], 368)}
    for name, (useful, applies, n_any) in expected.items():
        table, n = usecases.usefulness_by_activity(selections()[name])
        assert table["activity"].tolist() == usecases.ACTIVITIES
        assert (table["useful"].tolist(), table["respondents"].tolist(), n) == (useful, applies, n_any), name
    design, n = usecases.activity_answers(population(), "Design", "usefulness")
    assert n == 10697 and design["answer"].tolist() == usecases.USEFULNESS_LEVELS
    assert design["respondents"].tolist() == [1969, 3297, 2064, 1497, 1870]
    satisfaction, n = usecases.activity_answers(population(), "Communication", "satisfaction")
    assert n == 10064 and satisfaction["respondents"].tolist() == [1305, 1932, 5045, 793, 989]
    satisfaction, n = usecases.activity_answers(selections()["france"], "Design", "satisfaction")
    assert n == 332 and satisfaction["respondents"].tolist() == [59, 79, 160, 20, 14]


def check_filters_are_filters():
    """The role options are the 33 roles with at least 100 respondents in work; a role is matched exactly,
    roles add up, an empty choice keeps everyone, and the table received is untouched."""
    table = population()
    roles = usecases.role_choices(table)
    assert len(roles) == 33 and roles == sorted(roles) and "Developer, back-end" in roles
    assert "Support engineer or analyst" in roles                    # 104 respondents in work
    assert "Database administrator or engineer" not in roles         # 84 respondents in work
    assert "System administrator" in roles                           # 233 in work, 97 answered the matrix
    before = table["Role"].copy()
    assert len(common.filter_respondents(table, roles=[])) == len(table)
    back_end = common.filter_respondents(table, roles=["Developer, back-end"])
    managers = common.filter_respondents(table, roles=["Engineering manager"])
    both = common.filter_respondents(table, roles=["Developer, back-end", "Engineering manager"])
    assert len(both) == len(back_end) + len(managers) < len(table)
    assert len(common.filter_respondents(table, roles=["Developer"])) == 0
    assert table["Role"].equals(before)
    assert usecases.task_table(both)[1] == 1972


def check_option_matched_exactly():
    """A task is matched exactly after splitting on ";": "Generating code" alone matches nobody."""
    answered = usecases.answered_matrix(population())
    assert not common.selected(answered, "AIWorkCurrentlyUse", "Generating code").any()
    assert common.selected(answered, "AIWorkCurrentlyUse", FAMILIAR).sum() == 7460


def check_empty_and_tiny_selections():
    """An empty selection and a selection of 30 respondents do not fail: n is 0 or small, shares are NaN or
    None (never 0), nothing is enough, and the claim does not hold."""
    empty, tiny = population().iloc[:0], population().head(30)
    for selection in (empty, tiny):
        table, n = usecases.task_table(selection)
        assert n <= 30 and len(table) == 19 and not table["enough"].any()
        assert len(usecases.tasks_shown(table, 10)) == 10
        figures = usecases.summary(selection)
        assert not usecases.claim_holds(figures) and figures["top_used"] is None
        useful, n_useful = usecases.usefulness_by_activity(selection)
        assert n_useful <= 30 and not useful["enough"].any()
        for activity in usecases.ACTIVITIES:
            usecases.activity_answers(selection, activity, "usefulness")
            usecases.activity_answers(selection, activity, "satisfaction")
        assert usecases.role_choices(selection) == []
    table, n = usecases.task_table(empty)
    assert n == 0 and table["current"].isna().all() and (table["respondents"] == 0).all()
    assert usecases.usefulness_by_activity(empty)[0]["share"].isna().all()
    answers, n = usecases.activity_answers(empty, "Design", "usefulness")
    assert n == 0 and answers["share"].isna().all()
    assert all(value is None for key, value in usecases.summary(empty).items()
               if key in ("share_top_used", "share_ruled_out", "current_of_ruled_out", "ruled_out_more"))
    assert math.isnan(usecases.task_table(empty)[0]["no_plan"].iloc[0])


SECURITY = "Finding or fixing security issues"
DATA_LOGS = "Analyzing data, logs, metrics, or query results"
KNOWLEDGE = "Searching, summarizing, or interpreting internal knowledge"

# Reference: {selection: {task: (placed it, expect more, expect less)}}, counted from the raw CSV.
OUTLOOK_REFERENCE = {
    "all": {SECURITY: (10021, 3904, 592), DATA_LOGS: (9984, 3843, 544), KNOWLEDGE: (10034, 3722, 539)},
    "france": {SECURITY: (339, 143, 13), DATA_LOGS: (340, 117, 13), KNOWLEDGE: (340, 117, 21)},
}


def check_outlook():
    """The outlook against the raw file: the expect more and expect less counts of three tasks, all countries and
    France; security issues are expected to grow most in both; the order and the rule of the top task."""
    for name, references in OUTLOOK_REFERENCE.items():
        table, top = usecases.outlook(usecases.task_table(selections()[name])[0])
        rows = table.set_index("task")
        for task, (placed, more, less) in references.items():
            assert rows.loc[task, "respondents"] == placed
            assert math.isclose(rows.loc[task, "more"], more / placed)
            assert math.isclose(rows.loc[task, "less"], less / placed)
        assert top == SECURITY == table["task"].iloc[0]
        assert table["more"].is_monotonic_decreasing and len(table) == len(usecases.TASKS)
    # A small selection: some tasks under the minimum, so no top task, and those tasks come last.
    small, top = usecases.outlook(usecases.task_table(common.filter_respondents(population(), "France",
                                                                                 experience=["20 years or more"]))[0])
    assert top is None and small["enough"].iloc[0] and not small["enough"].iloc[-1]
    assert usecases.outlook(usecases.task_table(population().iloc[:0])[0])[1] is None


TESTS = "Writing or improving tests"

# Reference, counted from the raw CSV: {(task, column, group): {group: (placed the task, in the column)}}.
BY_GROUP_REFERENCE = {
    (TESTS, "current", "experience_band"): {"Under 5 years": (1383, 716), "5 to 9 years": (1918, 1162),
                                            "10 to 19 years": (3516, 2253), "20 years or more": (3370, 2023)},
    (EMAILS, "current", "experience_band"): {"Under 5 years": (1347, 344), "5 to 9 years": (1856, 441),
                                             "10 to 19 years": (3406, 804), "20 years or more": (3248, 691)},
    (EMAILS, "no_plan", "org_size_group"): {"Fewer than 20": (2361, 1017), "20 to 499": (3524, 1752),
                                            "500 to 4,999": (1861, 889), "5,000 or more": (2025, 944)},
}


def check_task_by_group():
    """One task across groups against the raw file: tests and emails by experience, the refusal of emails by
    organisation size; groups in their natural order, the same denominator as the task table, no failure on an
    empty or tiny selection, an unknown task refused."""
    for (task, key, by), references in BY_GROUP_REFERENCE.items():
        table, n = usecases.task_by_group(population(), task, key, by)
        assert table["group"].tolist() == list(references) and table["enough"].all()
        for group, (placed, count) in references.items():
            row = table.set_index("group").loc[group]
            assert row["respondents"] == placed and math.isclose(row["share"], count / placed)
        assert n == usecases.task_table(population())[0].set_index("task").loc[task, "respondents"]
    table, n = usecases.task_by_group(population().iloc[:0], TESTS)
    assert n == 0 and table.empty
    table, n = usecases.task_by_group(population().head(30), TESTS)
    assert n <= 30 and not table["enough"].any()
    try:
        usecases.task_by_group(population(), "Generating code")
    except ValueError:
        pass
    else:
        raise AssertionError("an unknown task must be refused")


# Every function whose name starts with check_ is a check; main runs them in order.
def main():
    """Run every check of this module, print one line each, return how many passed."""
    checks = [value for name, value in globals().items() if name.startswith("check_")]
    for check in checks:
        check()
        print(f"  ok  {check.__name__}: {check.__doc__.splitlines()[0]}")
    return len(checks)


if __name__ == "__main__":
    main()
