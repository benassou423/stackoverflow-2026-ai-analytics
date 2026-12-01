"""Analysis of the Adoption axis: who uses AI tools at work, which kind, how often. No Streamlit inside.

The AI tools question (AISelect) was shown to every respondent who reached it, users and non-users, so
the shares of a kind of tool are among the respondents who answered it. The frequency of each kind
(AIFreq_1 to AIFreq_4) was shown only to those who ticked that kind, and the workday question (AIDaily)
only to those who use at least one kind of tool every day.
Every function returns its table with the number of respondents who answered, and never fails on an
empty or tiny selection: a share that cannot be computed is None or NaN, never 0.
Check it without the app:
    uv run python -c "from logic import data, adoption; print(adoption.kind_shares(data.load_respondents()))"
"""
import pandas as pd

from logic import common

# The four kinds of AI tools of AISelect; AIFreq_i is the frequency of the i-th kind.
KINDS = [common.CODING_ASSISTANT, "General-purpose AI chat tools", "AI agents or automated workflows",
         "Internal AI tools built by my company"]
# kind of tool -> its frequency column (AIFreq_1 for the first kind, and so on)
FREQUENCY_COLUMN = {kind: f"AIFreq_{i}" for i, kind in enumerate(KINDS, start=1)}
MAINSTREAM = KINDS[:2]          # the claim: these two are used by a majority...
MINORITY = KINDS[2:]            # ...and these two by a minority

# Natural display order of answers (the CSV holds plain text, with no order of its own)
FREQUENCY_ORDER = ["Daily", "Weekly", "Monthly or Infrequent"]
WORKDAY_ORDER = ["<1 hour and not every day", "<1 hour every day", "1-2 hours/day", "2-4 hours/day", "4+ hours/day"]
AGE_ORDER = ["Under 18 years old", "18-24 years old", "25-34 years old", "35-44 years old",
             "45-54 years old", "55-64 years old", "65 years or older"]       # "Prefer not to say" is no age

# The dimensions the reader can choose in Explore: displayed name -> column of the table.
DIMENSIONS = {"Role": "Role", "Years of professional experience": "experience_band",
              "Organisation size": "org_size_group", "Age": "Age"}
# The dimensions the 2025 file has too: the others (role, age) are not in the harmonised 2025 table.
COMPARE_DIMENSIONS = {"Years of professional experience": "experience_band", "Organisation size": "org_size_group"}

MAX_ROLES_DRAWN = 12        # a bar per role is unreadable beyond this: the most frequent roles are drawn


def role_options(respondents: pd.DataFrame) -> list[str]:
    """The roles with at least MIN_RESPONDENTS respondents who answered the AI tools question, sorted
    alphabetically: the options of the role filter. Fewer roles than the survey has, so that no option
    leads to an empty page."""
    # count only the respondents who answered AISelect (otherwise roles without data would be offered)
    roles = respondents.loc[respondents["AISelect"].notna(), "Role"].value_counts()
    return sorted(roles[roles >= common.MIN_RESPONDENTS].index)


def kind_shares(respondents: pd.DataFrame):
    """Share of respondents using each kind of tool, among those who answered the AI tools question.
    Returns (table, n): one row per kind in the order of KINDS, with the columns kind, respondents,
    share (NaN when nobody answered); n is the number of respondents who answered. A kind is matched
    exactly, so "I don’t use AI tools" is never a kind."""
    # multi_choice_shares splits AISelect on ";" and counts each option; n = those who answered
    table, n = common.multi_choice_shares(respondents, "AISelect")
    # keep only the 4 kinds, in the wanted order; a kind nobody ticked appears with 0
    table = table.set_index("option").reindex(KINDS)
    table["respondents"] = table["respondents"].fillna(0).astype(int)
    table["share"] = table["respondents"] / n if n else float("nan")
    return table.rename_axis("kind").reset_index(), n


def summary(respondents: pd.DataFrame) -> dict:
    """The figures of the finding, each a fraction or None when nobody answered the AI tools question:
    n, share_of (a dict kind -> share) and share_several (two or more kinds of tool), all among the
    respondents who answered that question, non-users included."""
    table, n = kind_shares(respondents)
    answers = respondents["AISelect"].dropna()
    # for each respondent: how many of the 4 kinds did they tick? (exact test on the list of options)
    kinds_used = answers.str.split(";").apply(lambda options: sum(kind in options for kind in KINDS))
    return {"n": n,
            "share_of": {kind: (share if n else None) for kind, share in zip(table["kind"], table["share"])},
            "share_several": float((kinds_used >= 2).mean()) if n else None}


def claim_holds(figures: dict) -> bool:
    """Whether the finding is true for these figures: both mainstream kinds (coding assistants, chat tools)
    are used by at least half of the respondents and both minority kinds (agents, internal tools) by
    fewer than half. False when a share is missing or rests on fewer than MIN_RESPONDENTS respondents."""
    if figures["n"] < common.MIN_RESPONDENTS or any(s is None for s in figures["share_of"].values()):
        return False
    shares = figures["share_of"]
    return all(shares[k] >= 0.5 for k in MAINSTREAM) and all(shares[k] < 0.5 for k in MINORITY)


def adoption_by_group(respondents: pd.DataFrame, kind: str, by: str):
    """The share using `kind` for each group of the column `by` (a value of DIMENSIONS), among the
    respondents who answered the AI tools question and have a group. Returns (table, n): the table of
    common.share_by_group (group, respondents, share, enough) plus `drawn` (true when the group has
    enough respondents and, for roles, is among the MAX_ROLES_DRAWN most frequent); n is the number of
    respondents counted in a group. Groups in their natural order (age and experience from youngest to
    oldest, roles by number of respondents)."""
    # flag: true if the respondent ticked the kind, false if they answered without ticking it, missing if
    # they did not answer AISelect (reindexed on all respondents so that the missing ones are not counted)
    flag = common.selected(respondents, "AISelect", kind).reindex(respondents.index).astype("boolean")
    table = common.share_by_group(respondents, flag, by)
    if by == "Age":
        # share_by_group sorts ages alphabetically: put the natural order back
        table = table.set_index("group").reindex([a for a in AGE_ORDER if a in set(table["group"])]).reset_index()
    elif by == "Role":
        # most frequent roles first (stable sort: on a tie, the alphabetical order stays)
        table = table.sort_values("respondents", ascending=False, kind="stable").reset_index(drop=True)
    table["drawn"] = table["enough"]
    if by == "Role":
        # beyond the first 12 roles nothing is drawn (they stay in the Data tab)
        table.loc[table.index >= MAX_ROLES_DRAWN, "drawn"] = False
    return table, int(table["respondents"].sum())


def frequency_of_kind(respondents: pd.DataFrame, kind: str):
    """How often `kind` is used (Daily, Weekly, Monthly or Infrequent), among the respondents who ticked
    it and answered its frequency question. Returns (table, n) as common.single_choice_shares."""
    # the AIFreq_i column is empty for those who did not tick the kind: the function's dropna leaves them out
    return common.single_choice_shares(respondents, FREQUENCY_COLUMN[kind], order=FREQUENCY_ORDER)


def workday_of_daily_users(respondents: pd.DataFrame, kind: str):
    """How much of the workday AI tools are used (AIDaily), among the respondents who use `kind` daily
    and answered that question. AIDaily was shown to everyone who uses any kind of tool daily and covers
    all kinds, not only `kind`. Returns (table, n) as common.single_choice_shares."""
    daily = respondents[respondents[FREQUENCY_COLUMN[kind]] == "Daily"]
    return common.single_choice_shares(daily, "AIDaily", order=WORKDAY_ORDER)


def compare_uses_ai(respondents_2026: pd.DataFrame, respondents_2025: pd.DataFrame, by: str):
    """The share using at least one AI tool (uses_ai, the only adoption indicator harmonised, see
    docs/HARMONISATION.md) in both years, by group of `by` (a value of COMPARE_DIMENSIONS). Returns
    (table, n_2026, n_2025): one row per group with the columns group, respondents_2026, share_2026,
    enough_2026, respondents_2025, share_2025, enough_2025 and change (a fraction, NaN unless both years
    have enough respondents); n_2026 and n_2025 count the respondents who answered the AI tools question
    and have a group. Both tables must already have the same filters applied."""
    # one table per year: share of uses_ai by group (the same shared function for both years)
    tables = [common.share_by_group(t, t["uses_ai"], by).set_index("group")
              for t in (respondents_2026, respondents_2025)]
    groups = common.GROUP_ORDER[by]
    table = pd.DataFrame(index=pd.Index(groups, name="group"))
    for year, per_group in zip((2026, 2025), tables):
        per_group = per_group.reindex(groups)       # every group, even one missing in a year
        table[f"respondents_{year}"] = per_group["respondents"].fillna(0).astype(int)
        table[f"share_{year}"] = per_group["share"].astype(float)
        table[f"enough_{year}"] = table[f"respondents_{year}"] >= common.MIN_RESPONDENTS
    # the change is computed only when both years have at least 100 respondents in the group
    both = table["enough_2026"] & table["enough_2025"]
    table["change"] = (table["share_2026"] - table["share_2025"]).where(both)
    return table.reset_index(), int(table["respondents_2026"].sum()), int(table["respondents_2025"].sum())
