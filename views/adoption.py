import streamlit as st

import ui
from logic import adoption, common, harmonise

CLAIM = ("Coding assistants and general-purpose chat tools are mainstream among respondents; AI agents and "
         "internal company tools are still used by a minority")

# What each kind of tool is, shown as the help text of the choice.
KIND_HELP = {
    adoption.KINDS[0]: "AI coding assistants or coding agents.",
    adoption.KINDS[1]: "General-purpose AI chat tools.",
    adoption.KINDS[2]: "AI agents or automated workflows.",
    adoption.KINDS[3]: "Internal AI tools built by the respondent's company.",
}

respondents = ui.get_respondents(2026)

# ---------------------------------------------------------------- filters (sidebar)
countries, version = ui.shared_filters()
with st.sidebar:
    kind = st.selectbox(
        "Kind of AI tool", options=adoption.KINDS, index=0, key=f"kind_{version}",
        help="The kind of tool the Explore tab looks at and the figure highlights. The four kinds are the answers of "
             "the AI tools question (AISelect), and a respondent can use several: " + " · ".join(adoption.KINDS) + ".")
    roles = st.multiselect(
        "Role", options=adoption.role_options(respondents), default=[], key=f"roles_{version}",
        placeholder="Empty selection = all roles",
        help=f"The role of the respondent (Role). Only the roles with at least {common.MIN_RESPONDENTS} respondents "
             "who answered the AI tools question are offered. The 2025 survey has no role: the comparison "
             "with 2025 cannot apply this filter.")
    experience = st.multiselect(
        "Years of professional experience", options=common.EXPERIENCE_BANDS, default=[],
        key=f"experience_{version}", placeholder="Empty selection = all levels",
        help="Years of work experience (WorkExp), in four bands: " + " · ".join(common.EXPERIENCE_BANDS)
             + ". Respondents who did not give it are in no band.")
    ui.reset_button()

    st.subheader("About this axis")
    st.write("Who already uses AI tools at work, which kind, and how often? The AI tools question was shown to "
             "every respondent who reached it, users and non-users; how often each kind is used was asked only "
             "to those who use that kind.")
    st.caption("Source: Stack Overflow Developer Survey 2026 (2025 for the comparison). The respondents are "
               "volunteers who answered an online survey: the shares describe them, not everyone who works "
               "in software.")

selection = common.filter_respondents(respondents, countries, experience=experience, roles=roles)
figures = adoption.summary(selection)
n_ai = figures["n"]
is_default = countries == common.ALL_COUNTRIES and not roles and not experience

# ---------------------------------------------------------------- header
# The title only claims what the current selection supports.
shares = figures["share_of"]
if n_ai < common.MIN_RESPONDENTS:
    title = "AI tools at work: too few respondents in this selection"
elif is_default:
    title = CLAIM
elif adoption.claim_holds(figures):
    title = (f"In this selection, {ui.percent(shares[adoption.KINDS[0]], n_ai, 0)} of respondents use a coding "
             f"assistant and {ui.percent(shares[adoption.KINDS[1]], n_ai, 0)} a general-purpose chat tool, "
             f"against {ui.percent(shares[adoption.KINDS[2]], n_ai, 0)} for AI agents and "
             f"{ui.percent(shares[adoption.KINDS[3]], n_ai, 0)} for internal company tools")
else:
    title = "AI tools at work: the kinds of tools respondents use in this selection"
st.title(title)

scope = []
if roles:
    scope.append("role " + (", ".join(roles) if len(roles) <= 3 else f"{len(roles)} roles"))
if experience:
    scope.append("experience " + ", ".join(e.lower() for e in experience))
living = f" living in {countries}" if countries != common.ALL_COUNTRIES else ""
filters_text = " (" + "; ".join(scope) + ")" if scope else ""
who = "Respondents in work" + living + filters_text
who_ai = who + ", who answered the AI tools question"
ui.population_caption(who_ai, 2026, n_ai, note="source: Stack Overflow Developer Survey 2026")

finding, explore, compare, data_tab = st.tabs(["The finding", "Explore", "Compare with 2025", "Data"])

# The tabs are filled in this order because the finding tab can end the run (see ui.require_minimum):
# the others must already be drawn.
# ---------------------------------------------------------------- tab 2: explore
with explore:
    st.subheader("Who uses this kind of tool")
    dimension = st.selectbox("By", list(adoption.DIMENSIONS), index=1, key=f"dimension_{version}",
                             help="The groups the share is given for. A respondent with no answer on the dimension "
                                  "is in no group; \"Prefer not to say\" is not an age group.")
    groups, n_groups = adoption.adoption_by_group(selection, kind, adoption.DIMENSIONS[dimension])
    gave = f"gave their {dimension.lower()}" if dimension != "Age" else "gave an age (\"Prefer not to say\" is not counted)"
    drawn = groups[groups["drawn"]]
    too_few = groups[~groups["enough"]]
    no_room = groups[groups["enough"] & ~groups["drawn"]]
    if drawn.empty:
        st.info(f"No group has at least {common.MIN_RESPONDENTS} respondents who answered the question: "
                "nothing is drawn. Widen the filters or reset them.")
    else:
        ui.share_bars(drawn["group"].tolist(), drawn["share"].tolist(),
                      f"Use of \"{kind}\",\nby {dimension.lower()}", ns=drawn["respondents"].tolist())
    note = f"share using \"{kind}\" in each group"
    if len(too_few):
        if len(too_few) <= 5:
            note += (f" · left out, fewer than {common.MIN_RESPONDENTS} respondents: "
                     + ", ".join(f"{g} (n = {n:,})" for g, n in zip(too_few["group"], too_few["respondents"])))
        else:
            note += (f" · {len(too_few)} groups left out, fewer than {common.MIN_RESPONDENTS} respondents each: "
                     "their n is in the Data tab")
    if len(no_room):
        note += (f" · {len(no_room)} more {dimension.lower()} groups with enough respondents are not drawn, "
                 "to keep the figure readable: they are in the Data tab")
    ui.population_caption(f"{who_ai} and {gave}", 2026, n_groups, note=note)

    st.subheader("How often it is used")
    who_kind = who + f", who use \"{kind}\""
    frequency, n_frequency = adoption.frequency_of_kind(selection, kind)
    if n_frequency < common.MIN_RESPONDENTS:
        st.info(f"Only {n_frequency:,} respondents answered how often they use this kind of tool with these "
                "filters: nothing is drawn.")
    else:
        ui.share_bars(frequency["answer"].tolist(), frequency["share"].tolist(),
                      f"How often \"{kind}\" is used", ns=[n_frequency] * len(frequency))
    ui.population_caption(who_kind + " and answered how often", 2026, n_frequency,
                          note="this question was asked only to the respondents who use the kind of tool")

    st.subheader("How much of the workday, for daily users")
    workday, n_workday = adoption.workday_of_daily_users(selection, kind)
    if n_workday < common.MIN_RESPONDENTS:
        st.info(f"Only {n_workday:,} respondents who use this kind of tool daily answered how much of their workday "
                "they use AI tools with these filters: nothing is drawn.")
    else:
        ui.share_bars(workday["answer"].tolist(), workday["share"].tolist(),
                      f"Time with AI tools, among daily users of\n\"{kind}\"", ns=[n_workday] * len(workday))
    ui.population_caption(who_kind + " every day and answered how much of the workday", 2026, n_workday,
                          note="the workday question was asked to everyone who uses any kind of tool daily and covers "
                               "all the kinds, not only this one")

# ---------------------------------------------------------------- tab 3: compare with 2025
comparisons = []
with compare:
    compare_on = st.toggle("Compare with the 2025 survey", value=False, key=f"compare_{version}",
                           help="Off by default: the 2025 file (141 MB) is only read when you ask. The same "
                                "filters are applied to both years.")
    st.info("**One indicator can be compared: using at least one AI tool.** The 2026 survey asks which kinds of "
            "tools are used and how often each, the 2025 survey one global question, so the kinds and the "
            "frequencies cannot be compared .")
    if not compare_on:
        st.caption("Turn it on to see the share using at least one AI tool in 2025 and 2026, by years of "
                   "experience and by organisation size.")
    elif roles:
        st.info("The 2025 survey has no role, so the comparison cannot apply the role filter: nothing is drawn. "
                "Clear the role filter to compare the two years.")
    else:
        selection_2025 = common.filter_respondents(ui.get_respondents(2025), countries, experience=experience)
        for dimension_name, column in adoption.COMPARE_DIMENSIONS.items():
            table, n_2026, n_2025 = adoption.compare_uses_ai(selection, selection_2025, column)
            comparisons.append((dimension_name, table, n_2026, n_2025))
            st.subheader(f"By {dimension_name.lower()}")
            for panel, year, n in zip(st.columns(2), (2026, 2025), (n_2026, n_2025)):
                with panel:
                    ui.share_bars(table["group"].tolist(), table[f"share_{year}"].tolist(),
                                  f"{year}: use at least one AI tool,\nby {dimension_name.lower()}",
                                  ns=table[f"respondents_{year}"].tolist())
                    ui.population_caption(f"{who}, who answered the AI tools question and gave their "
                                          f"{dimension_name.lower()}", year, n,
                                          note="a group under the minimum is hatched")
            changes = [f"{g}: {ui.points_vs_2025(c)}" for g, c in zip(table["group"], table["change"])
                       if ui.points_vs_2025(c)]
            st.caption("**Change since 2025** · " + ("; ".join(changes) if changes else
                       "none shown: no group has enough respondents in both years") +
                       " · the groups with a change have at least 100 respondents in both years")
        st.caption("**Limit.** " + harmonise.COMPARISONS.set_index("Indicator").loc["Uses at least one AI tool", "Limit"]
                   + " The respondents are volunteers who answered an online survey, and the volunteers differ "
                   "from one year to the next: a difference is a difference between two groups of respondents, "
                   "not proof of a change among everyone who works in software.")

# ---------------------------------------------------------------- tab 4: data
with data_tab:
    # A share under the minimum is blanked here as in the figures; the counts stay.
    kinds_table, _ = adoption.kind_shares(selection)
    st.subheader("Share using each kind of tool")
    st.dataframe(kinds_table.assign(share=kinds_table["share"] if n_ai >= common.MIN_RESPONDENTS else float("nan")),
                 hide_index=True,
                 column_config={"kind": "Kind of AI tool (AISelect)", "respondents": "Respondents who use it",
                                "share": st.column_config.NumberColumn("Share", format="percent")})
    several = (f"two or more kinds: {ui.percent(figures['share_several'], n_ai)}" if n_ai >= common.MIN_RESPONDENTS
               else f"the share using two or more kinds is not shown: fewer than {common.MIN_RESPONDENTS} respondents")
    ui.population_caption(who_ai, 2026, n_ai,
                          note=f"a respondent can use several kinds, so the shares add up to more than 100% · {several}")

    st.subheader(f"Use of \"{kind}\", by {dimension.lower()}")
    st.dataframe(groups.assign(share=groups["share"].where(groups["enough"])).drop(columns=["drawn"]), hide_index=True,
                 column_config={"group": "Group", "respondents": "Respondents who answered",
                                "share": st.column_config.NumberColumn("Share", format="percent"),
                                "enough": f"At least {common.MIN_RESPONDENTS} respondents"})
    ui.population_caption(f"{who_ai} and {gave}", 2026, n_groups,
                          note="every group is listed here, the ones under the minimum without a share")

    st.subheader(f"How often \"{kind}\" is used")
    st.dataframe(frequency.assign(share=frequency["share"] if n_frequency >= common.MIN_RESPONDENTS else float("nan")),
                 hide_index=True,
                 column_config={"answer": "Frequency (AIFreq)", "respondents": "Respondents",
                                "share": st.column_config.NumberColumn("Share", format="percent")})
    ui.population_caption(who_kind + " and answered how often", 2026, n_frequency)

    st.subheader(f"Workday of the daily users of \"{kind}\"")
    st.dataframe(workday.assign(share=workday["share"] if n_workday >= common.MIN_RESPONDENTS else float("nan")),
                 hide_index=True,
                 column_config={"answer": "Share of the workday (AIDaily)", "respondents": "Respondents",
                                "share": st.column_config.NumberColumn("Share", format="percent")})
    ui.population_caption(who_kind + " every day and answered how much of the workday", 2026, n_workday)

    st.subheader("Comparison with 2025")
    if not comparisons:
        st.caption("Turn on the comparison in the tab \"Compare with 2025\" to see its tables here. It is not "
                   "available when a role is chosen.")
    for dimension_name, table, n_2026, n_2025 in comparisons:
        st.write(f"Use at least one AI tool, by {dimension_name.lower()}")
        st.dataframe(table.assign(share_2026=table["share_2026"].where(table["enough_2026"]),
                                  share_2025=table["share_2025"].where(table["enough_2025"])), hide_index=True,
                     column_config={"group": "Group", "respondents_2026": "Respondents 2026",
                                    "share_2026": st.column_config.NumberColumn("Share 2026", format="percent"),
                                    "enough_2026": "2026: at least 100", "respondents_2025": "Respondents 2025",
                                    "share_2025": st.column_config.NumberColumn("Share 2025", format="percent"),
                                    "enough_2025": "2025: at least 100",
                                    "change": st.column_config.NumberColumn("Change", format="percent")})
        for year, n in ((2026, n_2026), (2025, n_2025)):
            ui.population_caption(f"{who}, who answered the AI tools question and gave their {dimension_name.lower()}",
                                  year, n, note="a share under the minimum is blank")

# ---------------------------------------------------------------- tab 1: the finding
with finding:
    ui.require_minimum(n_ai, "the AI tools question")

    c1, c2, c3 = st.columns(3)
    c1.metric("Use two or more kinds of tool", ui.percent(figures["share_several"], n_ai),
              help="Share of the respondents who answered the AI tools question and ticked at least two of the four "
                   "kinds of tools. Non-users are in the denominator.")
    c2.metric("Use a general-purpose chat tool", ui.percent(shares[adoption.KINDS[1]], n_ai),
              help="Share who ticked \"General-purpose AI chat tools\", among the respondents who answered the AI "
                   "tools question.")
    c3.metric("Use AI agents or workflows", ui.percent(shares[adoption.KINDS[2]], n_ai),
              help="Share who ticked \"AI agents or automated workflows\", among the respondents who answered the "
                   "AI tools question.")
    ui.population_caption(who_ai, 2026, n_ai,
                          note="the three shares are among these respondents, non-users included")

    kinds_table, _ = adoption.kind_shares(selection)
    figure_title = ("Coding assistants and chat tools are mainstream,\nagents and internal tools are a minority"
                    if adoption.claim_holds(figures) else "Share of respondents using each kind of AI tool")
    ui.share_bars(kinds_table["kind"].tolist(), kinds_table["share"].tolist(), figure_title,
                  highlight=[kind], ns=[n_ai] * len(kinds_table))
    ui.population_caption(who_ai, 2026, n_ai,
                          note="a respondent can use several kinds, so the bars add up to more than 100%; the kind "
                               "chosen in the sidebar is in the accent colour")

    if countries == common.ALL_COUNTRIES:
        france = adoption.summary(common.filter_respondents(respondents, "France", experience=experience, roles=roles))
        if france["n"] >= common.MIN_RESPONDENTS:
            fr = france["share_of"]
            st.info(f"**And in France?** Among the {france['n']:,} respondents in work living in France{filters_text} "
                    f"who answered the AI tools question, {ui.percent(fr[adoption.KINDS[1]], france['n'])} use a "
                    f"general-purpose chat tool, {ui.percent(fr[adoption.KINDS[2]], france['n'])} AI agents or "
                    f"automated workflows and {ui.percent(fr[adoption.KINDS[3]], france['n'])} internal company tools; "
                    f"{ui.percent(france['share_several'], france['n'])} use two or more kinds of tool.")
        else:
            st.info(f"Only {france['n']:,} respondents living in France answered the AI tools question with these "
                    "filters: no figure is given for France.")
