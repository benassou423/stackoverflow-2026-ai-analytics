# Technical architecture

Step 3 of the project. The five axis pages and their modules are **planned, not built yet**: they are marked
"planned" below, and only the dashboard exists today. One rule organises everything: **no Streamlit in the logic, no analysis in the
interface.** The package `logic/` decides what is true (who counts, how a share is computed); `app.py`,
`views/` and `ui.py` decide what is shown. Every function of `logic/` can be called from a terminal,
without starting the app.

## Files

```
app.py                         entry point: page configuration and menu of the pages
views/
  dashboard.py                 main dashboard (the page the app opens on)
  adoption.py                  axis 1, planned
  trust.py                     axis 2, planned
  tools.py                     axis 3, planned
  use_cases.py                 axis 4, planned
  governance.py                axis 5, planned
ui.py                          Streamlit helpers shared by the pages
logic/                         the analysis, no Streamlit inside
  data.py                      files, download, population, derived columns
  harmonise.py                 2025 answers brought to the 2026 form
  common.py                    filters and share computations shared by every page
  dashboard.py                 indicators of the main dashboard
  adoption.py, trust.py, tools.py, usecases.py, governance.py    one module per axis, planned
get_data.py                    downloads the survey files into data/
checks/                        assert-based checks of the logic, run in a terminal
notebooks/                     exploration of the 2026 file, comparison with 2025
docs/                          framing, architecture, harmonisation, decisions (docs/axes/: planned)
data/                          the survey files, downloaded, never committed
```

## Features, and where they live

| Feature | Interface | Logic |
| --- | --- | --- |
| Download the data | `get_data.py`; `ui.get_respondents` when a file is missing | `data.download_data`, `data.missing_files` |
| Build the population (respondents in work) | `ui.get_respondents` | `data.load_respondents`, `data.population_funnel` |
| Bring 2025 to the 2026 form | | `harmonise.harmonise_2025`; `harmonise.COMPARISONS` is the table of rules shown in the Compare tab |
| Menu of the pages | `app.py` (`st.navigation`) | |
| Shared filter Countries, reset button | `ui.shared_filters`, `ui.reset_button` | `common.filter_respondents` (also filters on `roles`, 2026 only, for the axes) |
| Population shown under every figure | `ui.population_caption` | the `n` returned by every share function |
| Minimum number of respondents | `ui.require_minimum` | `common.MIN_RESPONDENTS` |
| A share as text, "n/a" when not computable or under the minimum | `ui.percent` | |
| A change against 2025 as text, nothing when a year is under the minimum | `ui.points_vs_2025` | |
| The one chart of the app: horizontal bars of shares, with the n of each bar | `ui.share_bars` | |
| Shares of a single-answer question | | `common.single_choice_shares` |
| Shares of a multiple-answer question | | `common.multi_choice_shares`, `common.selected` |
| A share by group | | `common.share_by_group` |
| Main dashboard: indicators, key figure, 2025 comparison | `views/dashboard.py` | `dashboard.compute_kpis`, `dashboard.adoption_trust_gap`, `dashboard.compare_years` |
| Title and figure title that only claim what the selection supports | `views/dashboard.py` | `dashboard.claim_holds` (rule: [`DECISIONS.md`](DECISIONS.md) section 7), `dashboard.KEY_BAR` (the bar in the accent colour) |
| Axis 1 Adoption (planned) | `views/adoption.py` | `adoption.py` |
| Axis 2 Trust (planned) | `views/trust.py` | `trust.py` |
| Axis 3 Tools (planned) | `views/tools.py` | `tools.py` |
| Axis 4 Use cases (planned) | `views/use_cases.py` | `usecases.py` |
| Axis 5 Risks and governance (planned) | `views/governance.py` | `governance.py` |

The pages are Streamlit pages declared in `app.py` with `st.navigation`: the dashboard first, then
the axes whose file exists (`app.py` adds an axis to the menu only when its view is in the repository).
The target is six pages. An axis is two files of its own (one view, one logic module), which is what lets
each axis live on its own branch and be merged without touching the others.

## The flow of the data

```
Stack Overflow archive (GitHub, Git LFS)
        |  get_data.py  ->  data.download_data()            once, 122 MB + 141 MB
        |  (ui.get_respondents does the same when a file is missing)
        v
data/survey_2026.csv            data/survey_2025.csv
        |                               |
        |  data.load_respondents(2026)  |  data.load_respondents(2025)
        |   - reads only the columns    |   - reads only the compared columns
        |     the app uses              |   - harmonise.harmonise_2025()
        |   - keeps respondents in work |   - keeps respondents in work
        |   - adds derived columns      |   - adds the same derived columns
        v                               v
   population 2026                 population 2025        one row per respondent
        |                               |
        |  common.filter_respondents(population, countries, + the filters of the page)
        v
   selection                                              a subset, never a modified table
        |
        |  dashboard.* or <axis>.*  ->  tables of shares, each with its n
        v
   views/*.py  ->  st.metric, st.pyplot, native charts, st.dataframe, captions
```

Derived columns added by `data.load_respondents`, the same for both years:

| Column | Built from | Values |
| --- | --- | --- |
| `year` | the file | 2026 or 2025 |
| `in_france` | `Country` | true or false (false when the country is missing) |
| `experience_band` | `WorkExp` | "Under 5 years", "5 to 9 years", "10 to 19 years", "20 years or more" |
| `org_size_group` | `OrgSize` | "Fewer than 20", "20 to 499", "500 to 4,999", "5,000 or more" |
| `uses_ai` | `AISelect` | true, false, or missing when the question was not answered |

## What is cached

| What | How | Why |
| --- | --- | --- |
| `ui.get_respondents(year)` | `@st.cache_data` | Reading and preparing a 122 MB file takes about a second; the result is a value computed from a file, public data, the same for every reader. When a survey file is missing, it first downloads the four files (`data.download_data`), so a deployed copy works with an empty `data/` folder; concurrent readers wait for the first download |
| `ui.get_funnel(year)` | `@st.cache_data` | Never depends on the filters |
| Filtering and shares | not cached | A few milliseconds on 25,000 rows, and thousands of possible combinations of filters would each keep a copy in memory |

`@st.cache_resource` is not used: the app holds no connection and no model. After a change in `logic/`,
the cache is cleared with **C** in the page, because Streamlit does not watch the modules called by a
cached function.

## What is kept in the session data

| Key of `st.session_state` | Role |
| --- | --- |
| `filters_version` | Counter carried in the key of every widget. The reset button increments it in its callback: the widgets get new keys and come back to their default values |
| `countries` | The shared choice "All countries" or "France". Streamlit forgets the widgets of a page when the reader opens another one, so the choice is copied here and given back as the default value on the next page |

Nothing else survives a rerun: the selection and every table are recomputed from the cached population.
The filters that belong to one axis come back to their default values when the reader leaves the page.

## Working as a group

- The common core is built on `main`: data, population, harmonisation, shared logic, `ui.py`, main
  dashboard.
- Planned: each axis is built on its branch (`axis/adoption`, `axis/trust`, `axis/tools`, `axis/use-cases`,
  `axis/governance`, not created yet) and merged into `main` with a merge commit. An axis adds its view, its
  logic module, its check and its notes in `docs/axes/` (not created yet); it does not edit the files of the
  core.
