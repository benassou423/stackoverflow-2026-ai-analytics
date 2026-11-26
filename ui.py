"""Streamlit helpers shared by the pages: data access, shared filter, captions, the standard bar chart.

No analysis here: what is true is decided in logic/. These helpers only show it.
"""
import math

import matplotlib.pyplot as plt
import streamlit as st

from logic import common, data

ACCENT, GREY, LIGHT = "#C0392B", "#BDB7AC", "#E9E5DE"


# ---------------------------------------------------------------- data
@st.cache_data
def get_respondents(year=2026):
    """The respondents in work of the year (2026 or 2025), loaded once and shared by every rerun and
    every reader. When a survey file is missing, it is downloaded first: this is what makes a deployed
    copy work, since the data is never committed. Concurrent readers wait for the first download."""
    if data.missing_files():
        with st.spinner("Downloading the survey files from the Stack Overflow archive (once, about 260 MB) ..."):
            data.download_data()
    return data.load_respondents(year)


@st.cache_data
def get_funnel(year=2026):
    """How the population is built: computed once, it never depends on the filters."""
    return data.population_funnel(year)


# ---------------------------------------------------------------- filters
def shared_filters():
    """Draw the "Filters" subheader and the shared radio "Countries" in the sidebar.
    Returns (countries, version): the choice, and the counter that every other widget of the page
    must carry in its key (key=f"name_{version}") so that the reset button brings back its default.
    Streamlit forgets the widgets of a page when the reader opens another one: the choice is copied
    to st.session_state.countries and given back as the default value on the next page."""
    if "filters_version" not in st.session_state:
        st.session_state.filters_version = 0
    if "countries" not in st.session_state:
        st.session_state.countries = common.ALL_COUNTRIES
    version = st.session_state.filters_version
    with st.sidebar:
        st.subheader("Filters")
        countries = st.radio("Countries", common.COUNTRY_CHOICES, key=f"countries_{version}",
                             index=common.COUNTRY_CHOICES.index(st.session_state.countries),
                             help="France keeps the respondents who live in France.")
    st.session_state.countries = countries
    return countries, version


def _reset_filters():
    """Callback of the reset button: runs before the next rerun draws the widgets."""
    st.session_state.filters_version += 1
    st.session_state.countries = common.ALL_COUNTRIES


def reset_button():
    """Draw the "Reset filters" button (in the sidebar when called inside it). A click gives every
    widget a new key, so it comes back to its default value, and puts Countries back to all countries."""
    st.button("Reset filters", on_click=_reset_filters, width="stretch")


# ---------------------------------------------------------------- what a figure must say
def population_caption(who, year, n, note=""):
    """The standard line under a figure: who, which year, how many respondents answered that
    question after the filters, and that they are volunteers of an online survey.
    year is a number or a text such as "2025 and 2026"; note is an optional last sentence."""
    st.caption(f"{who} · {year} · n = {n:,} respondents · volunteers who answered an online survey: "
               "the shares describe these respondents only" + (f" · {note}" if note else ""))


def require_minimum(n, what):
    """Below MIN_RESPONDENTS respondents, show a warning and stop the page: no figure is drawn.
    what is the question or figure, in a few words ("the AI tools question"). The stop ends the whole
    run, so call it after everything that must always be shown."""
    if n < common.MIN_RESPONDENTS:
        st.warning(f"Only {n:,} respondents answered {what} with these filters. A share needs at least "
                   f"{common.MIN_RESPONDENTS} respondents to be shown: widen the filters or reset them.")
        st.stop()


def percent(share, n, digits=1):
    """A share (a fraction) as text such as "86.7%", or "n/a" when it cannot be computed (None, NaN)
    or rests on fewer than MIN_RESPONDENTS respondents."""
    if share is None or math.isnan(share) or n < common.MIN_RESPONDENTS:
        return "n/a"
    return f"{100 * share:.{digits}f}%"


def points_vs_2025(change):
    """A change between 2026 and 2025 (a fraction) as text such as "+2.0 points vs 2025", or None
    when there is no change to show (None or NaN: a year had too few respondents)."""
    if change is None or math.isnan(change):
        return None
    return f"{100 * change:+.1f} points vs 2025"


# ---------------------------------------------------------------- the standard chart of the app
def share_bars(labels, shares, title, highlight=(), ns=None):
    """Horizontal bars of shares, first label at the top, shown with st.pyplot.
    labels: one text per bar. shares: fractions between 0 and 1 (None or NaN when not computable).
    title: the message of the figure, written on the left. highlight: the labels drawn in the accent
    colour (what carries the claim); the others are grey. ns: optional respondents per bar, written
    after the value; a bar with fewer than MIN_RESPONDENTS respondents is not drawn, it is hatched
    and says so."""
    fig, ax = plt.subplots(figsize=(9, 0.6 * len(labels) + 1.3), layout="constrained")
    for i, (label, share) in enumerate(zip(labels, shares)):
        n = None if ns is None else ns[i]
        too_few = n is not None and n < common.MIN_RESPONDENTS
        if too_few or share is None or math.isnan(share):
            ax.barh(i, 1, color="none", edgecolor=LIGHT, hatch="///")
            ax.text(0.5, i, "too few respondents" + (f" (n = {n:,})" if n is not None else ""),
                    ha="center", va="center", fontsize=9, color="grey")
            continue
        ax.barh(i, share, color=ACCENT if label in highlight else GREY)
        ax.text(share + 0.01, i, f"{share:.0%}" + (f"  (n = {n:,})" if n is not None else ""),
                va="center", fontsize=10)
    ax.set_yticks(range(len(labels)), labels)
    ax.set_ylim(len(labels) - 0.5, -0.5)
    ax.set_xlim(0, 1.3)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1], ["0%", "25%", "50%", "75%", "100%"])
    ax.set_xlabel("Share of respondents who answered the question")
    ax.set_title(title, loc="left", fontsize=13, fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)
    st.pyplot(fig)
    plt.close(fig)
