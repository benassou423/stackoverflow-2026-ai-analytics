"""Analysis of the Trust axis: how far respondents trust what AI tools produce. No Streamlit inside.

The trust, attitude and complex-tasks questions were asked only to respondents who named an AI tool,
so every share here is among respondents who use an AI tool and answered the question.
Every function returns its table with the number of respondents who answered, and never fails on an
empty or tiny selection: a share that cannot be computed is None or NaN, never 0.
Check it without the app:
    uv run python -c "from logic import data, trust; print(trust.trust_ladder(data.load_respondents()))"
"""
import pandas as pd

from logic import common, dashboard, harmonise

# AITrust was asked only to respondents who use an AI tool, so every share below is among those.
# AITrust as a ladder, from no trust to the most trust; "Not sure" is apart, it is not a rung.
TRUST_LADDER = [
    "I do not trust it for most work tasks",
    "I trust it for low-risk work tasks only",
    common.TRUST_VERIFY,
    "I trust it for many tasks, but not important work decisions",
    common.TRUST_IMPORTANT,
]
# The sixth answer is not a rung: it stays in the denominator but is drawn apart.
NOT_SURE = "Not sure / I do not use AI tools"
TOP_RUNG = common.TRUST_IMPORTANT
# Groups of rungs used by the finding: 'trust stops at easy-to-verify work' = the first three rungs.
VERIFY_OR_LESS = TRUST_LADDER[:3]       # trust stops at work that is easy to verify, or earlier
MANY_TASKS = TRUST_LADDER[3:]           # the two top rungs

# Shorter text of each answer, for the labels of the figure.
SHORT_LABEL = {
    TRUST_LADDER[0]: "Do not trust it for most tasks",
    TRUST_LADDER[1]: "Low-risk tasks only",
    TRUST_LADDER[2]: "Easy-to-verify output",
    TRUST_LADDER[3]: "Many tasks, not important decisions",
    TRUST_LADDER[4]: "Many tasks, incl. important decisions",
    NOT_SURE: "Apart: not sure / do not use AI tools",
}

# The claim of the page needs few respondents at the top rung and a majority at the first three.
CLAIM_MAX_TOP = 0.10

# The six answers of AISentiment. 2025 labels are renamed to these in logic/harmonise.py.
# We show the six levels but never subtract them: 2025 'Favorable' is a stronger word than 2026 'Somewhat favorable'.
SENTIMENT_LEVELS = ["Very favorable", "Somewhat favorable", "Neutral", "Somewhat unfavorable",
                    "Very unfavorable", "Not sure"]

# AIFreq_1 was asked only to coding assistant users, so a frequency choice also narrows the population.
FREQUENCY_CHOICES = ["Daily", "Weekly", "Monthly or Infrequent"]       # AIFreq_1

# The indicators the reader can explore: name -> (column, answers that count as true).
INDICATORS = {
    "Trusts AI output for many tasks": ("AITrust", MANY_TASKS),
    # Same definitions of 'favourable' and 'complex tasks well' as the 2025 comparison, so both years count the same answers.
    "Favourable attitude towards AI tools": ("AISentiment", harmonise.FAVOURABLE),
    "Handles complex tasks well or good": ("AIComplex", harmonise.COMPLEX_WELL),
}
# The dimensions the reader can choose: name -> column of the table.
DIMENSIONS = {
    "How often a coding assistant is used": "AIFreq_1",
    "Years of professional experience": "experience_band",
    "Organisation size": "org_size_group",
}


def filter_by_frequency(respondents: pd.DataFrame, frequency=()) -> pd.DataFrame:
    """The respondents whose frequency of use of a coding assistant (AIFreq_1) is one of the choices.
    An empty choice means no filter. A choice keeps only coding assistant users who answered the
    frequency question. Returns a subset; the table received is never modified."""
    # Empty choice = no filter, so the default view keeps everybody.
    if not len(frequency):
        return respondents
    return respondents[respondents["AIFreq_1"].isin(frequency)]


def _share_of(table: pd.DataFrame, answers, n: int):
    """Share of the respondents who answered whose answer is one of `answers`; None when n is 0."""
    # Nobody answered: return None (shown as n/a), never 0%, which would be a false share.
    if n == 0:
        return None
    # Add the counts of the wanted answers and divide by n (everyone who answered).
    return float(table.loc[table["answer"].isin(answers), "respondents"].sum() / n)


def trust_ladder(respondents: pd.DataFrame):
    """The trust ladder (AITrust). Returns (table, n): one row per answer, the five rungs from no trust
    to the most trust, then "Not sure" apart; columns answer, label, respondents, share (NaN when
    nobody answered). n is the number of respondents who answered the question: the denominator of
    every share, "Not sure" included."""
    # Count each answer among the respondents who answered; 'order' fixes the rung order.
    table, n = common.single_choice_shares(respondents, "AITrust", order=TRUST_LADDER + [NOT_SURE])
    # Short labels are only for the figure; the full answer stays in 'answer'.
    table.insert(1, "label", table["answer"].map(SHORT_LABEL))
    return table, n


def ladder_summary(respondents: pd.DataFrame) -> dict:
    """The figures of the finding, each a fraction or None when nobody answered, with n:
    n, share_top (the top rung), share_verify_or_less (the first three rungs), share_many_tasks
    (the two top rungs), share_verify (the rung "easy to verify")."""
    # Reuse the ladder so every figure of the finding has the same denominator n.
    table, n = trust_ladder(respondents)
    return {"n": n,
            "share_top": _share_of(table, [TOP_RUNG], n),
            "share_verify_or_less": _share_of(table, VERIFY_OR_LESS, n),
            "share_many_tasks": _share_of(table, MANY_TASKS, n),
            "share_verify": _share_of(table, [common.TRUST_VERIFY], n)}


def claim_holds(summary: dict) -> bool:
    """Whether the finding is true for these figures: a majority trust AI output at most for work they
    can easily verify, and at most CLAIM_MAX_TOP trust it for important decisions. False when a share
    is missing or rests on fewer than MIN_RESPONDENTS respondents."""
    # Never claim anything on a missing share or on fewer than 100 respondents (common.MIN_RESPONDENTS).
    if summary["share_top"] is None or summary["n"] < common.MIN_RESPONDENTS:
        return False
    # The sentence of the page: a majority stops at easy-to-verify work and very few reach the top rung.
    return summary["share_verify_or_less"] >= 0.5 and summary["share_top"] <= CLAIM_MAX_TOP


def indicator_by_group(respondents: pd.DataFrame, indicator: str, by: str):
    """One indicator of INDICATORS for each group of the column `by` (a value of DIMENSIONS).
    Returns (table, n): the table of common.share_by_group (group, respondents, share, enough),
    the groups in their natural order (the frequencies from daily to infrequent); n is the number
    of respondents counted in a group, those who answered the question of the indicator and have a
    group. A group with enough false must not be drawn."""
    # Each indicator is a column plus the answers that count as true.
    column, true_answers = INDICATORS[indicator]
    # True/False per respondent; those who did not answer the question stay missing, so they are not in n.
    answers = respondents[column]
    flag = answers.isin(true_answers).astype("boolean").where(answers.notna())
    # share_by_group gives, for each group, n, the share and 'enough' (at least 100 respondents).
    table = common.share_by_group(respondents, flag, by)
    # Frequencies are put in natural order (daily first); a frequency nobody has is dropped.
    if by == "AIFreq_1":
        table = table.set_index("group").reindex(FREQUENCY_CHOICES).dropna(subset=["respondents"]).reset_index()
        # reindex turns these columns into floats/objects, so we put back integers and booleans.
        table["respondents"] = table["respondents"].astype(int)
        table["enough"] = table["enough"].astype(bool)
    # n = respondents counted in a group: they answered the question and have a group.
    return table, int(table["respondents"].sum())


def avoid_reasons(respondents: pd.DataFrame):
    """The answers to AIAvoid (the reason to avoid AI at work, or none), most given first.
    Returns (table, n) as common.single_choice_shares. Unlike the three other questions, AIAvoid was
    also asked to respondents who do not use AI tools, so n counts users and non-users."""
    # No restriction to AI users here: AIAvoid was also asked to non-users.
    return common.single_choice_shares(respondents, "AIAvoid")


def _users_only(respondents: pd.DataFrame) -> pd.DataFrame:
    """The respondents with uses_ai true (the ones both years asked, see docs/HARMONISATION.md)."""
    # uses_ai can be missing (AISelect skipped); a missing value counts as not a user.
    return respondents[respondents["uses_ai"].fillna(False).astype(bool)]


def compare_attitude(respondents_2026: pd.DataFrame, respondents_2025: pd.DataFrame):
    """The six levels of the attitude (AISentiment, 2025 labels already renamed) in both years,
    among respondents who use an AI tool and answered. Returns (table, n_2026, n_2025): the table
    has one row per level with the columns level, respondents_2026, share_2026, respondents_2025,
    share_2025 (NaN when nobody answered). Both tables must already have the same filters applied."""
    # Both years are limited to AI users (docs/HARMONISATION.md): 2026 asked only users but 2025 asked non-users too.
    # Without this the two years would describe different groups.
    table_2026, n_2026 = common.single_choice_shares(_users_only(respondents_2026), "AISentiment", SENTIMENT_LEVELS)
    table_2025, n_2025 = common.single_choice_shares(_users_only(respondents_2025), "AISentiment", SENTIMENT_LEVELS)
    # Put the two years side by side, one row per level, in the same order.
    table = pd.DataFrame({"level": SENTIMENT_LEVELS,
                          "respondents_2026": table_2026["respondents"], "share_2026": table_2026["share"],
                          "respondents_2025": table_2025["respondents"], "share_2025": table_2025["share"]})
    return table, n_2026, n_2025


def compare_indicators(respondents_2026: pd.DataFrame, respondents_2025: pd.DataFrame) -> pd.DataFrame:
    """The favourable attitude and the complex-tasks indicator in both years, among AI users in both
    years: the two rows of dashboard.compare_years that concern the questions of this axis, with its
    columns (indicator, share and n and enough of each year, change, limit)."""
    # The caller shows the change of the grouped share only, never level by level.
    # the first row of compare_years is "uses at least one AI tool", which belongs to the Adoption axis
    return dashboard.compare_years(respondents_2026, respondents_2025).iloc[1:].reset_index(drop=True)
