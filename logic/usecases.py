"""Analysis of the Use cases axis: for which tasks AI is used, and where respondents rule it out. No Streamlit inside.

The task matrix (AIWork*), the usefulness question (AIImpact_*) and the satisfaction question (AISat_*) were
asked only to respondents who named an AI tool, so every share here is among respondents who use an AI tool
and answered the question.
Every function returns its table with the number of respondents who answered, and never fails on an empty or
tiny selection: a share that cannot be computed is None or NaN, never 0.
Check it without the app:
    uv run python -c "from logic import data, usecases; print(usecases.task_table(data.load_respondents())[0])"
"""
import pandas as pd

from logic import common

# The five columns of the task matrix: one per answer, each a ";"-separated list of tasks. A respondent can
# put the same task in several columns (most often "currently use" and "expect to use more").
MATRIX = {
    "current": "AIWorkCurrentlyUse",
    "more": "AIWorkExpectMore",
    "less": "AIWorkExpectLess",
    "no_plan": "AIWorkDoNotPlanToUse",
    "not_in_workflow": "AIWorkNotInWorkflow",
}
# What each column means, in the reader's words.
MATRIX_LABEL = {
    "current": "Currently use AI for it",
    "more": "Expect to use AI more",
    "less": "Expect to use AI less",
    "no_plan": "Do not use it and do not plan to",
    "not_in_workflow": "Not part of my workflow",
}

# The 19 tasks of the matrix, survey wording -> short label for the axes of the figures.
TASKS = {
    "Generating code in a familiar area": "Code, familiar area",
    "Generating code in an unfamiliar area": "Code, unfamiliar area",
    "Debugging, troubleshooting, or refactoring code": "Debugging, refactoring",
    "Writing or improving tests": "Tests",
    "Writing documentation, comments, or knowledge base content": "Documentation",
    "Answering straightforward technical questions": "Simple technical questions",
    "Answering complex or ambiguous technical questions": "Complex technical questions",
    "Architecture or technical design exploration": "Architecture exploration",
    "Understanding or onboarding to a new codebase": "Onboarding to a codebase",
    "Reviewing code, pull requests, or design decisions": "Code review",
    "Searching, summarizing, or interpreting internal knowledge": "Internal knowledge search",
    "Analyzing data, logs, metrics, or query results": "Data, logs, metrics",
    "Finding or fixing security issues": "Security issues",
    "Product, UX, or visual design": "Product, UX design",
    "Writing tickets, requirements, plans, or project updates": "Tickets, plans, updates",
    "Creating or configuring development/test environments": "Dev and test environments",
    "Writing emails, messages, summaries, or other communication": "Emails, messages",
    "Deploying, operating, or troubleshooting production systems": "Production operations",
    "Generating visual, audio, or multimedia elements": "Multimedia content",
}

# The claim of the page: the three most used tasks are about code itself, and the two most ruled out are
# communication and production, each ruled out by more respondents than use AI for it.
CODE_TASKS = ["Generating code in a familiar area", "Generating code in an unfamiliar area",
              "Debugging, troubleshooting, or refactoring code", "Writing or improving tests"]
CLAIM_RULED_OUT = ["Writing emails, messages, summaries, or other communication",
                   "Deploying, operating, or troubleshooting production systems"]
CLAIM_TOP_USED = 3

# The seven activities of AIImpact_* and AISat_* (column "sub" of data/schema_2026.csv), in survey order.
ACTIVITIES = ["Design", "Implementation", "Review", "Debugging/refactoring", "Documentation",
              "Architecture exploration", "Communication"]
IMPACT_COLUMN = {activity: f"AIImpact_{i}" for i, activity in enumerate(ACTIVITIES, start=1)}
SATISFACTION_COLUMN = {activity: f"AISat_{i}" for i, activity in enumerate(ACTIVITIES, start=1)}

NOT_APPLICABLE = "Not applicable"
USEFULNESS_LEVELS = ["Very useful", "Useful", "No strong opinion", "More impractical than useful, not useful",
                     NOT_APPLICABLE]
USEFUL = USEFULNESS_LEVELS[:2]
SATISFACTION_LEVELS = ["Greatly improved", "Somewhat improved", "No change", "Somewhat decreased", "Greatly decreased"]
IMPROVED = SATISFACTION_LEVELS[:2]


def answered_matrix(respondents: pd.DataFrame) -> pd.DataFrame:
    """The respondents who answered the task matrix: at least one of its five columns filled."""
    return respondents[respondents[list(MATRIX.values())].notna().any(axis=1)]


def role_choices(respondents: pd.DataFrame) -> list:
    """The roles (Role) held by at least MIN_RESPONDENTS respondents of the table received, in alphabetical
    order: the options of the role filter. The page gives it the whole population (respondents in work), so
    that the options do not change with the other filters; a role can still have fewer than MIN_RESPONDENTS
    who answered the task question, and the page then says so instead of drawing."""
    counts = respondents["Role"].value_counts()
    return sorted(counts[counts >= common.MIN_RESPONDENTS].index)


def task_table(respondents: pd.DataFrame):
    """One row per task of the matrix (the 19 of TASKS), most currently used first. Returns (table, n).
    Columns: task (survey wording), label (short), respondents (those who placed the task in at least one
    column: the denominator of its shares), then for each key of MATRIX the count `<key>_n` and the share
    `<key>` (NaN when nobody placed the task), and enough (respondents >= MIN_RESPONDENTS; a task with enough
    false must not be drawn). The five shares of a task can add up to more than 1: a task can be in several
    columns. n is the number of respondents who answered the matrix."""
    # Only the respondents who answered the matrix count: the others were never asked about the tasks.
    answered = answered_matrix(respondents)
    rows = []
    for task, label in TASKS.items():
        flags = {key: common.selected(answered, column, task).reindex(answered.index, fill_value=False)
                 for key, column in MATRIX.items()}
        # The denominator of the task: the respondents who put it in at least one of the five columns.
        placed = int(pd.concat(flags, axis=1).any(axis=1).sum()) if len(answered) else 0
        row = {"task": task, "label": label, "respondents": placed}
        for key, flag in flags.items():
            row[f"{key}_n"] = int(flag.sum())
            row[key] = flag.sum() / placed if placed else float("nan")
        rows.append(row)
    table = pd.DataFrame(rows)
    # A task under the minimum stays in the table, but the views must not draw its shares.
    table["enough"] = table["respondents"] >= common.MIN_RESPONDENTS
    table = table.sort_values("current", ascending=False, na_position="last", kind="stable")
    return table.reset_index(drop=True), len(answered)


def _ranked(table: pd.DataFrame, key: str) -> list:
    """The tasks with enough respondents, highest share of `key` first."""
    enough = table[table["enough"]]
    return enough.sort_values(key, ascending=False, kind="stable")["task"].tolist()


def tasks_shown(table: pd.DataFrame, count: int) -> pd.DataFrame:
    """The `count` tasks of the key figure, taken in turn from the most currently used and from the most
    ruled out ("do not plan to"), so that both ends of the ranking are drawn; tasks under the minimum come
    last. Returns the rows of task_table, sorted by current use as the table is."""
    used, ruled_out = _ranked(table, "current"), _ranked(table, "no_plan")
    chosen = []
    # Alternate the two rankings so that both ends of the list are always drawn.
    for pair in zip(used, ruled_out):
        for task in pair:
            if task not in chosen:
                chosen.append(task)
    chosen += [task for task in table["task"] if task not in chosen]
    chosen = chosen[:count]
    return table[table["task"].isin(chosen)].reset_index(drop=True)


def summary(respondents: pd.DataFrame) -> dict:
    """The figures of the finding, None when they cannot be computed:
    n (answered the matrix); tasks_enough, the number of tasks placed by at least MIN_RESPONDENTS respondents;
    most_used, the CLAIM_TOP_USED tasks most currently used, and most_ruled_out, the two tasks most ruled out;
    top_used with share_top_used and n_top_used; top_ruled_out with share_ruled_out, current_of_ruled_out (its
    share of current use) and n_ruled_out; ruled_out_more, the tasks where "do not plan to" is above current
    use; claim_tasks_ruled_out_more, true when more respondents rule AI out than use it for both tasks of
    CLAIM_RULED_OUT. A ranking is only given when all 19 tasks have enough respondents: ranking a few tasks
    would present them as the most used or ruled out of all, so the rankings are empty and the figures None."""
    table, n = task_table(respondents)
    used, ruled_out = _ranked(table, "current"), _ranked(table, "no_plan")
    rows = table.set_index("task")
    result = {"n": n, "most_used": [], "most_ruled_out": [], "tasks_enough": len(used),
              "top_used": None, "share_top_used": None, "n_top_used": 0,
              "top_ruled_out": None, "share_ruled_out": None, "current_of_ruled_out": None, "n_ruled_out": 0,
              "ruled_out_more": None, "claim_tasks_ruled_out_more": False}
    # Rank only when every task has enough respondents; otherwise the figures stay None.
    if len(used) == len(TASKS):
        result.update(most_used=used[:CLAIM_TOP_USED], most_ruled_out=ruled_out[:2])
        top = rows.loc[used[0]]
        result.update(top_used=used[0], share_top_used=float(top["current"]), n_top_used=int(top["respondents"]))
        refused = rows.loc[ruled_out[0]]
        result.update(top_ruled_out=ruled_out[0], share_ruled_out=float(refused["no_plan"]),
                      current_of_ruled_out=float(refused["current"]), n_ruled_out=int(refused["respondents"]))
        # Count the tasks where refusal beats current use, and test it for the two tasks of the claim.
        result["ruled_out_more"] = int((table["no_plan"] > table["current"]).sum())
        claim_rows = rows.loc[CLAIM_RULED_OUT]
        result["claim_tasks_ruled_out_more"] = bool((claim_rows["no_plan"] > claim_rows["current"]).all())
    return result


def claim_holds(figures: dict) -> bool:
    """Whether the finding is true for these figures (from summary): at least MIN_RESPONDENTS answered the
    matrix, the CLAIM_TOP_USED most used tasks are all code tasks (CODE_TASKS), and the two most ruled out are
    communication and production (CLAIM_RULED_OUT), each ruled out by more respondents than use AI for it."""
    if figures["n"] < common.MIN_RESPONDENTS or len(figures["most_used"]) < CLAIM_TOP_USED:
        return False
    if not set(figures["most_used"]) <= set(CODE_TASKS) or set(figures["most_ruled_out"]) != set(CLAIM_RULED_OUT):
        return False
    return figures["claim_tasks_ruled_out_more"]


def named_tasks(figures: dict) -> list:
    """The tasks the claim names: the most used and the two most ruled out."""
    return figures["most_used"] + figures["most_ruled_out"]


def outlook(table: pd.DataFrame):
    """Where respondents expect to use AI more, from a task_table: one row per task, the tasks with enough
    respondents first, the highest share of "expect to use AI more" first, then the tasks under the minimum.
    Columns: task, label, respondents, more, less, current (the shares of task_table, same denominator: the
    respondents who placed the task) and enough. Returns (table, top): top is the task most often in "expect
    more", or None when not all 19 tasks have enough respondents (the same rule as summary: ranking a few tasks
    would present them as the first of all)."""
    columns = ["task", "label", "respondents", "more", "less", "current", "enough"]
    # Tasks with enough respondents first, most expected to grow first; the tasks under the minimum go last.
    ordered = pd.concat([table[table["enough"]].sort_values("more", ascending=False, kind="stable"),
                         table[~table["enough"]]])
    top = ordered["task"].iloc[0] if table["enough"].all() and len(table) == len(TASKS) else None
    return ordered[columns].reset_index(drop=True), top


# The groups a task can be compared across: derived column of data.load_respondents -> name for the reader.
GROUPS = {"experience_band": "Years of professional experience", "org_size_group": "Organisation size"}


def task_by_group(respondents: pd.DataFrame, task: str, key: str = "current", by: str = "experience_band"):
    """One task of TASKS across the groups of `by` (a key of GROUPS): for each group, the share of the
    respondents who placed the task that put it in the column `key` of MATRIX ("current" by default).
    The denominator is the same as in task_table: the respondents who placed the task. Returns (table, n):
    the table of common.share_by_group (group, respondents, share, enough), groups in their natural order;
    n is the number of respondents who placed the task, those with no group included."""
    if task not in TASKS or key not in MATRIX or by not in GROUPS:
        raise ValueError(f"unknown task, column or group: {task!r}, {key!r}, {by!r}")
    answered = answered_matrix(respondents)
    flags = {name: common.selected(answered, column, task).reindex(answered.index, fill_value=False)
             for name, column in MATRIX.items()}
    placed = pd.concat(flags, axis=1).any(axis=1) if len(answered) else pd.Series(False, index=answered.index)
    # Respondents who did not place the task become missing, so share_by_group leaves them out of the denominator.
    flag = flags[key].where(placed)            # missing for the respondents who did not place the task
    return common.share_by_group(answered, flag, by), int(placed.sum())


def activity_answers(respondents: pd.DataFrame, activity: str, question: str):
    """The distribution of answers for one activity of ACTIVITIES. question is "usefulness" (AIImpact_*,
    "Not applicable" included as the last row) or "satisfaction" (AISat_*). Returns (table, n) as
    common.single_choice_shares, the answers in the order of the scale; n is the number of respondents who
    answered for this activity, the denominator of every share."""
    if question == "usefulness":
        return common.single_choice_shares(respondents, IMPACT_COLUMN[activity], order=USEFULNESS_LEVELS)
    if question == "satisfaction":
        return common.single_choice_shares(respondents, SATISFACTION_COLUMN[activity], order=SATISFACTION_LEVELS)
    raise ValueError("question must be 'usefulness' or 'satisfaction'")


def usefulness_by_activity(respondents: pd.DataFrame):
    """For each of the seven activities, the share who found AI useful or very useful among those for whom
    the activity applies: "Not applicable" is left out of the denominator (the respondent does not do it).
    Returns (table, n): columns activity, answered (all answers), not_applicable, respondents (answered minus
    not applicable: the denominator), useful (count), share (NaN when respondents is 0), enough; n is the
    number of respondents who answered the usefulness question for at least one activity."""
    rows = []
    for activity, column in IMPACT_COLUMN.items():
        # "Not applicable" means the respondent does not do the activity: it is left out of the useful share.
        answers = respondents[column].dropna()
        applies = answers[answers != NOT_APPLICABLE]
        useful = int(applies.isin(USEFUL).sum())
        rows.append({"activity": activity, "answered": len(answers), "not_applicable": len(answers) - len(applies),
                     "respondents": len(applies), "useful": useful,
                     "share": useful / len(applies) if len(applies) else float("nan")})
    table = pd.DataFrame(rows)
    table["enough"] = table["respondents"] >= common.MIN_RESPONDENTS
    n = int(respondents[list(IMPACT_COLUMN.values())].notna().any(axis=1).sum())
    return table, n
