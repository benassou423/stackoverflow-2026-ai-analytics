# Trust page: who answered which question, the trust ladder, indicators by group, and the optional 2025 comparison.
# Rule of the project: this file only draws; every share is computed in logic/trust.py.
import streamlit as st

import ui
from logic import common, trust

# Title of the default view (no filter touched): the finding of the axis.
CLAIM = ("Trust in AI output stops where it can be verified: most respondents trust it at most for work "
         "they can easily check, very few for important decisions")

# What each indicator counts as true, shown as the help text of the choice.
INDICATOR_HELP = {
    "Trusts AI output for many tasks": "The two top rungs of the trust ladder: \"I trust it for many tasks, but not "
                                       "important work decisions\" and \"I trust it for many tasks, including important work decisions\".",
    "Favourable attitude towards AI tools": "\"Very favorable\" or \"Somewhat favorable\" (AISentiment).",
    "Handles complex tasks well or good": "\"Very well\" or \"Good, but not great\" at handling complex tasks (AIComplex).",
}
# The question each indicator comes from, for the caption of its figure.
INDICATOR_QUESTION = {
    "Trusts AI output for many tasks": "the trust question",
    "Favourable attitude towards AI tools": "the attitude question",
    "Handles complex tasks well or good": "the complex-tasks question",
}

# The 2026 respondents in work; the filters below narrow this table.
respondents = ui.get_respondents(2026)

# ---------------------------------------------------------------- filters (sidebar)
# 'version' counts the resets: it is part of each widget key, so 'Reset filters' creates new widgets back at their default.
countries, version = ui.shared_filters()
with st.sidebar:
    # Own filters of the axis. An empty choice means no filter (everybody).
    frequency = st.multiselect(
        "How often a coding assistant is used", options=trust.FREQUENCY_CHOICES, default=[],
        key=f"frequency_{version}", placeholder="Empty selection = all",
        help="How often the respondent uses AI coding assistants or coding agents at work (AIFreq_1). Choosing "
             "a frequency keeps only the respondents who use a coding assistant and answered this question.")
    experience = st.multiselect(
        "Years of professional experience", options=common.EXPERIENCE_BANDS, default=[],
        key=f"experience_{version}", placeholder="Empty selection = all levels",
        help="Years of work experience (WorkExp), in four bands: " + " · ".join(common.EXPERIENCE_BANDS)
             + ". Respondents who did not give it are in no band.")
    org_sizes = st.multiselect(
        "Organisation size", options=list(common.ORG_SIZE_GROUPS), default=[], key=f"org_sizes_{version}",
        placeholder="Empty selection = all sizes",
        help="Number of employees of the organisation, in four groups: " + " · ".join(common.ORG_SIZE_GROUPS)
             + ". Freelancers count in Fewer than 20. Respondents who answered \"I don’t know\" are in no group.")
    # Reset button: it increases 'version', which makes all the widgets above start again.
    ui.reset_button()

    # Short text for the reader: what the axis is about and who was asked.
    st.subheader("About this axis")
    st.write("How far do respondents trust what AI tools produce? The trust, attitude and complex-tasks "
             "questions were asked only to respondents who use an AI tool; the question on avoiding AI was "
             "also asked to those who do not.")
    st.caption("Source: Stack Overflow Developer Survey 2026 (2025 for the comparison). The respondents are "
               "volunteers who answered an online survey: the shares describe them, not everyone who works "
               "in software.")

# One selection for the whole page: Countries (the only filter shared by every page) plus the own filters
# of this axis (experience, organisation size), then the frequency filter.
selection = trust.filter_by_frequency(common.filter_respondents(respondents, countries, org_sizes, experience), frequency)
# summary = the shares of the ladder; n_trust = respondents who answered the trust question.
summary = trust.ladder_summary(selection)
n_trust = summary["n"]
# True when no filter is touched: only then the fixed CLAIM can be the title.
is_default = countries == common.ALL_COUNTRIES and not frequency and not experience and not org_sizes

# ---------------------------------------------------------------- header
# The title only claims what the current selection supports.
# Three cases: under 100 respondents no claim; default view the fixed claim;
# otherwise the claim is rewritten with this selection's figures only if claim_holds, else a neutral title.
if n_trust < common.MIN_RESPONDENTS:
    title = "Trust in AI output: too few respondents in this selection"
elif is_default:
    title = CLAIM
elif trust.claim_holds(summary):
    title = (f"In this selection, {ui.percent(summary['share_verify_or_less'], n_trust, 0)} of respondents trust AI "
             f"output at most for work they can easily verify; only {ui.percent(summary['share_top'], n_trust, 0)} "
             "trust it for important work decisions")
else:
    title = "Trust in AI output: the trust ladder in this selection"
st.title(title)

# Build the text of the captions from the active filters: the population must always be written.
scope = []
if frequency:
    scope.append("use a coding assistant " + " or ".join(f.lower() for f in frequency))
if experience:
    scope.append("experience " + ", ".join(e.lower() for e in experience))
if org_sizes:
    scope.append("organisation size " + ", ".join(org_sizes))
living = f" living in {countries}" if countries != common.ALL_COUNTRIES else ""
filters_text = " (" + "; ".join(scope) + ")" if scope else ""
# The trust, attitude and complex-tasks questions were asked only to AI users, hence 'who use an AI tool'.
who = "Respondents in work" + living + " who use an AI tool" + filters_text
# AIAvoid was also asked to non-users, so its population does not say 'who use an AI tool'.
who_avoid = "Respondents in work" + living + filters_text      # asked to users and non-users of AI tools
# AIFreq_1 was asked only to coding assistant users: by frequency, the population is narrower than `who`.
who_frequency = "Respondents in work" + living + " who use a coding assistant and answered the frequency question" + filters_text
# Caption under the title: who, year, n = respondents who answered the trust question.
ui.population_caption(f"{who}, who answered the trust question", 2026, n_trust,
                      note="source: Stack Overflow Developer Survey 2026")

# The tabs are created here (this is their order on screen) but filled below in another order.
finding, explore, compare, data_tab = st.tabs(["The finding", "Explore", "Compare with 2025", "Data"])

# The tabs are filled in this order because the finding tab can end the run (see ui.require_minimum):
# the others must already be drawn.
# st.stop() inside require_minimum ends the script: a tab filled after it would stay empty.
# ---------------------------------------------------------------- tab 2: explore
with explore:
    st.subheader("One indicator, by group")
    c1, c2 = st.columns(2)
    # The keys contain 'version', so a reset puts the choices back on the first option.
    indicator = c1.selectbox("Indicator", list(trust.INDICATORS), index=0, key=f"indicator_{version}",
                             help="\n\n".join(f"{name}: {text}" for name, text in INDICATOR_HELP.items()))
    dimension = c2.selectbox("By", list(trust.DIMENSIONS), index=0, key=f"dimension_{version}",
                             help="Frequency of use exists only for respondents who use a coding assistant. "
                                  "A respondent with no answer on the dimension is in no group.")
    # groups: one row per group with n, share and 'enough' (at least 100); n_groups = respondents counted in a group.
    groups, n_groups = trust.indicator_by_group(selection, indicator, trust.DIMENSIONS[dimension])
    # A group under 100 respondents is not drawn, but it is named in the caption with its n.
    drawn = groups[groups["enough"]]
    left_out = groups[~groups["enough"]]
    if drawn.empty:
        st.info(f"No group has at least {common.MIN_RESPONDENTS} respondents who answered the question: "
                "nothing is drawn. Widen the filters or reset them.")
    else:
        ui.share_bars(drawn["group"].tolist(), drawn["share"].tolist(), f"{indicator}, by {dimension.lower()}",
                      ns=drawn["respondents"].tolist())
    # Caption note: what the indicator counts as true, then the groups left out.
    note = INDICATOR_HELP[indicator]
    if len(left_out):
        note += (f" · left out, fewer than {common.MIN_RESPONDENTS} respondents: "
                 + ", ".join(f"{g} (n = {n:,})" for g, n in zip(left_out["group"], left_out["respondents"])))
    # By frequency the population is narrower (coding assistant users only), so the caption must say it.
    who_groups = who_frequency if trust.DIMENSIONS[dimension] == "AIFreq_1" else who
    ui.population_caption(f"{who_groups}, who answered {INDICATOR_QUESTION[indicator]} and belong to a group of "
                          f"\"{dimension.lower()}\"", 2026, n_groups, note=note)

    st.subheader("Reasons to avoid AI at work")
    # AIAvoid uses the same selection but the wider population (users and non-users).
    reasons, n_avoid = trust.avoid_reasons(selection)
    # Same rule as everywhere: no bars under 100 respondents.
    if n_avoid < common.MIN_RESPONDENTS:
        st.info(f"Only {n_avoid:,} respondents answered the question on avoiding AI with these filters: "
                "nothing is drawn.")
    else:
        ui.share_bars(reasons["answer"].tolist(), reasons["share"].tolist(),
                      "Reasons to avoid AI at work",
                      ns=[n_avoid] * len(reasons))
    ui.population_caption(who_avoid + " who answered the question on avoiding AI", 2026, n_avoid,
                          note="one answer each, \"I do not avoid using AI\" included; this question was also asked "
                               "to respondents who do not use AI tools")

# ---------------------------------------------------------------- tab 3: compare with 2025
# Stays None unless the toggle is on AND no frequency is chosen (the 2025 file has no frequency question);
# the Data tab reads it.
comparison = None
with compare:
    # Off by default because reading the 2025 file (141 MB) is slow.
    compare_on = st.toggle("Compare with the 2025 survey", value=False, key=f"compare_{version}",
                           help="Off by default: the 2025 file (141 MB) is only read when you ask. The same "
                                "filters are applied to both years, among respondents who use an AI tool.")
    # Fixed note: AITrust (2026) and AIAcc (2025) are different questions with different answers, so trust is never compared.
    st.info("**Trust itself is not compared.** The 2026 question (AITrust) asks in which situations the output "
            "is trusted, in five steps from \"I do not trust it for most work tasks\" to \"including important "
            "work decisions\". The 2025 question (AIAcc) asked how much the accuracy of AI tools is trusted, on "
            "five levels of its own. Different questions with different answers have no honest mapping: the "
            "two ladders cannot be put side by side (docs/HARMONISATION.md).")
    # Three cases: toggle off; frequency filter on (2025 has no frequency, nothing drawn); otherwise draw the comparison.
    if not compare_on:
        st.caption("Turn it on to compare the attitude towards AI tools and the handling of complex tasks in 2025 "
                   "and 2026.")
    elif frequency:
        st.info("The 2025 survey has no frequency of use of a coding assistant, so the comparison cannot apply "
                "this filter: nothing is drawn. Clear the frequency filter to compare the two years.")
    else:
        # Same country, size and experience filters on 2025 as on 2026.
        selection_2025 = common.filter_respondents(ui.get_respondents(2025), countries, org_sizes, experience)
        # indicators: favourable and complex-tasks shares for both years (AI users in both years);
        # levels: the six attitude levels for both years.
        indicators = trust.compare_indicators(selection, selection_2025)
        levels, n_2026, n_2025 = trust.compare_attitude(selection, selection_2025)
        comparison = (indicators, levels, n_2026, n_2025)
        # One metric per indicator; delta_color 'off' because a rise is not good or bad here.
        # The change is a gap between two groups of respondents, not a trend.
        for column, row in zip(st.columns(len(indicators)), indicators.itertuples()):
            column.metric(row.indicator, ui.percent(row.share_2026, row.n_2026), delta=ui.points_vs_2025(row.change),
                          delta_color="off", help=row.limit)
            column.caption(f"2025: {ui.percent(row.share_2025, row.n_2025)} (n = {row.n_2025:,}) · "
                           f"2026: {ui.percent(row.share_2026, row.n_2026)} (n = {row.n_2026:,})")
        # The caption shows the smallest n of the four figures; each metric and caption above shows its own.
        ui.population_caption(f"{who}, who answered each question", "2025 and 2026",
                              min(indicators["n_2026"].min(), indicators["n_2025"].min()),
                              note="same population in both years: respondents who use an AI tool; n shown is the "
                                   "smallest of the two years and two questions, each figure shows its own")
        # The six levels need at least 100 respondents in each year.
        if min(n_2026, n_2025) < common.MIN_RESPONDENTS:
            st.warning(f"Too few respondents answered the attitude question in one of the years "
                       f"(2026: {n_2026:,}, 2025: {n_2025:,}): the six levels are not drawn.")
        else:
            # Favourable shares of each year, used in the chart titles.
            favourable_row = indicators.set_index("indicator").loc["Favourable attitude towards AI tools"]
            favourable = favourable_row["share_2026"], favourable_row["share_2025"]
            # One chart per year, side by side. The levels are shown but never subtracted:
            # 2025 'Favorable' is a stronger word than 2026 'Somewhat favorable'.
            for column, year, n, share in zip(st.columns(2), (2026, 2025), (n_2026, n_2025), favourable):
                with column:
                    ui.share_bars(levels["level"].tolist(), levels[f"share_{year}"].tolist(),
                                  f"{year}: {ui.percent(share, n, 0)} favourable",
                                  highlight=trust.INDICATORS["Favourable attitude towards AI tools"][1], ns=[n] * len(levels))
                    ui.population_caption(who + ", who answered the attitude question", year, n)
        # The limit of each indicator, written by dashboard.compare_years.
        for row in indicators.itertuples():
            st.caption(f"**{row.indicator}.** {row.limit}")
        # Fixed note on the renamed 2025 labels and on why the levels are not compared one by one.
        st.caption("In 2025, \"Favorable\" is renamed \"Somewhat favorable\", \"Indifferent\" \"Neutral\" and "
                   "\"Unsure\" \"Not sure\" (docs/HARMONISATION.md): the 2025 word \"Favorable\" is a stronger "
                   "statement than the 2026 \"Somewhat favorable\", so the six levels are shown for each year but not "
                   "compared one by one; the comparison is the grouped favourable share above. The wording of the questions and the "
                   "volunteers who answer change from one year to the next: a difference is a difference "
                   "between two groups of respondents, not proof of a change among everyone who works in software.")

# ---------------------------------------------------------------- tab 4: data
with data_tab:
    # A share under the minimum is blanked here as in the figures: on fewer than 100 respondents a share is
    # known to about +/-10 points or worse, too wide to read. The counts stay, so the reader sees why.
    # The ladder table is computed here, and reused by the finding tab (script order).
    ladder, _ = trust.trust_ladder(selection)
    st.subheader("Trust ladder")
    st.dataframe(ladder[["answer", "respondents", "share"]].assign(
        share=ladder["share"] if n_trust >= common.MIN_RESPONDENTS else float("nan")),
                 hide_index=True,
                 column_config={"answer": "Answer (AITrust)", "respondents": "Respondents",
                                "share": st.column_config.NumberColumn("Share", format="percent")})
    ui.population_caption(f"{who}, who answered the trust question", 2026, n_trust,
                          note="the share of each answer is among these respondents, \"Not sure\" included")

    st.subheader(f"{indicator}, by {dimension.lower()}")
    # Groups not drawn in the figure are listed here: where(enough) blanks their share, the counts stay.
    st.dataframe(groups.assign(share=groups["share"].where(groups["enough"])), hide_index=True,
                 column_config={"group": "Group", "respondents": "Respondents who answered",
                                "share": st.column_config.NumberColumn("Share", format="percent"),
                                "enough": f"At least {common.MIN_RESPONDENTS} respondents"})
    ui.population_caption(f"{who_groups}, who answered {INDICATOR_QUESTION[indicator]} and belong to a group",
                          2026, n_groups, note="a group under the minimum is listed here and not drawn")

    st.subheader("Reasons to avoid AI at work")
    # Reasons table, same blanking rule under 100 respondents.
    st.dataframe(reasons.assign(
        share=reasons["share"] if n_avoid >= common.MIN_RESPONDENTS else float("nan")), hide_index=True,
                 column_config={"answer": "Answer (AIAvoid)", "respondents": "Respondents",
                                "share": st.column_config.NumberColumn("Share", format="percent")})
    ui.population_caption(who_avoid + " who answered the question on avoiding AI", 2026, n_avoid)

    st.subheader("Comparison with 2025")
    # The comparison tables exist only if the toggle was on in the other tab.
    if comparison is None:
        st.caption("Turn on the comparison in the tab \"Compare with 2025\" to see its tables here. It is not "
                   "available when a frequency of use is chosen.")
    else:
        indicators, levels, n_2026, n_2025 = comparison
        # The long 'limit' text is already shown as captions; shares are blanked where that year has under 100 respondents.
        st.dataframe(indicators.drop(columns=["limit"]).assign(
            share_2026=indicators["share_2026"].where(indicators["enough_2026"]),
            share_2025=indicators["share_2025"].where(indicators["enough_2025"])), hide_index=True)
        ui.population_caption(who + ", who answered each question", "2025 and 2026",
                              min(indicators["n_2026"].min(), indicators["n_2025"].min()),
                              note="n of each year in the columns n_2026 and n_2025")
        st.dataframe(levels.assign(
            share_2026=levels["share_2026"] if n_2026 >= common.MIN_RESPONDENTS else float("nan"),
            share_2025=levels["share_2025"] if n_2025 >= common.MIN_RESPONDENTS else float("nan")), hide_index=True)
        ui.population_caption(who + ", who answered the attitude question", "2025 and 2026",
                              min(n_2026, n_2025), note=f"n = {n_2026:,} in 2026 and {n_2025:,} in 2025")

# ---------------------------------------------------------------- tab 1: the finding
with finding:
    # First line of this tab: under 100 respondents the page stops here, after the other tabs are drawn.
    ui.require_minimum(n_trust, "the trust question")

    # Three headline numbers, all among respondents who answered the trust question.
    c1, c2, c3 = st.columns(3)
    c1.metric("Answered the trust question", f"{n_trust:,}",
              help="Respondents in work who use an AI tool and answered the trust question, after the filters.")
    c2.metric("Trust it at most for easy-to-verify work", ui.percent(summary["share_verify_or_less"], n_trust),
              help="Share of the first three rungs of the ladder: \"I do not trust it for most work tasks\", "
                   "\"low-risk work tasks only\" and \"when I can easily verify the output\".")
    c3.metric("Trust it for many tasks", ui.percent(summary["share_many_tasks"], n_trust),
              help="Share of the two top rungs: \"many tasks, but not important work decisions\" and "
                   "\"many tasks, including important work decisions\".")
    ui.population_caption(f"{who}, who answered the trust question", 2026, n_trust,
                          note="the two shares are among these respondents, \"Not sure\" included in the denominator")

    # Figure title: states the claim only if claim_holds, otherwise a neutral title.
    figure_title = (f"{ui.percent(summary['share_verify_or_less'], n_trust, 0)} trust AI output at most for easy-to-verify "
                    f"work,\n{ui.percent(summary['share_top'], n_trust, 0)} for important work decisions"
                    if trust.claim_holds(summary) else "How far respondents trust AI output")
    # 'ladder' comes from the Data tab block above. The top rung is in the accent colour; ns gives n for each bar.
    ui.share_bars(ladder["label"].tolist(), ladder["share"].tolist(), figure_title,
                  highlight=[trust.SHORT_LABEL[trust.TOP_RUNG]], ns=[n_trust] * len(ladder))
    ui.population_caption(f"{who}, who answered the trust question", 2026, n_trust,
                          note="the ladder goes from no trust (top) to the most trust; \"Not sure\" is apart")

    # 'And in France?' box: only when all countries are selected, same other filters, no figure under 100.
    if countries == common.ALL_COUNTRIES:
        france = trust.ladder_summary(trust.filter_by_frequency(
            common.filter_respondents(respondents, "France", org_sizes, experience), frequency))
        if france["n"] >= common.MIN_RESPONDENTS:
            st.info(f"**And in France?** Among the {france['n']:,} respondents in work living in France{filters_text} "
                    f"who use an AI tool and answered the trust question, {ui.percent(france['share_verify_or_less'], france['n'])} "
                    f"trust AI output at most for work they can easily verify and "
                    f"{ui.percent(france['share_top'], france['n'])} for important work decisions. "
                    "This sample supports the ladder as a whole, but too few respondents for most groups.")
        else:
            st.info(f"Only {france['n']:,} respondents living in France answered the trust question with these "
                    "filters: no figure is given for France.")
