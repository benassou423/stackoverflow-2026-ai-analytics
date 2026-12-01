# PAGE "Tools" (axis 3). This file only DISPLAYS: every computation lives in logic/tools.py.
# Streamlit runs this file from top to bottom each time the reader touches a filter.
import math

import matplotlib.pyplot as plt
import streamlit as st
from matplotlib.patches import Patch

import ui
from logic import common, tools

# The finding of the axis: it is the page title on the default view (all countries, coding assistants, all sizes).
# It is true on that view: Claude Code is wanted by 42% of respondents, GitHub Copilot by 19%.
CLAIM = ("Claude Code is the coding assistant respondents most want to use next, far ahead of GitHub Copilot, "
         "the other tool most of them already use")

# What the reader sees for each family: the noun, the title of a descriptive figure, the question.
# Texts that change with the family chosen (coding assistants or model vendors):
# the noun, the question asked, the neutral title and the help text of the filter.
NOUN = {tools.ASSISTANTS: "coding assistant", tools.VENDORS: "model vendor"}
QUESTION = {tools.ASSISTANTS: "coding assistants and agents question", tools.VENDORS: "model vendors question"}
DESCRIPTIVE_TITLE = {tools.ASSISTANTS: "Coding assistants: used in the past year and wanted next, in this selection",
                     tools.VENDORS: "Model vendors: used in the past year and wanted next, in this selection"}
FAMILY_HELP = ("Coding assistants and agents: tools such as Claude Code or GitHub Copilot (AICodeAgent questions). "
               "Model vendors: the companies whose models power the tools, such as Anthropic or OpenAI (LLM questions).")


# Figure with two bars per row (e.g. "used" in grey and "wanted" in red).
# Drawn here with matplotlib because ui.share_bars can only draw one series.
# It computes no percentage: it receives shares already computed by logic/tools.py.
def two_series_bars(names, first, second, labels, title, colours, xlabel):
    """Two shares per name as grouped horizontal bars, first name at the top, shown with st.pyplot.
    first and second: fractions between 0 and 1 (NaN when not computable); labels: the name of each
    series; colours: the colour of each series; the title is the message of the figure, on the left."""
    # The figure grows with the number of rows so that the bars stay readable.
    fig, ax = plt.subplots(figsize=(9, 0.8 * len(names) + 1.6), layout="constrained")
    # For each row i: the bar of series 1 sits slightly above (-0.2), the bar of series 2 slightly below (+0.2).
    for i, (a, b) in enumerate(zip(first, second)):
        for offset, share, colour in ((-0.2, a, colours[0]), (0.2, b, colours[1])):
            # A share that cannot be computed (None or NaN) is not drawn: it is never shown as 0%.
            if share is None or math.isnan(share):
                continue
            # Draw the bar, then write its value just to its right.
            ax.barh(i + offset, share, height=0.36, color=colour)
            ax.text(share + 0.01, i + offset, f"{share:.0%}", va="center", fontsize=9)
    # Layout: names on the left, first name at the top (inverted axis), x axis from 0% to 100%.
    ax.set_yticks(range(len(names)), names)
    ax.set_ylim(len(names) - 0.5, -0.5)
    ax.set_xlim(0, 1.05)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1], ["0%", "25%", "50%", "75%", "100%"])
    ax.set_xlabel(xlabel)
    ax.set_title(title, loc="left", fontsize=13, fontweight="bold")
    # Legend built by hand (Patch) to get the right colours.
    ax.legend(handles=[Patch(color=colours[0], label=labels[0]), Patch(color=colours[1], label=labels[1])],
              frameon=False, loc="lower right")
    # Style rule of the project: no frame at the top and on the right.
    ax.spines[["top", "right"]].set_visible(False)
    # Show the figure in the page, then close it to free memory.
    st.pyplot(fig)
    plt.close(fig)


# Figure with one series: the share of a tool's users who want to keep it (Explore tab).
# Only the first bar (the one the title names) is red: colour is kept for what carries the message.
def keep_bars(names, shares, users, title, xlabel):
    """Horizontal bars of one share per tool, highest first, shown with st.pyplot. users: the number of
    respondents who used each tool, written after the value. xlabel says what the share is among. Only
    the first bar, the one the title names, is in the accent colour."""
    fig, ax = plt.subplots(figsize=(9, 0.4 * len(names) + 1.3), layout="constrained")
    for i, (share, n) in enumerate(zip(shares, users)):
        # Red for the first (best) bar, grey for the others; write the share and the number of users (n).
        ax.barh(i, share, color=ui.ACCENT if i == 0 else ui.GREY)
        ax.text(share + 0.01, i, f"{share:.0%}  (n = {n:,} users)", va="center", fontsize=9)
    ax.set_yticks(range(len(names)), names)
    ax.set_ylim(len(names) - 0.5, -0.5)
    ax.set_xlim(0, 1.3)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1], ["0%", "25%", "50%", "75%", "100%"])
    # The axis says what the share is among (the tool's users, or all the respondents who answered).
    ax.set_xlabel(xlabel)
    ax.set_title(title, loc="left", fontsize=13, fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)
    st.pyplot(fig)
    plt.close(fig)


# --- DATA: the respondents in work of 2026 (loaded once thanks to the cache of ui.py).
respondents = ui.get_respondents(2026)

# ---------------------------------------------------------------- filters (sidebar)
# "Countries" filter (all countries / France), shared by every page.
# `version` is a counter put in the key of every widget: a click on "Reset filters"
# increases it, the widgets get new keys and so come back to their default value.
countries, version = ui.shared_filters()
# Everything in this block appears in the sidebar (the filters).
with st.sidebar:
    # Filter 1: the family. Default (index=0): coding assistants.
    family = st.radio("Family", [tools.ASSISTANTS, tools.VENDORS], index=0, key=f"family_{version}",
                      help=FAMILY_HELP)
    # Filter 2: how many tools the main figure draws (3 to 20, 10 by default).
    shown = st.slider("Number of tools shown", min_value=3, max_value=20, value=10, key=f"shown_{version}",
                      help="How many of the most used tools the key figure of the first tab draws. The Explore "
                           "tab always shows every tool with enough users.")
    # Filter 3: organisation size. Empty list = no filter = all sizes (this is the default).
    org_sizes = st.multiselect(
        "Organisation size", options=list(common.ORG_SIZE_GROUPS), default=[], key=f"org_sizes_{version}",
        placeholder="Empty selection = all sizes",
        help="Number of employees of the organisation, in four groups: " + " · ".join(common.ORG_SIZE_GROUPS)
             + ". Freelancers count in Fewer than 20. Respondents who answered \"I don’t know\" are in no group.")
    # "Reset filters" button: puts everything back to default, Countries included.
    ui.reset_button()

    # Short text that explains the axis and the source, and recalls that respondents are volunteers of an online survey.
    st.subheader("About this axis")
    st.write("Which coding assistants and which model vendors should be shortlisted? The two questions were "
             "shown to respondents whether or not they use AI tools: the respondents counted are those who "
             "answered at least one of their columns (used, wanted next, admired).")
    st.caption("Source: Stack Overflow Developer Survey 2026 (2025 for the comparison). The respondents are "
               "volunteers who answered an online survey: the shares describe them, not everyone who works "
               "in software.")

# --- HOW THE DATA IS PROCESSED (computations are done in logic/, never here) ---
# 1) Apply the filters (country, organisation size) to the respondents in work.
# 2) tool_table computes, for each tool: who used it, who wants it, who wants to keep it;
#    n = number of respondents who answered the question (the base of the shares).
# 3) finding_summary derives the figures of the finding: most used tool, most wanted, second most wanted.
selection = common.filter_respondents(respondents, countries, org_sizes)
table, n = tools.tool_table(selection, family)
summary = tools.finding_summary(table, n)
noun, question = NOUN[family], QUESTION[family]
# Default view = no filter touched AND family "coding assistants": the only view that shows the fixed title-message.
is_default = countries == common.ALL_COUNTRIES and not org_sizes and family == tools.ASSISTANTS

# ---------------------------------------------------------------- header
# The title only claims what the current selection supports.
# Choice of the title. It only says what the selection allows:
# - fewer than 100 respondents: say so, claim nothing;
# - default view: the title-message (CLAIM);
# - another selection where the gap holds (at least 1.5 times): same sentence with the selection's own figures;
# - otherwise: a neutral title that claims nothing.
if n < common.MIN_RESPONDENTS:
    title = f"{family}: too few respondents in this selection"
elif is_default:
    title = CLAIM
elif tools.claim_holds(summary):
    title = (f"In this selection, {summary['most_wanted'][0]} is the {noun} respondents most want to use next "
             f"({ui.percent(summary['most_wanted'][1], n, 0)}), ahead of {summary['second_wanted'][0]} "
             f"({ui.percent(summary['second_wanted'][1], n, 0)})")
else:
    title = DESCRIPTIVE_TITLE[family]
st.title(title)

# Build the caption texts: they name exactly the population counted
# ("respondents in work, living in France, who answered the question ...").
scope = []
if org_sizes:
    scope.append("organisation size " + ", ".join(org_sizes))
living = f" living in {countries}" if countries != common.ALL_COUNTRIES else ""
filters_text = " (" + "; ".join(scope) + ")" if scope else ""
who = "Respondents in work" + living + filters_text
who_answered = f"{who} who answered the {question}"
# Caption under the title: who, which year, n = number of respondents, and the reminder that they are volunteers.
ui.population_caption(who_answered, 2026, n, note="source: Stack Overflow Developer Survey 2026")

# The four tabs of the page.
finding, explore, compare, data_tab = st.tabs(["The finding", "Explore", "Compare with 2025", "Data"])

# The tabs are filled in this order because the finding tab can end the run (see ui.require_minimum):
# the others must already be drawn.
# ---------------------------------------------------------------- tab 2: explore
# ===== EXPLORE TAB: among the users of a tool, which share wants to keep it? =====
with explore:
    st.subheader(f"Which {noun}s keep their users")
    # The reader chooses what the tools are ranked by. Default (index=0): the share of users who want to keep it.
    measure = st.selectbox("Rank the tools by", list(tools.EXPLORE_MEASURES), index=0, key=f"measure_{version}",
                           help="Users who want to keep it: among the respondents who used the tool, the share who "
                                "also want to use it next (the survey's own \"admired\"). Used in the past year "
                                "and Want to use next: among all the respondents who answered the question. In "
                                "every case only the tools with at least 100 users are drawn.")
    share_column = tools.EXPLORE_MEASURES[measure]
    # keep_table keeps the tools with at least 100 users, sorted by decreasing share of the measure chosen,
    # and counts (left_out) those it drops because they have fewer than 100 users.
    kept, left_out = tools.keep_table(table, share_column)
    # No tool has enough users: say it instead of drawing a misleading figure.
    if kept.empty:
        st.info(f"No {noun} has at least {common.MIN_RESPONDENTS} users among the respondents who answered the "
                f"{question} with these filters: nothing is drawn. Widen the filters or reset them.")
    elif share_column == "keep_share":
        # The share is among the tool's users: its base is the number of users of the leading tool.
        keep_bars(kept["tool"].tolist(), kept["keep_share"].tolist(), kept["used_users"].tolist(),
                  f"Share of each {noun}'s users who want to use it next: {kept.loc[0, 'tool']} leads with "
                  f"{ui.percent(kept.loc[0, 'keep_share'], kept.loc[0, 'used_users'], 0)}",
                  "Share of the tool's users (used it in the past year) who also want to use it next")
    else:
        # Used / wanted: the share is among all the respondents who answered the question (base n).
        what = "used it in the past year" if share_column == "used_share" else "want to use it next"
        keep_bars(kept["tool"].tolist(), kept[share_column].tolist(), kept["used_users"].tolist(),
                  f"Share of respondents who {what}, by {noun}: {kept.loc[0, 'tool']} leads with "
                  f"{ui.percent(kept.loc[0, share_column], n, 0)}",
                  "Share of respondents who answered the question")
    # The caption recalls the definition of the measure and how many tools were left out.
    if share_column == "keep_share":
        ui.population_caption(f"{who_answered}; each bar counts only the respondents who used its tool", 2026, n,
                              note="the survey's own \"admired\": used in the past year AND wanted next · "
                                   f"{left_out} {noun}s with fewer than {common.MIN_RESPONDENTS} users are left out")
    else:
        ui.population_caption(who_answered, 2026, n,
                              note="each share is among these respondents; only the tools with at least "
                                   f"{common.MIN_RESPONDENTS} users are drawn · "
                                   f"{left_out} {noun}s with fewer than {common.MIN_RESPONDENTS} users are left out")

# ---------------------------------------------------------------- tab 3: compare with 2025
# ===== COMPARE WITH 2025 TAB (model vendors only) =====
# `comparison` stays None until the comparison is computed; the Data tab uses it.
comparison = None
with compare:
    # Toggle off by default: the 2025 file (141 MB) is only read when the reader asks.
    compare_on = st.toggle("Compare with the 2025 survey", value=False, key=f"compare_{version}",
                           help="Off by default: the 2025 file (141 MB) is only read when you ask. The same "
                                "filters are applied to both years. Model vendors only.")
    # State the limit honestly: in 2025 the question was gated, in 2026 it was not.
    # So we compare respondents who named at least one model they used: the closest population, not an identical one.
    if family == tools.VENDORS:
        st.info("**The closest common population, not an identical one.** In 2025 the model question was shown to "
                "respondents who answered Yes to \"did you use or integrate specific LLMs to power your development "
                "tools or applications in the last year\" (a few who skipped that question answered it too); those "
                "who answered No never saw it. In 2026 nothing gates the question. Both years are therefore counted "
                "among the respondents who named at least one model they used in the past year, but the 2025 gate "
                "has no 2026 counterpart (docs/HARMONISATION.md, section 4). The wording also differs (2025: "
                "\"development work\", 2026: \"work\"), and the 2025 list names model families, not vendors.")
    # Three cases: wrong family (message), toggle off (invitation), toggle on (compute).
    if family != tools.VENDORS:
        st.caption("The comparison exists for model vendors only: the 2025 survey did not ask about coding "
                   "assistants and agents in the same way. Choose \"Model vendors\" in the Family filter.")
    elif not compare_on:
        st.caption("Turn it on to compare the share of respondents who used each vendor in 2025 and 2026.")
    else:
        # Apply the SAME filters (country, size) to 2025 as to 2026, then compare_vendors does the comparison.
        selection_2025 = common.filter_respondents(ui.get_respondents(2025), countries, org_sizes)
        comparison = tools.compare_vendors(selection, selection_2025)
        compared, n_2026, n_2025 = comparison
        # Minimum-of-100 rule: if one of the two years is too small, draw nothing.
        if min(n_2026, n_2025) < common.MIN_RESPONDENTS:
            st.warning(f"Too few respondents named a model they used in one of the years (2026: {n_2026:,}, "
                       f"2025: {n_2025:,}): nothing is drawn. Widen the filters or reset them.")
        else:
            two_series_bars(compared["vendor"].tolist(), compared["share_2025"].tolist(),
                            compared["share_2026"].tolist(), ("2025", "2026"),
                            "Share of respondents who used each model vendor, in 2025 and in 2026",
                            (ui.GREY, ui.ACCENT), "Share of respondents who named at least one model they used")
            ui.population_caption(f"{who}, who named at least one model vendor they used", "2025 and 2026",
                                  min(n_2026, n_2025),
                                  note=f"n = {n_2026:,} in 2026 and {n_2025:,} in 2025; vendors present in both years")
            # Notes on Anthropic and Microsoft: their rises come partly from the 2025 list, not only from the market.
            for row in compared[compared["note"] != ""].itertuples():
                st.caption(f"**{row.vendor}.** {row.note}")
            st.caption("The volunteers who answer change from one year to the next: a difference is a "
                       "difference between two groups of respondents, not proof of a change among everyone who "
                       "works in software.")

# ---------------------------------------------------------------- tab 4: data
# ===== DATA TAB: the tables behind every figure, with their n =====
with data_tab:
    # A share under the minimum is blanked here as in the figures; the counts stay.
    st.subheader(f"Each {noun}: used, wanted next, kept")
    # Shares on fewer than 100 respondents are left empty (NaN) here as in the figures; the counts stay.
    st.dataframe(table.assign(used_share=table["used_share"] if n >= common.MIN_RESPONDENTS else float("nan"),
                              want_share=table["want_share"] if n >= common.MIN_RESPONDENTS else float("nan"),
                              keep_share=table["keep_share"].where(table["enough"])),
                 hide_index=True,
                 column_config={"tool": "Tool", "used_users": "Respondents who used it",
                                "used_share": st.column_config.NumberColumn("Used in the past year", format="percent"),
                                "want_users": "Respondents who want it next",
                                "want_share": st.column_config.NumberColumn("Want it next", format="percent"),
                                "kept_users": "Used and want it next",
                                "keep_share": st.column_config.NumberColumn("Users who want to keep it", format="percent"),
                                "enough": f"At least {common.MIN_RESPONDENTS} users"})
    ui.population_caption(who_answered, 2026, n,
                          note="used and wanted shares are among these respondents; the share of users who want to "
                               f"keep a tool is among its users and left blank under {common.MIN_RESPONDENTS} of them")

    st.subheader("Model vendors in 2025 and 2026")
    # The comparison table only exists when the toggle of the Compare tab is on.
    if comparison is None:
        st.caption("Turn on the comparison in the tab \"Compare with 2025\", with the family \"Model vendors\", "
                   "to see its table here.")
    else:
        compared, n_2026, n_2025 = comparison
        enough = min(n_2026, n_2025) >= common.MIN_RESPONDENTS
        st.dataframe(compared.assign(share_2026=compared["share_2026"] if n_2026 >= common.MIN_RESPONDENTS else float("nan"),
                                     share_2025=compared["share_2025"] if n_2025 >= common.MIN_RESPONDENTS else float("nan"),
                                     change=compared["change"] if enough else float("nan")),
                     hide_index=True,
                     column_config={"vendor": "Vendor", "users_2026": "Respondents 2026", "users_2025": "Respondents 2025",
                                    "share_2026": st.column_config.NumberColumn("Share 2026", format="percent"),
                                    "share_2025": st.column_config.NumberColumn("Share 2025", format="percent"),
                                    "change": st.column_config.NumberColumn("Change, 2026 minus 2025", format="percent"),
                                    "note": "Note"})
        ui.population_caption(f"{who}, who named at least one model vendor they used", "2025 and 2026",
                              min(n_2026, n_2025), note=f"n = {n_2026:,} in 2026 and {n_2025:,} in 2025")

# ---------------------------------------------------------------- tab 1: the finding
# ===== THE FINDING TAB (filled last) =====
# ui.require_minimum can stop the whole page (st.stop): the other tabs are therefore filled before this one.
with finding:
    # Fewer than 100 respondents: warning and stop, no figure is shown.
    ui.require_minimum(n, f"the {question}")

    # Three key figures: number of respondents, most used tool, most wanted tool.
    c1, c2, c3 = st.columns(3)
    c1.metric("Answered the question", f"{n:,}",
              help=f"Respondents in work who answered the {question} (at least one column filled), after the filters.")
    most_used_name, most_used_share = summary["most_used"]
    most_wanted_name, most_wanted_share = summary["most_wanted"]
    c2.metric(f"Most used: {most_used_name}", ui.percent(most_used_share, n),
              help=f"Share of respondents who used it in the past year, among those who answered the {question}.")
    c3.metric(f"Most wanted next: {most_wanted_name}", ui.percent(most_wanted_share, n),
              help=f"Share of respondents who want to use it next, among those who answered the {question}.")
    ui.population_caption(who_answered, 2026, n,
                          note="the shares are among these respondents; one who ticked nothing in a column counts "
                               "as not using, or not wanting, the tool")

    # Main figure: the `shown` most used tools, "used" (grey) next to "wanted" (red).
    drawn = tools.most_used(table, shown)
    # the title may only name tools that are drawn
    # The figure title may only name tools that are drawn (fix made by the group).
    if tools.claim_holds(summary) and {summary["most_wanted"][0], summary["second_wanted"][0]} <= set(drawn["tool"]):
        figure_title = (f"{summary['most_wanted'][0]} is wanted next by {ui.percent(summary['most_wanted'][1], n, 0)} "
                        f"of respondents, {summary['second_wanted'][0]} by {ui.percent(summary['second_wanted'][1], n, 0)}")
    else:
        figure_title = f"Used in the past year and wanted next, for the most used {noun}s"
    two_series_bars(drawn["tool"].tolist(), drawn["used_share"].tolist(), drawn["want_share"].tolist(),
                    ("Used in the past year", "Want to use next"), figure_title, (ui.GREY, ui.ACCENT),
                    "Share of respondents who answered the question")
    ui.population_caption(who_answered, 2026, n,
                          note=f"the {len(drawn)} most used {noun}s, most used first; \"Other, please specify\" "
                               "is not listed")

    # "And in France?" box: redo the computation on respondents living in France (same size filter)
    # and write a figure only if at least 100 respondents answered.
    if countries == common.ALL_COUNTRIES:
        france_table, n_france = tools.tool_table(common.filter_respondents(respondents, "France", org_sizes), family)
        france = tools.finding_summary(france_table, n_france)
        if n_france >= common.MIN_RESPONDENTS:
            used_text = f"{ui.percent(france['most_used'][1], n_france)} used it"
            wanted_text = f"{ui.percent(france['most_wanted'][1], n_france)} want it next"
            # The sentence differs depending on whether the same tool leads both rankings (used and wanted).
            if france["most_used"][0] == france["most_wanted"][0]:
                ranking = f"{france['most_used'][0]} is both the most used and the most wanted next ({used_text}, {wanted_text})"
            else:
                ranking = (f"{france['most_wanted'][0]} is the most wanted next "
                           f"({ui.percent(france['most_wanted'][1], n_france)}) and {france['most_used'][0]} the most "
                           f"used ({ui.percent(france['most_used'][1], n_france)})")
            st.info(f"**And in France?** Among the {n_france:,} respondents in work living in France{filters_text} "
                    f"who answered the {question}, {ranking}. This sample is enough for the leading tools, "
                    "not for most of the smaller ones.")
        else:
            st.info(f"Only {n_france:,} respondents living in France answered the {question} with these "
                    "filters: no figure is given for France.")
