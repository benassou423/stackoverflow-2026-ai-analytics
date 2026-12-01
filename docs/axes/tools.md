# Axis 3: Tools

Owner: Alexandre Ouillon. Page `views/tools.py`, logic `logic/tools.py`, checks `checks/check_tools.py`.
Source: Stack Overflow Developer Survey 2026, respondents in work (2025 for the comparison of model vendors).

## The reader's question

Which coding assistants and which model vendors should be shortlisted? The head of engineering needs to know
which tools respondents already use, which they want to use next, and which keep their users.

## The finding

> **Claude Code is the coding assistant respondents most want to use next, far ahead of GitHub Copilot, the
> other tool most of them already use.**

This is the title on the default view (all countries, coding assistants, all organisation sizes). On another
selection the page writes "In this selection, X is the coding assistant respondents most want to use next (a%),
ahead of Y (b%)" when the claim holds, a descriptive title when it does not, and "too few respondents" under 100.
The claim holds (`tools.claim_holds`) when the most wanted tool is wanted by at least 1.5 times as many
respondents as the second most wanted.

Coding assistants, among the respondents in work who answered the question (n = 10,408):

| Tool | Used in the past year | Want to use next | Users who want to keep it |
| --- | --- | --- | --- |
| Claude Code | 68.3% (7,110) | 42.1% (4,384) | 46.7% (3,322 of 7,110) |
| GitHub Copilot | 59.3% (6,167) | 19.2% (2,002) | 27.7% (1,708 of 6,167) |
| OpenAI Codex | 29.9% (3,107) | 17.0% (1,767) | 34.1% (1,061 of 3,107) |
| Cursor | 26.1% (2,713) | 11.2% (1,161) | 21.7% (589 of 2,713) |

Claude Code is wanted by 2.2 times as many respondents as GitHub Copilot. Open Code (13.2% used, 45% of its
1,370 users want to keep it) and Pi (4.2% used, 6.2% want it next, more than use it) are small and well liked.

**France** (n = 371): Claude Code 66.0% used and 42.6% wanted, GitHub Copilot 53.6% and 18.3%, Cursor 21.6% and
6.5%, OpenAI Codex 17.3% and 12.9%. The claim holds. 371 respondents are enough for the leading tools, not for the
shares of the smaller ones (only two tools have 100 users in France).

**Organisation size** (all countries): the want ranking does not change (Claude Code between 40.8% and 42.8%,
GitHub Copilot between 16.1% and 25.7%), but the use ranking does. In organisations of 5,000 or more (n = 2,113)
GitHub Copilot is the most used (67.7%, against 62.2% for Claude Code), and Claude Code the most wanted (42.6%,
against 25.7%). This is why the title says "most want to use next" and not "most used".

**Model vendors** (n = 10,008): Anthropic 76.8% used and 50.3% wanted, OpenAI 74.0% and 32.0%, Google AI 52.7% and
25.1%, Microsoft 27.3% and 9.8%. In France (n = 355): Anthropic 77.2% and 52.1%, OpenAI 69.9% and 25.9%, Google AI
38.3% and 21.1%, Mistral AI 30.1% used and 29.9% wanted (among the four vendors with 100 users in France, the
only one whose wanted share is as high as its used share). The vendor with the highest share of users who want to keep it, among those with 100 users, is Zhipu AI
(68.9% of 183), then Anthropic (60.9% of 7,689): a small vendor can lead by share, which is why the Explore title
says "share".

**Compare with 2025** (vendors, among the respondents who named at least one model they used: n = 9,820 in 2026,
14,172 in 2025): OpenAI 85.2% then 75.4%, Anthropic 44.7% then 78.3%, Google AI 41.5% then 53.7%, Meta AI 18.1%
then 5.6%, DeepSeek 25.1% then 17.5%. France (n = 351 and 505): Anthropic 42.6% then 78.1%, OpenAI 81.8% then
70.7%, Mistral AI 33.3% then 30.5%. Two changes are partly artefacts of the 2025 list and are never a headline:
Anthropic (the 2025 list names only Claude Sonnet) and Microsoft (5.1% then 27.9%: the 2025 list names only the
Phi-4 family).

## Who was asked, and the denominator of each share

Neither question is gated on the use of AI tools. They are matrices of several columns; a respondent answered the
question when at least one of its columns is filled (a column left empty by such a respondent means "none ticked":
98% to 99% of the respondents who ticked a tool used and nothing wanted went on to answer later questions).

| Question | Columns | Answered (at least one column) | Among them |
| --- | --- | --- | --- |
| Coding assistants and agents | `AICodeAgentHaveWorkedWith`, `AICodeAgentWantToUseNext6Months`, `AICodeAgentAdmired` | 10,408 of 24,866 | 9,901 use an AI tool, 458 say they use none, 49 skipped `AISelect` |
| Model vendors | `LLMHaveWorkedWith`, `LLMWantToWorkWith`, `LLMUsedInAgents`, `LLMAdmired` | 10,008 | 9,182 use an AI tool, 360 say they use none, 466 skipped `AISelect` |

The captions therefore say "respondents in work who answered the coding assistants and agents question", not
"who use a coding assistant". The denominators:

- **Used in the past year, want to use next:** the respondents who answered the question (n above), one who ticked
  nothing in a column counting as not using, or not wanting, the tool.
- **Users who want to keep the tool (Explore):** `Admired` among `HaveWorkedWith`, that is the tool's own users.
  `Admired` is exactly "used AND wanted" in the raw answers of both matrices (checked on all 24,866 respondents), so
  "kept users / users" is the share of a tool's users who also want to use it next. A tool with fewer than 100
  users is left out and counted in the caption.
- **Compare with 2025:** the respondents who named at least one model they used in the past year, in both years
  (docs/HARMONISATION.md, section 4).
- "Other, please specify" (vendors) is in n and is not a row: it is not a vendor to shortlist.

## Filters

All have an explicit default that shows the whole population, carry the version of the reset in their key, and are
applied to every view.

| Filter | Question it answers | Default |
| --- | --- | --- |
| Countries (shared) | "And in France?" | All countries |
| Family (coding assistants and agents, model vendors) | "Which tools, and which model behind them?" | Coding assistants and agents |
| Number of tools shown (slider, 3 to 20) | "How far down the list?" Only the key figure of the first tab | 10 |
| Organisation size | "And in companies of our size?" | empty = all sizes |

The experience filter of the other axes is not offered: the 2025 table of the comparison has none.

## Views

- **The finding.** Three metrics (respondents who answered, the most used tool, the most wanted tool), then the
  key figure: the most used tools with the share who used each in the past year (grey) next to the share who want
  it next (accent), a title that states the finding. A box gives the leaders for France.
  The tab stops the run below 100 respondents, after the others are drawn.
- **Explore.** For each tool with at least 100 users in the selection, a share sorted from the highest. The reader
  chooses what the tools are ranked by (selector "Rank the tools by", default "Users who want to keep it"): the share
  of its users who want to keep it, the share of respondents who used it in the past year, or the share who want to
  use it next. Tools under 100 users are counted in the caption, whatever the measure. The axis of the figure and
  the title say what the share is among (the tool's users for "keep", all the respondents who answered otherwise).
- **Compare with 2025** (toggle, off by default, model vendors only). The share of respondents who used each vendor
  present in both years, in 2025 and 2026, with the population rule above and the limits. The 2025 file is read
  only when the toggle is on. With the family coding assistants the tab explains why nothing is drawn.
- **Data.** The table behind each figure with its n; a share under 100 respondents is left blank, the counts stay.

## What is not shown, and why

- Coding assistants in 2025: the 2025 survey did not ask the same question (`AIAgentExternal`, agent users only).
- `LLMUsedInAgents` (which vendor runs inside agents): it counts for who answered the model vendors question, but
  no view of this axis asks it.
- Any share on fewer than 100 respondents: groups are left out, metrics show "n/a", the page stops.
- France by organisation size: the groups fall under 100 (France, fewer than 20 employees: 95 respondents).
- A share of all developers: the respondents are volunteers who answered an online survey; the page says
  "respondents".
- The change of a vendor between the years is not read as a trend among everyone who works in software, and the
  jumps of Anthropic and Microsoft are not a headline.

## What was checked

- `uv run python -m checks`: the core checks and 13 checks of this axis. The reference figures (counts of used,
  wanted and kept respondents of seven assistants and seven vendors for all countries, France and 5,000 or more
  employees; who answered each question; the comparison of eleven vendors for all countries, France and 5,000 or
  more) were counted from the raw CSV in a separate script that does not call the app code. They also check that
  `Admired` is used AND wanted, that tables add up, that an option is matched exactly ("Cursor" is not "Cursor
  Pro"), the rule of the claim, the 2025 population rule, and that an empty selection and one of 95 respondents do
  not fail.
- `streamlit.testing.v1.AppTest` (throwaway script): the default view (title, metrics, captions against the
  reference), Countries = France, each family, each ranking of the Explore tab, organisation size 5,000 or more, the slider at 3 and 20, a selection
  of 95 respondents (warning, no figure, no exception), the reset button, and the 2025 toggle (all countries, France,
  France with fewer than 20 employees, coding assistants).
- The real server: the three tabs looked at in a browser, no error or warning from the code in the log.
