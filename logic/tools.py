"""Analysis of the Tools axis: which coding assistants and which model vendors to shortlist. No Streamlit inside.

Both questions are matrices with several columns (used in the past year, wanted next, "admired" = used AND
wanted). They were not gated on the use of AI tools: respondents who say they use no AI tool also answered
some of them. The respondents who answered a question are therefore those with at least one of its columns
filled, and every share of the finding is among them. A column left empty by such a respondent means "none
ticked": 98% to 99% of those who ticked a tool used and nothing wanted went on to answer later questions.
Every function returns its table with the number of respondents who answered, and never fails on an empty
or tiny selection: a share that cannot be computed is NaN or None, never 0.
Check it without the app:
    uv run python -c "from logic import data, tools; print(tools.tool_table(data.load_respondents(), tools.ASSISTANTS)[1])"
"""
# Reminder: this module contains no Streamlit. It COMPUTES; the page (views/tools.py) DISPLAYS.
import pandas as pd

from logic import common, harmonise

# The two "families" of the page: coding assistants and model vendors.
ASSISTANTS = "Coding assistants and agents"
VENDORS = "Model vendors"

# For each family: the column of "used in the past year", of "wanted next" and of "admired" (used AND
# wanted), and every column of the matrix (a respondent answered the question when one of them is filled).
# For each family: the names of the file columns (used / wanted / "admired") and the list of all the
# columns of the question (the "matrix").
# "admired" = used AND wanted: it is the survey's own definition (checked in checks/check_tools.py).
FAMILIES = {
    ASSISTANTS: {"used": "AICodeAgentHaveWorkedWith", "want": "AICodeAgentWantToUseNext6Months",
                 "admired": "AICodeAgentAdmired",
                 "matrix": ["AICodeAgentHaveWorkedWith", "AICodeAgentWantToUseNext6Months", "AICodeAgentAdmired"]},
    VENDORS: {"used": "LLMHaveWorkedWith", "want": "LLMWantToWorkWith", "admired": "LLMAdmired",
              "matrix": ["LLMHaveWorkedWith", "LLMWantToWorkWith", "LLMUsedInAgents", "LLMAdmired"]},
}

# The answer "Other, please specify" is not a vendor to shortlist: it stays in n, not in the tables.
# "Other, please specify" counts in n but is not a vendor to shortlist.
NOT_A_TOOL = ["Other, please specify"]

# The claim holds when the most wanted tool is wanted by at least this many times the share of the second.
# Threshold of our rule: the finding is true if the most wanted tool is wanted by at least 1.5 times as many respondents as the second.
CLAIM_MIN_RATIO = 1.5

# What the reader can rank in the Explore tab: the label shown -> the column of tool_table.
# The first one is the default: the share of a tool's users who want to keep it.
EXPLORE_MEASURES = {"Users who want to keep it": "keep_share", "Used in the past year": "used_share",
                    "Want to use next": "want_share"}

# Vendors of both years (docs/HARMONISATION.md section 4), and what a reader must know about some of them.
# Vendors present in 2025 AND in 2026 (thanks to the mapping table of logic/harmonise.py).
COMPARED_VENDORS = sorted(set(harmonise.VENDOR_OF_FAMILY.values()))
# Warnings shown in the 2025 comparison: these two rises come partly from the 2025 list.
VENDOR_NOTES = {
    "Microsoft": "The 2025 list names only the Phi-4 family for Microsoft: its jump is an artefact of the mapping.",
    "Anthropic": "The 2025 list names only Claude Sonnet for Anthropic: the 2025 share can be understated.",
}


# Who answered the question? Someone who filled AT LEAST ONE column of the question.
# It is not limited to AI users: some non-users answered too (see docs/axes/tools.md).
def answered_matrix(respondents: pd.DataFrame, family: str) -> pd.DataFrame:
    """The respondents who answered the question of the family: at least one column of its matrix is
    filled. Returns a subset; the table received is never modified."""
    return respondents[respondents[FAMILIES[family]["matrix"]].notna().any(axis=1)]


# Count, for each option, the respondents who ticked it. The text is matched EXACTLY: "Cursor" is not "Cursor Pro".
def _users(answered: pd.DataFrame, column: str) -> pd.Series:
    """Number of respondents who ticked each option of a ";"-separated column, matched exactly."""
    counts = common.multi_choice_shares(answered, column)[0].set_index("option")["respondents"]
    return counts.drop(NOT_A_TOOL, errors="ignore")


# CENTRAL FUNCTION of the axis: for each tool, how many used it, want it, want to keep it.
def tool_table(respondents: pd.DataFrame, family: str):
    """Each tool of the family among the respondents who answered its question. Returns (table, n):
    n is the number of respondents who answered (the denominator of used_share and want_share).
    One row per tool, most used first, with the columns: tool, used_users, used_share (used in the past
    year), want_users, want_share (wanted next), kept_users (used AND wanted), keep_share (kept_users
    among used_users: the share of the tool's users who want to keep it, NaN without users) and enough
    (true when used_users >= MIN_RESPONDENTS: keep_share must not be drawn otherwise)."""
    # 1) Keep the respondents of the question. n = their number = the base of the "used" and "wanted" shares.
    spec = FAMILIES[family]
    answered = answered_matrix(respondents, family)
    n = len(answered)
    # 2) Count, tool by tool: the users, those who want it, those who used it AND want it.
    used, want, kept = (_users(answered, spec[key]) for key in ("used", "want", "admired"))
    # 3) The list of tools = all those named in at least one column.
    tools = sorted(set(used.index) | set(want.index) | set(kept.index))
    # 4) Build the table, column by column (number of people, then share).
    table = pd.DataFrame({"tool": tools})
    table["used_users"] = used.reindex(tools, fill_value=0).to_numpy(dtype=int)
    table["used_share"] = table["used_users"] / n if n else float("nan")
    table["want_users"] = want.reindex(tools, fill_value=0).to_numpy(dtype=int)
    table["want_share"] = table["want_users"] / n if n else float("nan")
    table["kept_users"] = kept.reindex(tools, fill_value=0).to_numpy(dtype=int)
    # "Want to keep" = (used AND wanted) / used: the base is the tool's USERS.
    # Without users: NaN, never 0.
    table["keep_share"] = (table["kept_users"] / table["used_users"].where(table["used_users"] > 0)).astype(float)
    # enough = at least 100 users. Below that, the "keep" share will not be shown.
    table["enough"] = table["used_users"] >= common.MIN_RESPONDENTS
    # Most used tools first.
    table = table.sort_values(["used_users", "tool"], ascending=[False, True]).reset_index(drop=True)
    return table, n


# The N most used tools (for the main figure).
def most_used(table: pd.DataFrame, count: int) -> pd.DataFrame:
    """The `count` most used tools of a tool_table (all of them when there are fewer)."""
    return table.head(count)


# Prepares the Explore tab: tools with 100 users or more, sorted by "keep" share;
# the tools dropped (fewer than 100 users) are also counted so that the caption can say it.
def keep_table(table: pd.DataFrame, share_column: str = "keep_share"):
    """The tools with at least MIN_RESPONDENTS users, sorted by `share_column` (a value of
    EXPLORE_MEASURES: by default the share of their users who want to keep them), highest first.
    Returns (table, left_out): left_out is the number of tools with users but under the minimum,
    which are not in the table."""
    drawn = table[table["enough"]].sort_values([share_column, "tool"], ascending=[False, True])
    left_out = int(((table["used_users"] > 0) & ~table["enough"]).sum())
    return drawn.reset_index(drop=True), left_out


# The figures of the finding: most used tool, most wanted, second most wanted, and the ratio between the two.
def finding_summary(table: pd.DataFrame, n: int) -> dict:
    """The figures of the finding, from a tool_table and its n: n, most_used and most_wanted (each a
    tuple (tool, share)), second_wanted (the second most wanted, same form) and want_ratio (the share of
    the most wanted over the share of the second). The tuples and the ratio are None when they cannot
    be computed (nobody answered, no second tool, nobody wanted the second)."""
    # Everything starts at None: if nobody answered, return None and never 0.
    summary = {"n": n, "most_used": None, "most_wanted": None, "second_wanted": None, "want_ratio": None}
    if n == 0 or table.empty:
        return summary
    first = table.iloc[0]
    summary["most_used"] = (first["tool"], float(first["used_share"]))
    # Rank by the number of people who want the tool (most wanted first).
    by_want = table.sort_values(["want_users", "tool"], ascending=[False, True]).reset_index(drop=True)
    summary["most_wanted"] = (by_want.loc[0, "tool"], float(by_want.loc[0, "want_share"]))
    # The ratio = (number who want the 1st) / (number who want the 2nd). It measures "far ahead" (2.2 by default).
    if len(by_want) > 1:
        summary["second_wanted"] = (by_want.loc[1, "tool"], float(by_want.loc[1, "want_share"]))
        if by_want.loc[1, "want_users"] > 0:
            summary["want_ratio"] = float(by_want.loc[0, "want_users"] / by_want.loc[1, "want_users"])
    return summary


# The finding is true if the ratio is at least 1.5 AND at least 100 respondents answered. Used to choose the title.
def claim_holds(summary: dict) -> bool:
    """Whether the finding is true for these figures: the most wanted tool is wanted by at least
    CLAIM_MIN_RATIO times as many respondents as the second most wanted. False when it cannot be
    computed or when fewer than MIN_RESPONDENTS respondents answered."""
    if summary["n"] < common.MIN_RESPONDENTS or summary["want_ratio"] is None:
        return False
    return summary["want_ratio"] >= CLAIM_MIN_RATIO


# Population common to both years: respondents who named at least one model they used.
def _named_a_vendor(respondents: pd.DataFrame) -> pd.DataFrame:
    """The respondents who named at least one model vendor they used in the past year (2025: a model
    family; the 2025 table holds an empty text when only families without a 2026 vendor were named)."""
    return respondents[respondents["LLMHaveWorkedWith"].notna()]


# Compare 2025 and 2026 for each vendor present in both years, on the same population.
def compare_vendors(respondents_2026: pd.DataFrame, respondents_2025: pd.DataFrame):
    """The share of respondents who used each vendor present in both years (COMPARED_VENDORS), among the
    respondents who named at least one model they used in the past year, the same population in both
    years (docs/HARMONISATION.md section 4). Both tables must already have the same filters applied
    (Countries, organisation size; the 2025 table has no experience). Returns (table, n_2026, n_2025):
    one row per vendor, most used in 2026 first, with the columns vendor, users_2026, share_2026,
    users_2025, share_2025, change (2026 minus 2025: NaN when a year has fewer than MIN_RESPONDENTS
    respondents) and note (what a reader must know, empty text for most)."""
    # For each year: keep those who named a model, note their number (ns) and count the users of each vendor.
    counts, ns = {}, {}
    for year, respondents in ((2026, respondents_2026), (2025, respondents_2025)):
        named = _named_a_vendor(respondents)
        ns[year] = len(named)
        counts[year] = _users(named, "LLMHaveWorkedWith").reindex(COMPARED_VENDORS, fill_value=0)
    table = pd.DataFrame({"vendor": COMPARED_VENDORS})
    for year in (2026, 2025):
        table[f"users_{year}"] = counts[year].to_numpy(dtype=int)
        table[f"share_{year}"] = table[f"users_{year}"] / ns[year] if ns[year] else float("nan")
    # The change (2026 minus 2025) is only computed if both years have at least 100 respondents.
    enough = min(ns.values()) >= common.MIN_RESPONDENTS
    table["change"] = (table["share_2026"] - table["share_2025"]) if enough else float("nan")
    table["note"] = table["vendor"].map(VENDOR_NOTES).fillna("")
    table = table.sort_values(["users_2026", "vendor"], ascending=[False, True]).reset_index(drop=True)
    return table, ns[2026], ns[2025]
