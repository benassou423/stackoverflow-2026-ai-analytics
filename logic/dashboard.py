"""Indicators of the main dashboard. No Streamlit inside.

Every share comes with the number of respondents who answered the question behind it.
Check it without the app:
    uv run python -c "from logic import data, dashboard; print(dashboard.compute_kpis(data.load_respondents()))"
"""
import pandas as pd

from logic import common, harmonise

# The bar of the key figure that carries the claim (drawn in the accent colour).
KEY_BAR = "Trust it for important decisions"


def _share(flags: pd.Series):
    """Share of true among the answers received; None when there are none, never 0."""
    return float(flags.mean()) if len(flags) else None


def compute_kpis(respondents: pd.DataFrame) -> dict:
    """The indicators of the dashboard. A share that cannot be computed is None, never 0: with
    nobody answering, there is no share to give. Shares are fractions between 0 and 1, each
    next to the number of respondents who answered its question.
    - n_respondents: respondents in the selection
    - n_ai_answered, share_uses_ai, share_coding_assistant: the AI tools question (AISelect)
    - n_assistant_users, share_daily: among respondents who use a coding assistant, the share
      who use one daily (AIFreq_1); n_daily_answered of them answered the frequency question, and
      those who skipped it count as not daily
    - n_trust_answered, share_trust_important, share_trust_verify: the trust question (AITrust)"""
    uses_ai = respondents["uses_ai"].dropna().astype(bool)
    coding = common.selected(respondents, "AISelect", common.CODING_ASSISTANT)
    users = respondents.loc[coding[coding].index]
    trust = respondents["AITrust"].dropna()
    return {
        "n_respondents": len(respondents),
        "n_ai_answered": len(uses_ai),
        "share_uses_ai": _share(uses_ai),
        "share_coding_assistant": _share(coding),
        "n_assistant_users": len(users),
        "n_daily_answered": int(users["AIFreq_1"].notna().sum()),
        "share_daily": _share(users["AIFreq_1"] == "Daily"),
        "n_trust_answered": len(trust),
        "share_trust_important": _share(trust == common.TRUST_IMPORTANT),
        "share_trust_verify": _share(trust == common.TRUST_VERIFY),
    }


def claim_holds(kpis: dict) -> bool:
    """Whether the message of the dashboard is true for these indicators: a majority use a coding
    assistant, a majority of them daily, and trusting it for important decisions is at most half as
    common as trusting it when the output is easy to verify. False when an indicator is missing or
    rests on fewer than MIN_RESPONDENTS respondents."""
    needed = ["share_coding_assistant", "share_daily", "share_trust_important", "share_trust_verify"]
    sizes = [kpis["n_ai_answered"], kpis["n_assistant_users"], kpis["n_trust_answered"]]
    if any(kpis[key] is None for key in needed) or min(sizes) < common.MIN_RESPONDENTS:
        return False
    return (kpis["share_coding_assistant"] >= 0.5 and kpis["share_daily"] >= 0.5
            and kpis["share_trust_important"] <= kpis["share_trust_verify"] / 2)


def adoption_trust_gap(respondents: pd.DataFrame) -> pd.DataFrame:
    """The table behind the key figure, four rows from adoption to trust: label, share (a fraction,
    NaN when nobody answered), n (respondents who answered the question of that row)."""
    kpis = compute_kpis(respondents)
    rows = [
        ("Use any AI tool", kpis["share_uses_ai"], kpis["n_ai_answered"]),
        ("Use a coding assistant", kpis["share_coding_assistant"], kpis["n_ai_answered"]),
        ("Trust it when easy to verify", kpis["share_trust_verify"], kpis["n_trust_answered"]),
        (KEY_BAR, kpis["share_trust_important"], kpis["n_trust_answered"]),
    ]
    table = pd.DataFrame(rows, columns=["label", "share", "n"])
    table["share"] = table["share"].astype(float)          # None becomes NaN
    return table


def _indicator(values: pd.Series, test=None):
    """(share, n) of an indicator among the answers received: test is a function giving true or
    false for each answer, or None when the answers already are true or false."""
    answers = values.dropna()
    flags = answers.astype(bool) if test is None else test(answers)
    return _share(flags), len(answers)


def compare_years(respondents_2026: pd.DataFrame, respondents_2025: pd.DataFrame) -> pd.DataFrame:
    """The harmonised indicators of the dashboard, one row per indicator, as defined in
    docs/HARMONISATION.md. Columns: indicator, share_2026, n_2026, enough_2026, share_2025, n_2025,
    enough_2025, change (share_2026 - share_2025 as a fraction, NaN unless both years are enough),
    limit (what a reader must keep in mind). enough is true when n reaches MIN_RESPONDENTS; a share
    with enough false must not be shown. Both tables must already have the same filters applied.
    The attitude and complex-tasks questions were only asked to AI users in 2026, so both years are
    restricted to respondents with uses_ai true for these two indicators (docs/HARMONISATION.md)."""
    indicators = [
        ("Uses at least one AI tool", "uses_ai", None, False),
        ("Favourable attitude towards AI tools", "AISentiment", lambda a: a.isin(harmonise.FAVOURABLE), True),
        ("Handles complex tasks well or good", "AIComplex", lambda a: a.isin(harmonise.COMPLEX_WELL), True),
    ]
    limits = harmonise.COMPARISONS.set_index("Indicator")["Limit"]
    rows = []
    for name, column, test, users_only in indicators:
        table_2026, table_2025 = respondents_2026, respondents_2025
        if users_only:
            table_2026, table_2025 = (t[t["uses_ai"].fillna(False).astype(bool)] for t in (table_2026, table_2025))
        share_2026, n_2026 = _indicator(table_2026[column], test)
        share_2025, n_2025 = _indicator(table_2025[column], test)
        enough_2026, enough_2025 = (n >= common.MIN_RESPONDENTS for n in (n_2026, n_2025))
        rows.append({"indicator": name,
                     "share_2026": share_2026, "n_2026": n_2026, "enough_2026": enough_2026,
                     "share_2025": share_2025, "n_2025": n_2025, "enough_2025": enough_2025,
                     "change": share_2026 - share_2025 if enough_2026 and enough_2025 else float("nan"),
                     "limit": limits[name]})
    return pd.DataFrame(rows)
