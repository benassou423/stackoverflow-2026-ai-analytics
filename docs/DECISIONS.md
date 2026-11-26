# Design decisions

The choices behind the main dashboard and the common core, in the form of the course's `DECISIONS.md`.
The axes add their own notes in `docs/axes/`.

## 1. The message of the dashboard

**Coding assistants are already everyday tools, but trust stops where verification stops.**
Among the 24,866 respondents in work of the 2026 survey, 71.3% of those who answered the AI tools question
(n = 14,159) use an AI coding assistant, 75.0% of those users every day; only 6.8% of the 12,099 who
answered the trust question trust AI output for important work decisions, against 48.6% when the output is
easy to verify. For the sponsor, licences are not the difficulty: the budget to plan is the time to review
and verify what the assistants produce. Details: [`FRAMING.md`](FRAMING.md).

## 2. Questions of the reader that became filters

1. **"And in France?"** The sponsor is on the French market and France has 661 respondents in work. Filter:
   **Countries** (all countries or France), shared by every page. The message tab also answers it without
   touching the filter, in a sentence under the figure.
2. **"Does it hold in companies of our size?"** Filter: **Organisation size**, four groups built from the nine
   answers of `OrgSize`.
3. **"And for our senior engineers?"** Filter: **Years of professional experience**, four bands built from
   `WorkExp`.

The fourth question, "has it changed since last year?", is not a filter but an option of its own: the
**Compare with 2025** tab. All four can be answered with columns of the survey; none needs data we lack,
such as the cost of a licence.

## 3. What is cached, and why

Only `ui.get_respondents(year)` and `ui.get_funnel(year)`, with `@st.cache_data`. They are values computed
from a public file, the same for every reader, and each reader gets a copy. Reading and preparing the
122 MB file takes about a second. `@st.cache_resource` is not used: the app holds no connection and no model.
The 2025 file is read only when the reader turns the comparison on, then cached like the other.

Filtering and shares are not cached: a few milliseconds on 25,000 rows, and thousands of combinations of
filters would each keep a copy in memory. After a change in `logic/`, clear the cache with **C**.
`get_respondents` also downloads the data when a file is missing, so that a deployed copy works with an
empty `data/` folder; the cache makes concurrent readers wait for the first download.

## 4. Filters and their default values

| Filter | Widget | Default | Why this default |
| --- | --- | --- | --- |
| Countries | `st.radio` | All countries | The message is stated for all respondents |
| Organisation size | `st.multiselect`, placeholder "Empty selection = all sizes" | empty = all | No filter until the reader asks |
| Years of professional experience | `st.multiselect`, placeholder "Empty selection = all levels" | empty = all | Same |
| Compare with the 2025 survey | `st.toggle` | off | The comparison is an option, and the 2025 file is only read when asked |

Every widget carries `filters_version` in its key. **Reset filters** increments it in a callback and puts
Countries back to all countries, which brings back the default view of the message. The choice of Countries
is copied to `st.session_state.countries` so that it follows the reader from page to page; the other filters
belong to their page and come back to their default when the reader leaves it.

## 5. The indicators

- **Respondents in work** matching the filters: the base of everything else.
- **Use a coding assistant:** share who ticked "AI coding assistants or coding agents" among those who
  answered the AI tools question. This is the adoption claim of the message.
- **Daily, among users:** share with `AIFreq_1` = "Daily" among the respondents who use a coding assistant.
  The 58 users who skipped the frequency question count as not daily (75.0%; among the 10,041 who answered
  it is 75.5%). We keep the first because it is the figure of the framing, and say so in the help text.
- **Trust for important decisions:** share of "I trust it for many tasks, including important work
  decisions" among those who answered the trust question. This is the trust claim of the message.
- **Key figure:** four bars from adoption to trust (use any AI tool, use a coding assistant, trust when easy
  to verify, trust for important decisions). Only the last one, which carries the claim, is in the accent
  colour. The n of each bar is written beside it.
- **"Uses any AI tool":** anything but the only answer "I don’t use AI tools". The 50 respondents in work who
  ticked it together with a tool count as users: they named a tool.
- **Same population in both years.** Attitude and complex tasks were asked to AI users only in 2026, so the
  2025 side is limited to AI users too; a delta is shown only when both years have 100 respondents
  ([`HARMONISATION.md`](HARMONISATION.md)).
- **No target, no delta against an arbitrary value.** The only deltas are between 2026 and 2025, on
  harmonised questions ([`HARMONISATION.md`](HARMONISATION.md)).

## 6. Minimum number of respondents

**100 respondents who answered the question behind a figure.** For a share near 50% on n respondents the
margin is about 2 × √(0.5 × 0.5 / n): ±10 points at n = 100, ±14 at n = 50. Ten points is the widest margin we
accept when comparing groups. Below it, the page shows `st.warning` instead of the figure (the message tab
stops there, the two other tabs are already drawn), a metric shows "n/a", and a bar of the key figure is
hatched and labelled "too few respondents". France as a whole (535 and 412 respondents on the two
questions) passes; France combined with a size or an experience band often does not. The minimum is applied
to the question of each figure, not to the size of the selection: 661 respondents in work can mean only 412
who answered the trust question.

## 7. The rule of the title

The title only claims what the current selection supports (`dashboard.claim_holds`):

- **Default view:** the message, as written in section 1.
- **Another selection where the claim holds** (a majority use a coding assistant, a majority of them daily,
  and trust for important decisions is at most half of trust when the output is easy to verify, each on at
  least 100 respondents): the same sentence with its own figures, "In this selection, X% of respondents use
  an AI coding assistant, Y% of them every day; only Z% trust AI output for important work decisions".
- **Another selection where it does not hold:** a descriptive title with no claim, "AI coding assistants at
  work: adoption and trust in this selection".
- **Fewer than 100 respondents answered the AI tools question:** "too few respondents in this selection".

The figure title follows the same rule. The caption under the title and under each figure states who, which
year, how many respondents, and that they are volunteers of an online survey.
