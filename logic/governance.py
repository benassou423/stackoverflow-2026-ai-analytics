"""Analysis of the axis Risks and governance. No Streamlit inside.

The reader's question: what goes wrong, how is the AI output checked, and how do organisations frame AI use?
Every function returns its table with the number of respondents who answered its question (its n). A share
on fewer than common.MIN_RESPONDENTS respondents is left empty (NaN) in the table; the count stays.
Check it without the app:
    uv run python -c "from logic import data, governance; print(governance.mistakes(data.load_respondents())[1])"
"""
import pandas as pd

from logic import common

PLAUSIBLE_WRONG = "Plausible but wrong code"

# The AI policy of the organisation (AIUse), in the order of the reader's scale, with the short label shown.
POLICY_LABELS = {
    "AI use is mostly optional and left up to individuals": "Optional, left to individuals",
    "Some teams actively encourage AI use, but practices vary across the organization": "Encouraged, practice varies",
    "My organization expects some employees to use AI tools for certain types of work": "Expected for some work",
    "My organization provides approved AI tools and guidance for how to use them": "Approved tools and guidance",
    "My organization measures or evaluates AI use as part of employee or team performance": "Measured in performance",
    "My organization does not currently use AI tools or agents for work": "No AI use at work",
    "Not sure": "Not sure",
}
POLICY_ORDER = list(POLICY_LABELS)

# Short labels of the usage and spending measures (AIToken): the longest full answer is 107 characters.
TOKEN_LABELS = {
    "Set limits on AI tool or model usage or spending": "Limits on usage or spending",
    "Reviewed internal usage or spending data for AI tools or models": "Reviewed usage or spending data",
    "Approved different AI tools or models for different types of work": "Approved tools by type of work",
    "Set limits on who can use certain AI tools or models": "Limits on who can use which tools",
    "Increased spending on AI tools or models because results justified it": "Increased spending, results justified it",
    "Compared buying an AI tool with building something internally": "Compared buying with building",
    "Stopped using or reduced spending on other software tools while increasing investment in AI tools or models":
        "Cut other software to invest in AI",
    "Negotiated shorter commitments or the ability to switch AI tools or models over time":
        "Negotiated shorter commitments",
}
ORG_ORDER = list(common.ORG_SIZE_GROUPS)

# The answers to "what do you do before using an AI-generated answer" (AIWorkNext), in the order of the survey.
CHECK_OPTIONS = ["Run it locally", "Compare against codebase context", "Inspect tests/security implications",
                 "Read official docs", "Search Stack Overflow", "Use as-is", "Ask a coworker",
                 "I do not use AI tools."]


def filter_selection(respondents: pd.DataFrame, countries: str = common.ALL_COUNTRIES, org_sizes=(),
                     experience=(), policies=()) -> pd.DataFrame:
    """The respondents who match the shared filter and the filters of the axis. policies are the short
    labels of POLICY_LABELS (AIUse); an empty selection means no filter on that column. Returns a subset."""
    selection = common.filter_respondents(respondents, countries, org_sizes, experience)
    if len(policies):
        answers = [answer for answer, label in POLICY_LABELS.items() if label in policies]
        selection = selection[selection["AIUse"].isin(answers)]
    return selection


def ai_users(respondents: pd.DataFrame) -> pd.DataFrame:
    """The respondents who use at least one AI tool (uses_ai true). Missing uses_ai is not a user."""
    return respondents[respondents["uses_ai"].fillna(False).astype(bool)]


def _blank_if_small(table: pd.DataFrame, n: int) -> pd.DataFrame:
    """Shares are left empty when the question rests on fewer than MIN_RESPONDENTS respondents."""
    table = table.copy()
    if n < common.MIN_RESPONDENTS:
        table["share"] = float("nan")
    return table


def share_of(table: pd.DataFrame, name: str, column: str = "option") -> float:
    """The share of the row called name in a table of this module; NaN when there is no such row."""
    row = table[table[column] == name]
    return float(row["share"].iloc[0]) if len(row) else float("nan")


def mistakes(respondents: pd.DataFrame):
    """The AI mistakes that cost the most time (Disruption, several answers), among the AI users who
    answered it. Returns (table, n): the table has option, respondents, share, most ticked first."""
    table, n = common.multi_choice_shares(ai_users(respondents), "Disruption")
    return _blank_if_small(table, n), n


def top_mistake_claim_holds(table: pd.DataFrame, n: int) -> bool:
    """True when the most cited mistake is "Plausible but wrong code" and at least half of the respondents
    who answered cite it, on at least MIN_RESPONDENTS respondents. The title of the page relies on it."""
    if n < common.MIN_RESPONDENTS or table.empty:
        return False
    top = table.iloc[0]
    return top["option"] == PLAUSIBLE_WRONG and top["share"] >= 0.5


def checks(respondents: pd.DataFrame):
    """What AI users do before using an AI-generated answer (AIWorkNext, several answers), among the AI users
    who answered it: this question was asked to AI users only. Returns (table, n)."""
    table, n = common.multi_choice_shares(ai_users(respondents), "AIWorkNext")
    return _blank_if_small(table, n), n


def check_by_group(respondents: pd.DataFrame, option: str, by: str):
    """Share of the AI users who answered the checks question and gave the grouping answer, who ticked
    `option`, for each group. by is "policy" (AIUse) or "org_size" (organisation size group). Columns:
    group, respondents (who gave the grouping answer), share (NaN when respondents < MIN_RESPONDENTS),
    enough (true when respondents >= MIN_RESPONDENTS). Groups are in the order of the scale or of the sizes.
    Returns (table, n): n is the number of those respondents, all groups together."""
    users = ai_users(respondents)
    answered = users[users["AIWorkNext"].notna()]
    ticked = common.selected(answered, "AIWorkNext", option)
    column, order = ("AIUse", POLICY_ORDER) if by == "policy" else ("org_size_group", ORG_ORDER)
    frame = pd.DataFrame({"group": answered[column], "ticked": ticked}).dropna(subset=["group"])
    counts = frame.groupby("group")["ticked"].agg(respondents="size", ticks="sum").reindex(order).fillna(0)
    table = pd.DataFrame({"group": counts.index, "respondents": counts["respondents"].astype(int).to_numpy()})
    table["enough"] = table["respondents"] >= common.MIN_RESPONDENTS
    shares = counts["ticks"] / counts["respondents"].where(counts["respondents"] > 0)
    table["share"] = shares.to_numpy(dtype=float)
    table["share"] = table["share"].where(table["enough"])
    if by == "policy":
        table["group"] = table["group"].map(POLICY_LABELS)
    return table, len(frame)


def policies(respondents: pd.DataFrame):
    """How organisations frame AI use (AIUse, one answer), among the respondents who answered it, AI users
    and non-users alike. Returns (table, n): policy (short label), respondents, share, enough, in POLICY_ORDER."""
    table, n = common.single_choice_shares(respondents, "AIUse", order=POLICY_ORDER)
    table["policy"] = table["answer"].map(POLICY_LABELS)
    table["enough"] = n >= common.MIN_RESPONDENTS
    table["share"] = table["share"].where(table["enough"])
    return table[["policy", "respondents", "share", "enough"]], n


def policy_by_size(respondents: pd.DataFrame):
    """How organisations frame AI use, by organisation size: among the respondents who answered AIUse AND gave
    their organisation size. Returns (table, n): one row per policy and size group, with policy (short label),
    org_size (group), respondents (in that size group), share (of that group), enough. n is the number of
    respondents who answered both questions."""
    answered = respondents[respondents["AIUse"].notna() & respondents["org_size_group"].notna()]
    crosstab = pd.crosstab(answered["AIUse"], answered["org_size_group"])
    crosstab = crosstab.reindex(index=POLICY_ORDER, columns=ORG_ORDER).fillna(0).astype(int)
    rows = []
    for size in ORG_ORDER:
        size_total = int(crosstab[size].sum())
        for answer in POLICY_ORDER:
            count = int(crosstab.loc[answer, size])
            enough = size_total >= common.MIN_RESPONDENTS
            share = count / size_total if size_total and enough else float("nan")
            rows.append({"policy": POLICY_LABELS[answer], "org_size": size, "respondents": size_total,
                         "share": share, "enough": enough})
    return pd.DataFrame(rows), len(answered)


def policy_by_size_matrix(table: pd.DataFrame):
    """The table of policy_by_size laid out as a matrix, which is how a reader compares the sizes. Returns
    (matrix, sizes): the matrix has one row per policy (short label, in POLICY_ORDER) and one column per size
    group (in ORG_ORDER), each cell the share of that size group (NaN under MIN_RESPONDENTS); sizes holds the
    number of respondents of each size group. The shares are the ones of policy_by_size, only rearranged."""
    matrix = table.pivot(index="policy", columns="org_size", values="share")
    matrix = matrix.reindex(index=list(POLICY_LABELS.values()), columns=ORG_ORDER)
    sizes = table.drop_duplicates("org_size").set_index("org_size")["respondents"].reindex(ORG_ORDER)
    return matrix, sizes


def adoption_criteria(respondents: pd.DataFrame):
    """The criteria that matter most to adopt a tool (AIAdopt, up to three answers), among the respondents who
    answered it, AI users and non-users alike. Returns (table, n), most ticked first."""
    table, n = common.multi_choice_shares(respondents, "AIAdopt")
    return _blank_if_small(table, n), n


def usage_measures(respondents: pd.DataFrame):
    """What the organisation did about AI usage and spending (AIToken, several answers), among the respondents
    who answered it, AI users and non-users alike. Returns (table, n), most ticked first: option (short label),
    answer (full text), respondents, share."""
    table, n = common.multi_choice_shares(respondents, "AIToken")
    table["answer"] = table["option"]
    table["option"] = table["answer"].map(TOKEN_LABELS).fillna(table["answer"])
    return _blank_if_small(table, n), n
