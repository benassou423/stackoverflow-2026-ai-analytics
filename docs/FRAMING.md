# Framing

Step 2 of the project: sponsor, message of the main dashboard, five axes and their owners, mockup.
Everything here comes from the exploration notebooks in `notebooks/`.

## Theme and sponsor

- **Theme:** AI.
- **Sponsor:** an IT services company (ESN) of the French market that is equipping its developers with
  coding assistants.
- **Reader:** the head of engineering who signs the licences and must decide how the assistants are rolled
  out: which tools, for which tasks, with which rules.
- **Why an app and not a brief:** the same follow-up questions come back at every committee ("and in
  France?", "and for our senior developers?", "and in companies of our size?"). The app answers them
  inside a frame we designed.

## The message of the main dashboard

> **Coding assistants are already everyday tools, but trust stops where verification stops.**
> 71% of the respondents in work use an AI coding assistant at work, three quarters of them every day;
> only 7% trust AI output for important work decisions.

For the sponsor: buying licences is not the difficulty, the respondents already use the tools. The budget
to plan is the time to review and verify what the assistants produce.

Figures behind the message (Stack Overflow Developer Survey 2026, respondents in work):

| Indicator | All countries | France |
| --- | --- | --- |
| Use at least one AI tool at work | 86.7% (n = 14,159) | 77.9% (n = 535) |
| Use an AI coding assistant or coding agent at work | 71.3% (n = 14,159) | 62.6% (n = 535) |
| Use it daily, among those who use one and answered the frequency question | 75.5% (n = 10,041) | 72.5% (n = 335) |
| Trust AI output for many tasks, including important work decisions | 6.8% (n = 12,099) | 5.6% (n = 412) |
| Trust it when the output is easy to verify | 48.6% (n = 12,099) | 48.5% (n = 412) |

## Population

- **Who:** respondents of the survey who are **in work**: `Employment` is "Employed" or "Independent
  contractor, freelancer, or self-employed". The AI questions of 2026 are asked "in your role at work",
  and the sponsor is an employer: students, retired and unemployed respondents are out of scope.
- **Which year:** 2026 (24,866 respondents in work out of 30,903 answers). 2025 is used only for the
  optional comparisons (40,458 respondents in work out of 49,191).
- **How many:** each question was answered by a different number of respondents, because many stop
  before the end of the questionnaire. Every figure shows the number of respondents who answered **its**
  question, after the filters.
- **France:** 661 respondents in work in 2026. Enough for the main shares, too few for most breakdowns:
  the app says so instead of drawing them.

## Three rigour rules, applied on every screen

1. Every figure states its population: who, which year, how many respondents.
2. Every comparison between 2026 and 2025 relies on the harmonisation written in
   [`HARMONISATION.md`](HARMONISATION.md). A question that cannot be harmonised is not compared.
3. The respondents are volunteers who answered an online survey. The app writes "respondents", never
   "developers", and never presents a share as the share of all developers.

A share computed on fewer than **100 respondents** is not drawn: at n = 100 a share is known to about
±10 points (2 × √(0.5 × 0.5 / 100)), the widest margin we accept when comparing groups.

## The five axes and their owners

Each axis is one page of the app, built on its own branch, with its own filters and views.

| # | Axis | Branch | Owner | The reader's question | Survey questions used |
| --- | --- | --- | --- | --- | --- |
| 1 | Adoption | `axis/adoption` | Benjamin Assouline | Who already uses AI tools at work, which kind, how often? | `AISelect`, `AIFreq_1` to `AIFreq_4`, `AIDaily` |
| 2 | Trust | `axis/trust` | Benjamin Assouline | How far do respondents trust what the assistants produce? | `AITrust`, `AISentiment`, `AIComplex`, `AIAvoid` |
| 3 | Tools | `axis/tools` | Benjamin Assouline | Which assistants and model vendors should be shortlisted? | `AICodeAgent*`, `LLM*` |
| 4 | Use cases | `axis/use-cases` | Benjamin Assouline | For which tasks does AI help, and where is it refused? | `AIWork*`, `AIImpact_1` to `_7`, `AISat_1` to `_7` |
| 5 | Risks and governance | `axis/governance` | Benjamin Assouline | What goes wrong, how is output checked, how do organisations frame AI use? | `Disruption`, `AIWorkNext`, `AIUse`, `AITry`, `AIToken`, `AIAdopt` |

Filters and views of each axis:

| Axis | Own filters | Views |
| --- | --- | --- |
| Adoption | kind of AI tool, role, years of professional experience | share using each kind of tool; adoption by role, experience, organisation size or age; frequency of use; 2025 comparison (uses any AI tool) |
| Trust | how often the respondent uses a coding assistant, experience, organisation size | the trust ladder; attitude, trust and "handles complex tasks" by group; reasons to avoid AI; 2025 comparison (attitude, complex tasks) |
| Tools | family (coding assistants or model vendors), number of tools shown, organisation size | used this year against wanted next; share of users who want to keep the tool; 2025 comparison (model vendors) |
| Use cases | role, experience, tasks shown | current use against "do not plan to use" by task; usefulness and satisfaction by activity |
| Risks and governance | organisation size, AI policy of the organisation, experience | AI mistakes that cost the most time; checks made before using an AI answer, by policy; policy by organisation size; adoption criteria |

Every page also carries the shared filter **Countries** (all countries or France), kept when the reader
changes page.

## Mockup

Main dashboard (`views/dashboard.py`):

```
+----------------------+-------------------------------------------------------------------+
| SIDEBAR              |  TITLE = the message (adapts to the selection)                    |
|                      |  caption: who · year · n · source · volunteers of an online survey|
| Filters              |-------------------------------------------------------------------|
|  Countries           |  [ The message ] [ Compare with 2025 ] [ Population and method ]  |
|   (o) All countries  |                                                                   |
|   ( ) France         |  +-----------+ +-----------+ +-----------+ +-----------+          |
|  Organisation size   |  | Respond.  | | Use a     | | Daily,    | | Trust for |          |
|   [ All sizes     v] |  | in work   | | coding    | | among     | | important |          |
|  Experience          |  |           | | assistant | | users     | | decisions |          |
|   [ All levels    v] |  +-----------+ +-----------+ +-----------+ +-----------+          |
|  [ Reset filters ]   |                                                                   |
|                      |  KEY FIGURE: from adoption to trust (horizontal bars)             |
| About                |   Use any AI tool          ##########################  87%        |
|  sponsor, source,    |   Use a coding assistant   #####################       71%        |
|  volunteers caveat   |   Trust if easy to verify  ##############              49%        |
|                      |   Trust for important dec. ##  (accent colour)          7%        |
|                      |  caption: who · 2026 · n per bar                                  |
|                      |  info box: the same figures for France                            |
+----------------------+-------------------------------------------------------------------+
```

Axis page (`views/<axis>.py`), same frame for the five axes:

```
+----------------------+-------------------------------------------------------------------+
| SIDEBAR              |  TITLE = the finding of the axis (adapts to the selection)        |
| Filters              |  caption: who · year · n · source                                 |
|  Countries (shared)  |-------------------------------------------------------------------|
|  <own filter 1>      |  [ The finding ] [ Explore ] [ Compare with 2025* ] [ Data ]      |
|  <own filter 2>      |   indicators (st.metric)                                          |
|  <own filter 3>      |   key figure (matplotlib, accent colour on what carries the claim)|
|  [ Reset filters ]   |   caption: who · year · n                                         |
|                      |   Explore: one view driven by a choice of the reader              |
| About this axis      |   Data: the table behind every figure, with n                     |
+----------------------+-------------------------------------------------------------------+
* only where the question can be harmonised with 2025
```
