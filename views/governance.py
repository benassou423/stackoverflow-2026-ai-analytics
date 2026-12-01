import streamlit as st

import ui
from logic import common, governance as g

CLAIM = "Plausible but wrong code is the AI mistake that costs the most time: 7 in 10 AI users name it"
POLICY_CHOICES = list(g.POLICY_LABELS.values())

respondents = ui.get_respondents(2026)

# ---------------------------------------------------------------- filters (sidebar)
countries, version = ui.shared_filters()
with st.sidebar:
    org_sizes = st.multiselect(
        "Organisation size", options=g.ORG_ORDER, default=[], key=f"org_sizes_{version}",
        placeholder="Empty selection = all sizes",
        help="Number of employees of the organisation, in four groups. Respondents who answered \"I don’t know\" "
             "are in no group.")
    experience = st.multiselect(
        "Years of professional experience", options=common.EXPERIENCE_BANDS, default=[],
        key=f"experience_{version}", placeholder="Empty selection = all levels",
        help="Years of work experience (WorkExp), in four bands. Respondents who did not give it are in no band.")
    policies = st.multiselect(
        "AI policy of the organisation", options=POLICY_CHOICES, default=[], key=f"policies_{version}",
        placeholder="Empty selection = all policies",
        help="How the organisation frames AI use today (AIUse), from optional to measured in performance. "
             "Respondents who skipped the question are in no policy.")
    ui.reset_button()

    st.subheader("About this axis")
    st.write("What goes wrong with AI output, how it is checked before use, and how organisations frame AI use.")
    st.caption("Population: AI users for the mistakes and the checks; respondents in work for the AI policy, the "
               "adoption criteria and the usage measures. The questions are new in 2026: there is no comparison "
               "with 2025. \"I do not use AI tools.\" is an answer of the checks question, asked to AI users, and "
               "is kept and counted.")

selection = g.filter_selection(respondents, countries, org_sizes, experience, policies)
is_default = countries == common.ALL_COUNTRIES and not org_sizes and not experience and not policies

# The tables are computed once, then used by the title, the tabs and the figures.
mistakes_table, n_users = g.mistakes(selection)
plausible = g.share_of(mistakes_table, g.PLAUSIBLE_WRONG)
holds = g.top_mistake_claim_holds(mistakes_table, n_users)
checks_table, n_checks = g.checks(selection)

# ---------------------------------------------------------------- header
# The title only claims what the current selection supports.
if n_users < common.MIN_RESPONDENTS:
    title = "AI mistakes that cost the most time: too few respondents in this selection"
elif is_default:
    title = CLAIM
elif holds:
    title = (f"In this selection, {ui.percent(plausible, n_users, 0)} of AI users name plausible but wrong code "
             "as the AI mistake that costs the most time")
else:
    title = "AI mistakes that cost the most time, in this selection"
st.title(title)

scope = []
if org_sizes:
    scope.append("organisation size " + ", ".join(org_sizes))
if experience:
    scope.append("experience " + ", ".join(e.lower() for e in experience))
if policies:
    scope.append("AI policy " + ", ".join(policies))
filters_text = " (" + "; ".join(scope) + ")" if scope else ""
who = "AI users in work" + (f" living in {countries}" if countries != common.ALL_COUNTRIES else "") + filters_text
ui.population_caption(who, 2026, n_users, note="the AI mistakes question; each figure names its own population")

finding, explore, data_tab = st.tabs(["The finding", "Explore", "Data"])

# The tabs are filled in this order because the finding tab can end the run (see ui.require_minimum):
# the two others must already be drawn.
# ---------------------------------------------------------------- tab 2: explore
with explore:
    st.subheader("What AI users do before using an AI answer")
    if not checks_table.empty:
        ui.share_bars(checks_table["option"].tolist(), checks_table["share"].tolist(),
                      "Share of AI users who tick each check before using an AI answer",
                      ns=[n_checks] * len(checks_table))
    ui.population_caption("AI users who answered the checks question", 2026, n_checks,
                          note="several answers · \"I do not use AI tools.\" is an answer of this question, kept")

    st.subheader("One check, compared across groups")
    check = st.selectbox("Check to compare", options=g.CHECK_OPTIONS, index=g.CHECK_OPTIONS.index("Use as-is"),
                         key=f"check_{version}",
                         help="The check whose share is compared across the groups below.")
    compare_by = st.radio("Compare across", ["AI policy of the organisation", "Organisation size"], index=0,
                          key=f"compare_by_{version}", horizontal=True,
                          help="The groups of the comparison. A group with fewer than 100 respondents is left out "
                               "and counted.")
    by = "policy" if compare_by.startswith("AI policy") else "org_size"
    by_text = "AI policy of the organisation" if by == "policy" else "organisation size"
    if by == "policy" and policies:
        st.info("Not drawn: with a filter on the AI policy, comparing across AI policies would only restate the "
                "filter. Choose organisation size instead.")
    else:
        groups, n_groups = g.check_by_group(selection, check, by)
        counted = groups[groups["enough"]]
        left_out = int(((~groups["enough"]) & (groups["respondents"] > 0)).sum())
        grouping = "AI policy of their organisation" if by == "policy" else "organisation size"
        if counted.empty:
            st.info("Too few respondents in each group with these filters: no group is drawn.")
        else:
            ui.share_bars(counted["group"].tolist(), counted["share"].tolist(),
                          f"Share of AI users who tick \"{check}\", by {by_text}",
                          ns=counted["respondents"].tolist())
        ui.population_caption(
            f"AI users who answered the checks question and gave the {grouping}", 2026,
            n_groups,
            note=(f"{left_out} group(s) with fewer than 100 respondents left out and counted in the Data tab"
                  if left_out else ""))

    st.subheader("How organisations frame AI use, by organisation size")
    if policies:
        st.info("Not drawn: with a filter on the AI policy, this view would only restate the filter.")
    else:
        size_table, n_both = g.policy_by_size(selection)
        # One row per policy, one column per size, the n of each size in its header: the sizes can be compared
        # at a glance. ui.percent writes "n/a" under 100 respondents, as everywhere else.
        matrix, sizes = g.policy_by_size_matrix(size_table)
        shown = matrix.astype(object)
        for size in matrix.columns:
            shown[size] = [ui.percent(share, sizes[size]) for share in matrix[size]]
        shown.columns = [f"{size} (n = {int(sizes[size]):,})" for size in matrix.columns]
        st.dataframe(shown.rename_axis("AI policy of the organisation"))
        ui.population_caption("Respondents in work who answered the AI policy question and gave their organisation size",
                              2026, n_both, note="each column adds up to 100% of its size · n/a under 100 respondents")

    criteria, n_criteria = g.adoption_criteria(selection)
    st.subheader("Criteria that matter most to adopt an AI tool")
    if not criteria.empty:
        ui.share_bars(criteria["option"].tolist(), criteria["share"].tolist(),
                      "Criteria that matter most to adopt an AI tool, most cited first",
                      ns=[n_criteria] * len(criteria))
    ui.population_caption("Respondents in work who answered the adoption question", 2026, n_criteria,
                          note="up to three answers, AI users and non-users alike")

    measures, n_measures = g.usage_measures(selection)
    st.subheader("What organisations did about AI usage and spending")
    if not measures.empty:
        ui.share_bars(measures["option"].tolist(), measures["share"].tolist(),
                      "What organisations did about AI usage and spending, most cited first",
                      ns=[n_measures] * len(measures))
    ui.population_caption("Respondents in work who answered the usage and spending question", 2026, n_measures,
                          note="several answers, AI users and non-users alike")

# ---------------------------------------------------------------- tab 3: data
with data_tab:
    st.caption("No comparison with 2025: these questions are new in 2026 (docs/HARMONISATION.md). "
               "A share on fewer than 100 respondents is left empty; its count stays.")
    share_format = st.column_config.NumberColumn("Share", format="percent")
    st.markdown(f"**AI mistakes that cost the most time** · AI users · n = {n_users:,}")
    st.dataframe(mistakes_table, hide_index=True, column_config={
        "option": "AI mistake", "respondents": "Respondents", "share": share_format})
    st.markdown(f"**Checks before using an AI answer** · AI users · n = {n_checks:,}")
    st.dataframe(checks_table, hide_index=True, column_config={
        "option": "Check", "respondents": "Respondents", "share": share_format})
    policy_table, n_policy = g.policies(selection)
    st.markdown(f"**AI policy of the organisation** · respondents in work who answered · n = {n_policy:,}")
    if policies:
        st.caption("Not shown: with a filter on the AI policy, this table would only restate the filter.")
    else:
        st.dataframe(policy_table, hide_index=True, column_config={
            "policy": "AI policy", "respondents": "Respondents", "share": share_format, "enough": "100 or more"})
    if by == "policy" and policies:
        st.markdown(f"**Check by group** · {check} · AI users who answered the checks question · {by_text}")
        st.caption("Not drawn: with a filter on the AI policy, this table would only restate the filter.")
    else:
        group_table, n_groups = g.check_by_group(selection, check, by)
        st.markdown(f"**Check by group** · {check} · AI users who answered the checks question and gave the "
                    f"grouping answer · {by_text} · n = {n_groups:,}")
        st.dataframe(group_table, hide_index=True, column_config={
            "group": "Group", "respondents": "Respondents who gave the grouping answer", "share": share_format,
            "enough": "100 or more"})
    if policies:
        st.markdown("**AI policy by organisation size**")
        st.caption("Not shown: with a filter on the AI policy, this table would only restate the filter.")
    else:
        size_data, n_size = g.policy_by_size(selection)
        st.markdown(f"**AI policy by organisation size** · respondents in work who answered both questions · "
                    f"n = {n_size:,}")
        st.dataframe(size_data, hide_index=True, column_config={
            "policy": "AI policy", "org_size": "Organisation size", "respondents": "Respondents of this size",
            "share": share_format, "enough": "100 or more"})
    adoption_table, _ = g.adoption_criteria(selection)
    st.markdown(f"**Criteria to adopt an AI tool** · respondents in work · n = {n_criteria:,}")
    st.dataframe(adoption_table, hide_index=True, column_config={
        "option": "Criterion", "respondents": "Respondents", "share": share_format})
    measures_table, _ = g.usage_measures(selection)
    st.markdown(f"**Usage and spending measures** · respondents in work · n = {n_measures:,}")
    st.dataframe(measures_table, hide_index=True, column_config={
        "option": "Measure", "answer": "Full answer", "respondents": "Respondents", "share": share_format})

# ---------------------------------------------------------------- tab 1: the finding
with finding:
    ui.require_minimum(n_users, "the AI mistakes question")

    c1, c2, c3 = st.columns(3)
    c1.metric("Plausible but wrong code", ui.percent(plausible, n_users),
              help=f"Share of the {n_users:,} AI users who answered the AI mistakes question and cite it.")
    c2.metric("Run the output locally before using it", ui.percent(g.share_of(checks_table, "Run it locally"), n_checks),
              help=f"Share of the {n_checks:,} AI users who answered the checks question and tick \"Run it locally\".")
    c3.metric("Use the answer as-is", ui.percent(g.share_of(checks_table, "Use as-is"), n_checks),
              help=f"Share of the {n_checks:,} AI users who answered the checks question and tick \"Use as-is\".")

    ui.population_caption("AI users who answered the checks question", 2026, n_checks,
                          note="several answers: the two shares above are of this population")

    if not mistakes_table.empty:
        top = mistakes_table.iloc[0]["option"]
        figure_title = ("Plausible but wrong code is the AI mistake that costs the most time" if holds
                        else "AI mistakes that cost the most time, most cited first, in this selection")
        ui.share_bars(mistakes_table["option"].tolist(), mistakes_table["share"].tolist(), figure_title,
                      highlight=[top], ns=[n_users] * len(mistakes_table))
    ui.population_caption("AI users who answered the AI mistakes question", 2026, n_users,
                          note="several answers: the shares add up to more than 100%")

    # The sponsor is French: the same findings for France, as on the main dashboard, only when they rest on
    # enough respondents. The other filters of the page are kept.
    if countries == common.ALL_COUNTRIES:
        france = g.filter_selection(respondents, "France", org_sizes, experience, policies)
        france_mistakes, n_france = g.mistakes(france)
        france_checks, n_france_checks = g.checks(france)
        if n_france >= common.MIN_RESPONDENTS:
            st.info(
                f"**And in France?** Among the {n_france:,} AI users in work living in France{filters_text} who "
                f"answered the AI mistakes question, "
                f"{ui.percent(g.share_of(france_mistakes, g.PLAUSIBLE_WRONG), n_france)} name plausible but wrong "
                f"code. Among the {n_france_checks:,} who answered the checks question, "
                f"{ui.percent(g.share_of(france_checks, 'Use as-is'), n_france_checks)} use the answer as-is.")
