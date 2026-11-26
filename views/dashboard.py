import streamlit as st

import ui
from logic import common, dashboard, harmonise

CLAIM = "Coding assistants are already everyday tools, but trust stops where verification stops"

respondents = ui.get_respondents(2026)

# ---------------------------------------------------------------- filters (sidebar)
countries, version = ui.shared_filters()
with st.sidebar:
    org_sizes = st.multiselect(
        "Organisation size", options=list(common.ORG_SIZE_GROUPS), default=[], key=f"org_sizes_{version}",
        placeholder="Empty selection = all sizes",
        help="Number of employees of the organisation, in four groups: " + " · ".join(common.ORG_SIZE_GROUPS)
             + ". Freelancers count in Fewer than 20. Respondents who answered \"I don’t know\" are in no group.")
    experience = st.multiselect(
        "Years of professional experience", options=common.EXPERIENCE_BANDS, default=[],
        key=f"experience_{version}", placeholder="Empty selection = all levels",
        help="Years of work experience (WorkExp), in four bands: " + " · ".join(common.EXPERIENCE_BANDS)
             + ". Respondents who did not give it are in no band.")
    ui.reset_button()

    st.subheader("About")
    st.write("Built for an IT services company of the French market that is equipping its engineering "
             "teams with coding assistants: do respondents already use them, and do they trust them?")
    st.caption("Source: Stack Overflow Developer Survey 2026 (2025 for the comparisons). The respondents "
               "are volunteers who answered an online survey: the shares describe them, not everyone "
               "who works in software.")

selection = common.filter_respondents(respondents, countries, org_sizes, experience)
kpis = dashboard.compute_kpis(selection)
is_default = countries == common.ALL_COUNTRIES and not org_sizes and not experience

# ---------------------------------------------------------------- header
# The title only claims what the current selection supports.
if kpis["n_ai_answered"] < common.MIN_RESPONDENTS:
    title = "AI coding assistants at work: too few respondents in this selection"
elif is_default:
    title = CLAIM
elif dashboard.claim_holds(kpis):
    title = (f"In this selection, {ui.percent(kpis['share_coding_assistant'], kpis['n_ai_answered'], 0)} of respondents "
             f"use an AI coding assistant, {ui.percent(kpis['share_daily'], kpis['n_daily_answered'], 0)} of them "
             f"every day; only {ui.percent(kpis['share_trust_important'], kpis['n_trust_answered'], 0)} trust AI "
             "output for important work decisions")
else:
    title = "AI coding assistants at work: adoption and trust in this selection"
st.title(title)

scope = []
if org_sizes:
    scope.append("organisation size " + ", ".join(org_sizes))
if experience:
    scope.append("experience " + ", ".join(e.lower() for e in experience))
filters_text = " (" + "; ".join(scope) + ")" if scope else ""
who = "Respondents in work" + (f" living in {countries}" if countries != common.ALL_COUNTRIES else "") + filters_text
ui.population_caption(who, 2026, kpis["n_respondents"],
                      note=f"{kpis['n_ai_answered']:,} answered the AI tools question · "
                           f"source: Stack Overflow Developer Survey 2026")

message, compare, population = st.tabs(["The message", "Compare with 2025", "Population and method"])

# The tabs are filled in this order because the message tab can end the run (see ui.require_minimum):
# the two others must already be drawn.
# ---------------------------------------------------------------- tab 3: population and method
with population:
    st.subheader("How the population is built")
    st.dataframe(ui.get_funnel(2026), hide_index=True,
                 column_config={"step": "Condition", "respondents": "Respondents left", "removed": "Removed"})
    st.caption("All respondents of the 2026 file, all countries, before the filters of this page.")
    st.markdown(
        "**Population.** Respondents of the 2026 survey who are in work: employed, or independent "
        "contractor, freelancer or self-employed. The AI questions are asked about the role at work, so "
        "students, retired and unemployed respondents are out of scope.\n\n"
        "**One n per question.** Many respondents stop before the end of the questionnaire, so each "
        "question was answered by a different number of respondents. Every figure shows the number who "
        "answered its own question, after the filters.\n\n"
        "**Trust.** The trust question was asked only to respondents who use an AI tool: non-users were not "
        "asked, and the respondents who skipped it are left out. In the table above, the step on the trust "
        "question removes both groups.\n\n"
        "**Daily use.** Counted among the respondents who use a coding assistant and answered the "
        "frequency question; those who skipped it are left out of this share.\n\n"
        f"**Minimum of {common.MIN_RESPONDENTS} respondents.** A share on fewer respondents is not drawn: "
        "at n = 100 a share near 50% is known to about ±10 points (2 × √(0.5 × 0.5 / 100)), the widest "
        "margin we accept when comparing groups.\n\n"
        "**Volunteers.** The respondents chose to answer an online survey. The app says \"respondents\" "
        "and never presents a share as the share of everyone who works in software.")

# ---------------------------------------------------------------- tab 2: compare with 2025
with compare:
    compare_on = st.toggle("Compare with the 2025 survey", value=False, key=f"compare_{version}",
                           help="Off by default: the 2025 file (141 MB) is only read when you ask. The same "
                                "filters are applied to both years.")
    if not compare_on:
        st.caption("Turn it on to see 2025 next to 2026. Only the questions that can be brought to a common "
                   "form are compared.")
    else:
        selection_2025 = common.filter_respondents(ui.get_respondents(2025), countries, org_sizes, experience)
        table = dashboard.compare_years(selection, selection_2025)
        for column, row in zip(st.columns(len(table)), table.itertuples()):
            column.metric(row.indicator, ui.percent(row.share_2026, row.n_2026), delta=ui.points_vs_2025(row.change),
                          delta_color="off", help=row.limit)
            column.caption(f"2025: {ui.percent(row.share_2025, row.n_2025)} (n = {row.n_2025:,}) · "
                           f"2026: {ui.percent(row.share_2026, row.n_2026)} (n = {row.n_2026:,})")
        st.caption(f"{who} · 2025 and 2026 · same filters on both years, n of each year under each figure · "
                   "volunteers who answered an online survey: the shares describe these respondents only")
        for row in table.itertuples():
            st.caption(f"**{row.indicator}.** {row.limit}")
        with st.expander("What is compared, and how the 2025 answers are brought to the 2026 form"):
            st.dataframe(harmonise.COMPARISONS, hide_index=True)
            st.caption("The first three rows are shown on this page. A question that cannot be harmonised "
                       "is not compared (docs/HARMONISATION.md).")

# ---------------------------------------------------------------- tab 1: the message
with message:
    ui.require_minimum(kpis["n_ai_answered"], "the AI tools question")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Respondents in work", f"{kpis['n_respondents']:,}",
              help="Respondents in work who match the filters.")
    c2.metric("Use a coding assistant", ui.percent(kpis["share_coding_assistant"], kpis["n_ai_answered"]),
              help=f"Share of the {kpis['n_ai_answered']:,} respondents who answered the AI tools question "
                   "and ticked \"AI coding assistants or coding agents\".")
    c3.metric("Daily, among users", ui.percent(kpis["share_daily"], kpis["n_daily_answered"]),
              help=f"Share of the {kpis['n_daily_answered']:,} respondents who use a coding assistant and "
                   "answered the frequency question who use it daily. Those who skipped it are left out.")
    c4.metric("Trust for important decisions", ui.percent(kpis["share_trust_important"], kpis["n_trust_answered"]),
              help=f"Share of the {kpis['n_trust_answered']:,} respondents who use an AI tool and answered the "
                   "trust question (non-users were not asked) and trust AI output for many tasks, including important work decisions.")
    ui.population_caption(who, 2026, kpis["n_ai_answered"],
                          note=f"use a coding assistant: the respondents who answered the AI tools question · daily: "
                               f"the {kpis['n_daily_answered']:,} who use a coding assistant and answered the frequency "
                               f"question · trust: the {kpis['n_trust_answered']:,} who use an AI tool and answered the trust "
                               "question (non-users were not asked)")

    gap = dashboard.adoption_trust_gap(selection)
    figure_title = ("Respondents use assistants far more than they trust them for important decisions"
                    if dashboard.claim_holds(kpis) else "From adoption to trust")
    ui.share_bars(gap["label"].tolist(), gap["share"].tolist(), figure_title,
                  highlight=[dashboard.KEY_BAR], ns=gap["n"].tolist())
    ui.population_caption(who, 2026, kpis["n_ai_answered"],
                          note=f"use: respondents who answered the AI tools question; trust: the "
                               f"{kpis['n_trust_answered']:,} who use an AI tool and answered the trust question "
                               "(non-users were not asked, so the bars have different bases)")

    if countries == common.ALL_COUNTRIES:
        france = dashboard.compute_kpis(common.filter_respondents(respondents, "France", org_sizes, experience))
        if france["n_ai_answered"] >= common.MIN_RESPONDENTS:
            st.info(
                f"**And in France?** Among the {france['n_ai_answered']:,} respondents in work living in France"
                f"{filters_text} who answered the AI tools question, {ui.percent(france['share_uses_ai'], france['n_ai_answered'])} "
                f"use at least one AI tool and {ui.percent(france['share_coding_assistant'], france['n_ai_answered'])} "
                f"a coding assistant; among the {france['n_daily_answered']:,} users who answered the frequency "
                f"question, {ui.percent(france['share_daily'], france['n_daily_answered'])} use it daily. Of the {france['n_trust_answered']:,} who answered the trust "
                f"question, {ui.percent(france['share_trust_important'], france['n_trust_answered'])} trust it for "
                f"important work decisions and {ui.percent(france['share_trust_verify'], france['n_trust_answered'])} "
                "when the output is easy to verify.")
