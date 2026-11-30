# Axis 1: Adoption

Owner: Martin Cuziat. Page `views/adoption.py`, logic `logic/adoption.py`, checks `checks/check_adoption.py`.
Source: Stack Overflow Developer Survey 2026, respondents in work (2025 for the comparison).

## The reader's question

Who already uses AI tools at work, which kind, and how often? The head of engineering already knows from the
dashboard that most respondents use a coding assistant. This page goes deeper on the rest: the other kinds of
tools, the respondents who combine several, and who is ahead (role, experience, organisation size, age).

## The finding

> **Coding assistants and general-purpose chat tools are mainstream among respondents; AI agents and internal
> company tools are still used by a minority.**

This is the title on the default view. On another selection the page writes the same sentence with its own
figures ("In this selection, X% of respondents use a coding assistant and Y% a general-purpose chat tool, against
Z% for AI agents and W% for internal company tools") when the claim holds, a descriptive title when it does not, and
"too few respondents" under 100. The claim holds (`adoption.claim_holds`) when both mainstream kinds (coding
assistants, chat tools) are used by at least half of the respondents and both other kinds by fewer than half.

Share of respondents using each kind, among those who answered the AI tools question (non-users included):

| Kind of tool (`AISelect`) | All countries (n = 14,159) | France (n = 535) |
| --- | --- | --- |
| AI coding assistants or coding agents | 71.3% (10,099) | 62.6% (335) |
| General-purpose AI chat tools | 64.2% (9,096) | 54.0% (289) |
| AI agents or automated workflows | 29.1% (4,121) | 19.1% (102) |
| Internal AI tools built by my company | 20.5% (2,905) | 16.6% (89) |
| **Use two or more kinds** | **59.1% (8,368)** | **48.8% (261)** |

France says the same thing: the claim holds with 535 respondents. Two or more kinds is a majority for all
countries but not for France, which is why it is a metric and not part of the title. Other figures the page shows,
all countries:

- Use of coding assistants by experience: 62.7% (n = 2,076) under 5 years, 71.3% (n = 2,622) 5 to 9 years,
  75.6% (n = 4,692) 10 to 19 years, 71.7% (n = 4,608) 20 years or more.
- Use of internal company tools by organisation size: 12.0% (n = 3,581) fewer than 20, 16.2% (n = 4,907) 20 to
  499, 23.9% (n = 2,565) 500 to 4,999, 36.5% (n = 2,812) 5,000 or more: the one kind where size makes a clear
  difference.
- By role (the twelve most frequent roles are drawn), coding assistants: 84.0% of AI/ML engineers (n = 231),
  81.0% of software or solutions architects (n = 1,187), 73.7% of the respondents whose role is full-stack developer (n = 4,356), 53.8% of
  those whose role is embedded developer (n = 483).
- How often each kind is used (among those who use it and answered): daily 75.5% (n = 10,041) for coding
  assistants, 66.4% (n = 9,052) for chat tools, 65.0% (n = 4,076) for agents, 48.2% (n = 2,869) for internal
  tools. In France: coding assistants 72.5% (n = 335), internal tools not shown (89 respondents, under the minimum of 100).
- Daily users of a coding assistant who answered the workday question (n = 7,532): 38.7% use AI tools four
  hours or more a day, 27.8% two to four hours, 23.1% one to two hours.
- 2025 against 2026, share using at least one AI tool, by experience: under 5 years 84.6% then 85.0%, 5 to 9
  years 82.8% then 87.0%, 10 to 19 years 80.5% then 88.2%, 20 years or more 74.7% then 86.4% (2026 n from 2,076
  to 4,692, 2025 n from 4,969 to 9,121). By organisation size, from fewer than 20 to 5,000 or more: 81.1% then
  84.5%, 81.6% then 87.8%, 79.5% then 88.5%, 78.4% then 87.9%. The rise is larger for the more experienced and
  for the larger organisations, with the wording limit below.

## Who was asked, and the denominator of each share

Cross-tabulated against `AISelect` and the frequency questions, among the 24,866 respondents in work:

| Question | Who was asked | Answered | Denominator of every share |
| --- | --- | --- | --- |
| `AISelect` | every respondent who reached it (10,707 stopped before) | 14,159, of whom 1,880 use no tool | those who answered, non-users included |
| `AIFreq_1` (coding assistants) | only those who ticked the kind: nobody else answered | 10,041 of 10,099 who ticked it (58 skipped) | those who ticked the kind and answered |
| `AIFreq_2` (chat tools) | same | 9,052 of 9,096 | same |
| `AIFreq_3` (agents) | same | 4,076 of 4,121 | same |
| `AIFreq_4` (internal tools) | same | 2,869 of 2,905 | same |
| `AIDaily` (how much of the workday) | only those who use at least one kind every day, whatever the kind | 9,420 (61 who use one daily skipped it) | the daily users of the chosen kind who answered |

`AIDaily` covers all the kinds of tools together, not one kind: for the workday figure the page counts the daily
users of the chosen kind and says that the answer is about all AI tools. `AIFreq_*` matrix columns are counted
by respondent: a respondent who answered at least one column is a respondent of that kind.

The captions name these populations: "respondents in work, who answered the AI tools question", "who use <kind>
and answered how often", "who use <kind> every day and answered how much of the workday", and for a figure by
group "and gave their <dimension>", because a respondent without a group is not counted.

## Filters

All have an explicit default that shows the whole population, carry the version of the reset in their key, and
are applied to every view (the kind of tool is not a filter of the population: it chooses what Explore and the
highlight look at).

| Filter | Question it answers | Default |
| --- | --- | --- |
| Countries (shared) | "And in France?" | All countries |
| Kind of AI tool (one of the four) | "And for agents? for our internal tools?" | AI coding assistants or coding agents |
| Role (the 27 roles with at least 100 respondents who answered `AISelect`) | "And for our architects, our managers?" | empty = all roles |
| Years of professional experience | "And our senior engineers?" | empty = all levels |

## Views

- **The finding.** Three metrics (two or more kinds, chat tools, agents), then the share using each kind as
  horizontal bars with the kind chosen in the sidebar in the accent colour. A box gives the France figures that
  are not on the dashboard. The tab stops the run below 100 respondents, after the others are drawn.
- **Explore.** The share using the chosen kind by role, experience, organisation size or age (groups under 100
  respondents are left out and named in the caption with their n; for roles only the twelve most frequent are drawn
  and the caption says how many others are in the Data tab). Then how often the chosen kind is used, and for its
  daily users how much of the workday.
- **Compare with 2025** (toggle, off by default). The share using at least one AI tool in 2025 and 2026 by
  experience and by organisation size, two bar charts side by side with the n of each year, the change in points
  for the groups with at least 100 respondents in both years, and the wording limit of `HARMONISATION.md`. The 2025
  table has no role: when a role is chosen the page says so and draws nothing.
- **Data.** The table behind every figure with its n, the groups under the minimum included without a share.

## What is not shown, and why

- The kinds of tools and their frequencies in 2025: the 2025 survey asks one global question
  (`docs/HARMONISATION.md`), so only `uses_ai` is compared.
- Any share on fewer than 100 respondents: groups are left out (Explore) or hatched (comparison), the page shows a warning and stops
  (the metrics and the finding figure are not drawn).
- Age under 18 (47 respondents) and "Prefer not to say" (73): the first is under the minimum, the second is not an age.
- The 15 other roles with enough respondents, beyond the twelve most frequent, in the Explore figure: they stay in the Data tab.
- France by role, age or organisation size: most groups fall under 100 respondents.
- A share of all developers: the respondents are volunteers who answered an online survey, and the page says
  "respondents".
- The rise since 2025 is not read as a trend among everyone who works in software: the 2025 question was about the
  development process, the 2026 one about the role at work, and the volunteers differ.

## What was checked

- `uv run python -m checks`: the core checks and the 10 checks of this axis. The reference figures (kinds for all
  countries, France and France with 20 years or more; each kind by experience, size, age and role; the four
  frequencies, the workday of daily users for two kinds and for France; the 2025 and 2026 counts by experience
  and by organisation size, for all countries and for France) were counted from the raw CSV in a separate script
  that does not call the app code. They also check who was asked each question, that tables add up, that the role
  filter behaves like a filter (empty keeps all, subset, two choices add up, exact match), that an option is matched
  exactly, the rule of the claim, and that an empty selection and a selection of 30 respondents do not fail.
- `streamlit.testing.v1.AppTest` (throwaway script): the default view (title, metrics and captions equal to the
  reference), Countries = France, each own filter, a role and experience combination, France with one role and
  one experience band (fewer than 100 respondents: warning, no exception), the reset button, the 2025 toggle with
  and without a role.
- The real server, page `/adoption`: every tab looked at in a browser, no error or warning in the log.
