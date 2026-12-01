import math

import matplotlib.pyplot as plt
import streamlit as st
from matplotlib.patches import Patch

import ui
from logic import common, usecases

CLAIM = ("AI is used first to write, debug and test code; communication and production operations are where "
         "respondents rule it out")


KEY_PAIR = (("current", ui.GREY), ("no_plan", ui.ACCENT))       # the key figure: use against refusal
OUTLOOK_PAIR = (("more", ui.ACCENT), ("less", ui.GREY))          # the outlook: expect more against expect less


def task_bars(shown, title, pair=KEY_PAIR):
    """Two bars per task, drawn in the style of ui.share_bars. pair gives the two columns of the task matrix
    (keys of usecases.MATRIX) and their colours, top bar first: by default the key figure, the share who
    currently use AI for the task (grey) next to the share who do not plan to (accent colour). A task with
    fewer than MIN_RESPONDENTS respondents is hatched and says so."""
    fig, ax = plt.subplots(figsize=(9, 0.42 * len(shown) + 1.3), layout="constrained", dpi=150)
    for i, row in enumerate(shown.itertuples()):
        if not row.enough or math.isnan(getattr(row, pair[0][0])):
            ax.barh(i, 1, color="none", edgecolor=ui.LIGHT, hatch="///")
            ax.text(0.5, i, f"too few respondents (n = {row.respondents:,})", ha="center", va="center",
                    fontsize=9, color="grey")
            continue
        for offset, (key, colour) in zip((-0.2, 0.2), pair):
            share = getattr(row, key)
            ax.barh(i + offset, share, height=0.38, color=colour)
            ax.text(share + 0.01, i + offset, f"{share:.0%}", va="center", fontsize=9)
    ax.set_yticks(range(len(shown)), shown["label"].tolist())
    ax.set_ylim(len(shown) - 0.5, -0.5)
    ax.set_xlim(0, 1)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1], ["0%", "25%", "50%", "75%", "100%"])
    ax.set_xlabel("Share of the respondents who placed the task in the question")
    ax.legend(handles=[Patch(color=colour, label=usecases.MATRIX_LABEL[key]) for key, colour in pair],
              loc="lower right", frameon=False, fontsize=9)
    ax.set_title(title, loc="left", fontsize=13, fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)
    st.pyplot(fig, width=900)          # a fixed width, so the figure does not grow with a wide screen
    plt.close(fig)


# Cached by ui.get_respondents: the survey file is read once for every page and reader.
respondents = ui.get_respondents(2026)

# ---------------------------------------------------------------- filters (sidebar)
countries, version = ui.shared_filters()
with st.sidebar:
    roles = st.multiselect(
        "Role", options=usecases.role_choices(respondents), default=[], key=f"roles_{version}",
        placeholder="Empty selection = all roles",
        help="The respondent's main role at work (Role). Only the roles held by at least "
             f"{common.MIN_RESPONDENTS} respondents in work are offered; fewer of them answered the task question.")
    experience = st.multiselect(
        "Years of professional experience", options=common.EXPERIENCE_BANDS, default=[],
        key=f"experience_{version}", placeholder="Empty selection = all levels",
        help="Years of work experience (WorkExp), in four bands: " + " · ".join(common.EXPERIENCE_BANDS)
             + ". Respondents who did not give it are in no band.")
    task_count = st.slider(
        "Number of tasks shown", min_value=4, max_value=len(usecases.TASKS), value=10, step=1,
        key=f"tasks_{version}",
        help="How many of the 19 tasks the key figure draws, taken in turn from the most used and the most "
             "ruled out, so that both ends of the ranking are visible, and how many the outlook of the Explore tab "
             "draws, the tasks most expected to grow first. 19 shows every task.")
    ui.reset_button()

    st.subheader("About this axis")
    st.write("For which tasks does AI help, and where do respondents refuse it? The task, usefulness and "
             "satisfaction questions were asked only to respondents who use an AI tool.")
    st.caption("No comparison with 2025: the 2025 survey asked about 13 other tasks over a horizon of three to "
               "five years (docs/HARMONISATION.md). Source: Stack Overflow Developer Survey 2026. The "
               "respondents are volunteers who answered an online survey: the shares describe them, not "
               "everyone who works in software.")

# Every view of the page works on this selection: the filters apply everywhere.
selection = common.filter_respondents(respondents, countries, roles=roles, experience=experience)
tasks, n_tasks = usecases.task_table(selection)
figures = usecases.summary(selection)
# The tasks of the key figure: both ends of the ranking, as many as the slider asks. The page title and the
# figure title both claim only what this figure draws.
shown = usecases.tasks_shown(tasks, task_count)
named_drawn = set(usecases.named_tasks(figures)) <= set(shown["task"])
# The fixed claim is written only on the default view (no filter, slider at its default of 10 tasks); other
# selections get a title built from their figures.
is_default = countries == common.ALL_COUNTRIES and not roles and not experience and task_count == 10

# ---------------------------------------------------------------- header
# The title only claims what the current selection supports.
if n_tasks < common.MIN_RESPONDENTS:
    title = "Use of AI by task: too few respondents in this selection"
elif is_default:
    title = CLAIM
elif usecases.claim_holds(figures) and named_drawn:
    title = (f"In this selection, AI is used first for code ({ui.percent(figures['share_top_used'], figures['n_top_used'], 0)} "
             f"for \"{usecases.TASKS[figures['top_used']]}\"); {ui.percent(figures['share_ruled_out'], figures['n_ruled_out'], 0)} "
             f"rule it out for \"{usecases.TASKS[figures['top_ruled_out']]}\", against "
             f"{ui.percent(figures['current_of_ruled_out'], figures['n_ruled_out'], 0)} who use it")
else:
    title = "Use of AI by task in this selection: where it is used and where it is ruled out"
st.title(title)

scope = []
if roles:
    scope.append("role " + ", ".join(roles))
if experience:
    scope.append("experience " + ", ".join(e.lower() for e in experience))
living = f" living in {countries}" if countries != common.ALL_COUNTRIES else ""
filters_text = " (" + "; ".join(scope) + ")" if scope else ""
# The population sentence shared by every caption of the page: who, then the filters chosen.
who = "Respondents in work" + living + " who use an AI tool" + filters_text
who_tasks = f"{who}, who answered the task question"
ui.population_caption(who_tasks, 2026, n_tasks, note="source: Stack Overflow Developer Survey 2026")

finding, explore, data_tab = st.tabs([":material/insights: The finding", ":material/search: Explore",
                                      ":material/table_chart: Data"])

# The tabs are filled in this order because the finding tab can end the run (see ui.require_minimum):
# the others must already be drawn.
# ---------------------------------------------------------------- tab 2: explore
with explore:
    activity = st.selectbox("Activity", usecases.ACTIVITIES, index=0, key=f"activity_{version}",
                            help="The seven activities of the usefulness and satisfaction questions: "
                                 + " · ".join(usecases.ACTIVITIES) + ".")
    usefulness, n_usefulness = usecases.activity_answers(selection, activity, "usefulness")
    satisfaction, n_satisfaction = usecases.activity_answers(selection, activity, "satisfaction")
    by_activity, n_any = usecases.usefulness_by_activity(selection)

    left, right = st.columns(2)
    for column, table, n, question, name in (
            (left, usefulness, n_usefulness, "usefulness", f"How useful AI proved for {activity.lower()}"),
            (right, satisfaction, n_satisfaction, "satisfaction", f"How AI changed satisfaction with {activity.lower()}")):
        with column:
            if n < common.MIN_RESPONDENTS:
                st.info(f"Only {n:,} respondents answered the {question} question for {activity.lower()} with these "
                        f"filters: fewer than {common.MIN_RESPONDENTS}, nothing is drawn.")
            else:
                ui.share_bars(table["answer"].tolist(), table["share"].tolist(), name, ns=[n] * len(table))
            ui.population_caption(f"{who}, who answered the {question} question for {activity.lower()}", 2026, n,
                                  note="\"Not applicable\" is one of the answers, shown as the last bar"
                                  if question == "usefulness" else "one answer each")

    with st.columns([2, 1])[0]:          # keep the shared chart at a readable width on a wide screen
        ui.share_bars(by_activity["activity"].tolist(), by_activity["share"].tolist(),
                      "Share who found AI useful or very useful, by activity", highlight=[activity],
                      ns=by_activity["respondents"].tolist())
    left_out = by_activity[~by_activity["enough"]]
    note = ("each bar is among the respondents for whom the activity applies: \"Not applicable\" is left out of its "
            "denominator, its n is written beside it")
    if len(left_out):
        note += f" · hatched, fewer than {common.MIN_RESPONDENTS} respondents: " + ", ".join(left_out["activity"])
    ui.population_caption(f"{who}, who answered the usefulness question for at least one activity", 2026, n_any,
                          note=note)

    st.subheader("Where respondents expect to use AI more")
    # Outlook: the same task table, ranked by "expect to use AI more".
    growth, top_expected = usecases.outlook(tasks)
    growth_shown = growth.head(task_count)
    growth_title = (f"Respondents most expect to use AI more for\n\"{usecases.TASKS[top_expected]}\""
                    if top_expected else "Expect to use AI more or less, by task")
    task_bars(growth_shown, growth_title, pair=OUTLOOK_PAIR)
    placed = growth_shown["respondents"]
    note = (f"the {len(growth_shown)} tasks most often in \"expect to use AI more\" (number set by the filter of tasks "
            f"shown) · each task among the respondents who placed it in the question (n from {placed.min():,} to "
            f"{placed.max():,}) · a respondent can both use AI for a task and expect to use it more")
    if (~growth_shown["enough"]).any():
        note += f" · hatched tasks have fewer than {common.MIN_RESPONDENTS} respondents and are not drawn"
    ui.population_caption(who_tasks, 2026, n_tasks, note=note)

    st.subheader("One task across groups")
    left, middle, right = st.columns(3)
    task = left.selectbox("Task", list(usecases.TASKS), index=list(usecases.TASKS).index("Writing or improving tests"),
                          format_func=usecases.TASKS.get, key=f"group_task_{version}",
                          help="One of the 19 tasks of the question, by its short label.")
    answer = middle.selectbox("Answer", list(usecases.MATRIX), format_func=usecases.MATRIX_LABEL.get,
                              key=f"group_answer_{version}", help="The column of the task question to compare.")
    by = right.selectbox("Groups", list(usecases.GROUPS), format_func=usecases.GROUPS.get, key=f"group_by_{version}",
                         help="Years of professional experience (WorkExp) or size of the organisation (OrgSize), "
                              "in four bands. Respondents who did not give it are in no group.")
    # One bar per group; a group under the minimum is hatched by ui.share_bars.
    by_group, n_group = usecases.task_by_group(selection, task, answer, by)
    if by_group.empty:
        st.info(f"Nobody placed \"{usecases.TASKS[task]}\" in the task question with these filters: nothing is drawn.")
    else:
        with st.columns([2, 1])[0]:      # same readable width as the other charts of the tab
            ui.share_bars(by_group["group"].tolist(), by_group["share"].tolist(),
                          f"{usecases.MATRIX_LABEL[answer]}: \"{usecases.TASKS[task]}\",\nby {usecases.GROUPS[by].lower()}",
                          ns=by_group["respondents"].tolist())
    note = (f"each group among the respondents who placed \"{usecases.TASKS[task]}\" in the question, n beside each bar "
            "· the other filters of the page apply")
    if (~by_group["enough"]).any():
        note += f" · hatched, fewer than {common.MIN_RESPONDENTS} respondents"
    ui.population_caption(f"{who}, who placed this task in the task question", 2026, n_group, note=note)

# ---------------------------------------------------------------- tab 3: data
with data_tab:
    # A share under the minimum is blanked here as in the figures; the counts stay.
    st.subheader("Use of AI by task")
    # Blank the shares of the tasks under the minimum, as in the figures; the counts stay visible.
    shares = {key: tasks[key].where(tasks["enough"]) for key in usecases.MATRIX}
    st.dataframe(tasks[["label", "task", "respondents", "current_n", "no_plan_n"]].assign(**shares), hide_index=True,
                 column_config={"label": "Task", "task": "Survey wording", "respondents": "Respondents who placed the task",
                                "current_n": "Currently use (count)", "no_plan_n": "Do not plan to (count)",
                                **{key: st.column_config.NumberColumn(label, format="percent")
                                   for key, label in usecases.MATRIX_LABEL.items()}})
    ui.population_caption(who_tasks, 2026, n_tasks,
                          note="the shares of a task are among the respondents who placed it in at least one column; a "
                               "task can be in several columns, so its five shares can add up to more than 100%")

    for table, n, question, column_name in ((usefulness, n_usefulness, "usefulness", "Answer (AIImpact)"),
                                            (satisfaction, n_satisfaction, "satisfaction", "Answer (AISat)")):
        st.subheader(f"{question.capitalize()}: {activity}")
        st.dataframe(table.assign(share=table["share"] if n >= common.MIN_RESPONDENTS else float("nan")),
                     hide_index=True,
                     column_config={"answer": column_name, "respondents": "Respondents",
                                    "share": st.column_config.NumberColumn("Share", format="percent")})
        ui.population_caption(f"{who}, who answered the {question} question for {activity.lower()}", 2026, n)

    st.subheader("Useful or very useful, by activity")
    st.dataframe(by_activity.assign(share=by_activity["share"].where(by_activity["enough"])), hide_index=True,
                 column_config={"activity": "Activity", "answered": "Answered", "not_applicable": "Not applicable",
                                "respondents": "Respondents for whom it applies", "useful": "Useful or very useful",
                                "share": st.column_config.NumberColumn("Share", format="percent"),
                                "enough": f"At least {common.MIN_RESPONDENTS} respondents"})
    ui.population_caption(f"{who}, who answered the usefulness question for at least one activity", 2026, n_any,
                          note="the share is among the respondents for whom the activity applies")
    st.caption("No comparison with 2025: the 2025 survey asked about 13 other tasks over a horizon of three to five "
               "years, and had no usefulness or satisfaction question by activity (docs/HARMONISATION.md).")

# ---------------------------------------------------------------- tab 1: the finding
with finding:
    # Below the minimum the run stops here, after the other tabs are drawn.
    ui.require_minimum(n_tasks, "the task question")

    c1, c2, c3 = st.columns(3)
    top_used = usecases.TASKS[figures["top_used"]] if figures["top_used"] else "n/a"
    top_ruled_out = usecases.TASKS[figures["top_ruled_out"]] if figures["top_ruled_out"] else "n/a"
    c1.metric(f"Use AI for: {top_used}", ui.percent(figures["share_top_used"], figures["n_top_used"]), border=True,
              help=f"The task most often in \"currently use AI for this\": share of the {figures['n_top_used']:,} "
                   "respondents who placed this task in the question.")
    c2.metric(f"Rule it out for: {top_ruled_out}", ui.percent(figures["share_ruled_out"], figures["n_ruled_out"]),
              border=True, help=f"The task most often in \"do not use AI for this and do not plan to\": share of the "
                   f"{figures['n_ruled_out']:,} respondents who placed this task in the question. "
                   f"{ui.percent(figures['current_of_ruled_out'], figures['n_ruled_out'])} of them use AI for it.")
    c3.metric("Tasks ruled out more than used",
              "n/a" if figures["ruled_out_more"] is None else f"{figures['ruled_out_more']} of {len(usecases.TASKS)}",
              border=True, help="Tasks where more respondents do not plan to use AI than currently use it.")
    if figures["top_used"] is None:
        st.info(f"Only {figures['tasks_enough']} of the {len(usecases.TASKS)} tasks were placed by at least "
                f"{common.MIN_RESPONDENTS} respondents in this selection: the tasks are not ranked, and the metrics "
                "show n/a. The tasks under the minimum are hatched in the figure.")

    figure_title = ("Respondents use AI most for code and rule it out most\nfor emails and production operations"
                    if usecases.claim_holds(figures) and named_drawn else "Current use of AI and refusal, by task")
    placed = tasks.loc[tasks["task"].isin(shown["task"]), "respondents"]
    note = (f"{len(shown)} of the 19 tasks, taken in turn from the most used and the most ruled out, sorted by current "
            f"use · each task among the respondents who placed it in the question (n from {placed.min():,} to "
            f"{placed.max():,}) · a task can be in several columns of the question · the three metrics above rest on "
            "the same respondents")
    if (~shown["enough"]).any():
        note += f" · hatched tasks have fewer than {common.MIN_RESPONDENTS} respondents and are not drawn"
    with st.container(border=True):
        task_bars(shown, figure_title)
        ui.population_caption(who_tasks, 2026, n_tasks, note=note)

    # On the world view, repeat the finding for France with the same filters, or say why it cannot be ranked.
    if countries == common.ALL_COUNTRIES:
        france = usecases.summary(common.filter_respondents(respondents, "France", roles=roles, experience=experience))
        if france["n"] >= common.MIN_RESPONDENTS and france["top_used"]:
            st.info(f"**And in France?** Among the {france['n']:,} respondents in work living in France{filters_text} "
                    f"who use an AI tool and answered the task question, the most used task is "
                    f"\"{usecases.TASKS[france['top_used']]}\" ({ui.percent(france['share_top_used'], france['n_top_used'])}, "
                    f"n = {france['n_top_used']:,}) and the most ruled out is \"{usecases.TASKS[france['top_ruled_out']]}\" "
                    f"({ui.percent(france['share_ruled_out'], france['n_ruled_out'])} do not plan to use AI for it, "
                    f"{ui.percent(france['current_of_ruled_out'], france['n_ruled_out'])} use it, n = {france['n_ruled_out']:,}). "
                    + ("With these filters, the French sample still supports the ranking of tasks."
                       if roles or experience else
                       "This sample supports the ranking of tasks, but France combined with a role or an experience "
                       "band mostly falls under 100 respondents."))
        else:
            st.info(f"Too few respondents living in France answered the task question with these filters "
                    f"({france['n']:,}; only {france['tasks_enough']} of the {len(usecases.TASKS)} tasks were placed by at "
                    f"least {common.MIN_RESPONDENTS}): the tasks are not ranked for France.")
