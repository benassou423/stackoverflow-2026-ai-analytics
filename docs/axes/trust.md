# Axis 2: Trust

Page `views/trust.py`, logic `logic/trust.py`, checks `checks/check_trust.py`. Source: Stack Overflow
Developer Survey 2026, respondents in work (2025 for the comparison).

## The reader's question

How far do respondents trust what the assistants produce? The head of engineering needs to know where the
review effort has to sit, and whether the answer changes with how often the tools are used, with experience
or with the size of the organisation.

## The finding

> **Trust in AI output stops where it can be verified: most respondents trust it at most for work they can
> easily check, very few for important decisions.**

This is the title on the default view. On another selection the page writes the same sentence with its own
figures ("In this selection, X% of respondents trust AI output at most for work they can easily verify; only
Y% trust it for important work decisions") when the claim holds, a descriptive title when it does not, and
"too few respondents" under 100. The claim holds (`trust.claim_holds`) when at least half of the
respondents are on the first three rungs of the ladder and at most 10% on the top rung.

The trust ladder, among respondents in work who use an AI tool and answered the trust question:

| Rung (AITrust) | All countries (n = 12,099) | France (n = 412) |
| --- | --- | --- |
| I do not trust it for most work tasks | 12.2% (1,480) | 16.7% (69) |
| I trust it for low-risk work tasks only | 15.5% (1,872) | 13.8% (57) |
| I trust it when I can easily verify the output | 48.6% (5,881) | 48.5% (200) |
| I trust it for many tasks, but not important work decisions | 16.6% (2,004) | 14.8% (61) |
| I trust it for many tasks, including important work decisions | 6.8% (822) | 5.6% (23) |
| Not sure / I do not use AI tools (apart) | 0.3% (40) | 0.5% (2) |
| **First three rungs** | **76.3%** | **79.1%** |
| **Two top rungs** | **23.4%** | **20.4%** |

France says the same thing: 412 respondents are enough for the ladder as a whole, not for most groups (see
below). Other figures the page shows, all countries and France:

- Favourable attitude: 63.5% (n = 12,186) and 56.0% (n = 416).
- Handles complex tasks well or good: 56.0% (n = 12,120) and 54.4% (n = 412).
- Trusts output for many tasks, by frequency of use (all countries): daily 31.5% (n = 7,490), weekly 11.0%
  (n = 1,927), monthly or infrequent 6.4% (n = 512). Even daily users are 68.4% on the first three rungs:
  frequency of use is the strongest dividing line, and it does not remove the need to verify.
- By experience, from under 5 years to 20 years or more: 20.4%, 22.8%, 23.7%, 24.4% (n from 1,722 to 4,081).
  By organisation size: 25.8% (fewer than 20), 23.6%, 21.8%, 22.1% (5,000 or more). These gaps are small.
- Reasons to avoid AI (n = 12,388, users and non-users): 44.2% do not avoid it; the first reason is losing job
  skills or training an AI to replace you (15.8%), then moral or ethical concerns (13.9%), privacy or security
  (13.2%) and environmental concerns (8.1%). In France (n = 483): 26.1% do not avoid it, 20.9% name job
  skills, 19.0% the environment, 18.2% moral or ethical concerns.
- 2025 against 2026, among AI users in both years: favourable attitude 73.5% (n = 22,716) then 63.5%
  (n = 12,186), complex tasks well or good 35.8% (n = 22,630) then 56.0% (n = 12,120). France: favourable
  70.5% (n = 825) then 56.0% (n = 416), complex tasks 31.1% (n = 824) then 54.4% (n = 412).

## Who was asked, and the denominator of each share

Cross-tabulated against `AISelect` (12,279 respondents in work use at least one AI tool, 1,880 answered that
they use none, 10,707 did not answer it):

| Question | Who was asked | Answered | Denominator of every share |
| --- | --- | --- | --- |
| `AITrust` | respondents who use an AI tool: none of the 1,880 non-users and none of the 10,707 who skipped `AISelect` answered | 12,099 of 12,279 users (98.5%) | those who answered, "Not sure / I do not use AI tools" included (40 respondents) |
| `AISentiment` | same | 12,186 (99.2%) | those who answered |
| `AIComplex` | same | 12,120 (98.7%) | those who answered; "I don't use AI tools for complex tasks / I don't know" stays in |
| `AIAvoid` | everyone who reached it: 10,581 users, 1,752 non-users, 55 who skipped `AISelect` | 12,388 | those who answered, "I do not avoid using AI at work or school" included |
| `AIFreq_1` (filter and dimension) | users of coding assistants only | 10,041 (the 58 coding assistant users who skipped it are in no frequency group) | the respondents with a frequency |

The captions therefore say "respondents in work who use an AI tool, who answered the trust question". The
reasons to avoid AI are the only figure about users and non-users together, and its caption says so. Not every
user is a coding assistant user (2,146 of the 12,099 who answered the trust question are not), which is why
the population is "an AI tool" and not "a coding assistant" unless the frequency filter is used or the
Explore figure is by frequency of use (`AIFreq_1` was asked to coding assistant users only: its caption says so).

## Filters

All have an explicit default that shows the whole population, carry the version of the reset in their key,
and are applied to every view.

| Filter | Question it answers | Default |
| --- | --- | --- |
| Countries (shared) | "And in France?" | All countries |
| How often a coding assistant is used (`AIFreq_1`: Daily, Weekly, Monthly or Infrequent) | "Do the people who use it every day trust it more?" | empty = all. A choice keeps only coding assistant users who answered the frequency question, and the caption says it |
| Years of professional experience | "And our senior engineers?" | empty = all levels |
| Organisation size | "And in companies of our size?" | empty = all sizes |

## Views

- **The finding.** Three metrics (respondents who answered, trust at most for easy-to-verify work, trust for many
  tasks), then the trust ladder as horizontal bars with the top rung in the accent colour and the message as
  figure title; "not sure" is the last bar, apart. A box gives the same figures for France.
  The tab stops the run below 100 respondents, after the others are drawn.
- **Explore.** One indicator (trusts output for many tasks, favourable attitude, handles complex tasks well or
  good) by one dimension (frequency of use, experience, organisation size). A group under 100 respondents is
  not drawn and the caption names it with its n. Then the reasons to avoid AI at work.
- **Compare with 2025** (toggle, off by default). Favourable attitude and complex tasks in 2025 and 2026, among AI
  users in both years as `HARMONISATION.md` requires, with the n of each year, the six levels of the attitude
  in both years (shown, not compared one by one: the caption says that the 2025 "Favorable" is a stronger word than
  the 2026 "Somewhat favorable"), and the limits. A fixed note says that `AITrust` cannot be compared with `AIAcc`: the 2026
  question asks in which situations the output is trusted, the 2025 one how much its accuracy is trusted,
  with different answers, so there is no honest mapping. The 2025 table has no frequency of use: when that filter
  is active, the page says so and draws nothing.
- **Data.** The table behind every figure with its n: the ladder, the indicator by group (with the groups
  that are not drawn), the reasons, and the 2025 comparison when it is on. A share resting on fewer than 100
  respondents is left blank in these tables as in the figures; the counts stay.

## What is not shown, and why

- The trust ladder in 2025: `AIAcc` is another question.
- Any share on fewer than 100 respondents: groups are left out (explore), metrics show "n/a", the page stops.
- France by frequency, experience or size: the groups mostly fall under 100 (for example France and weekly
  users: 69).
- A share of all developers: the respondents are volunteers who answered an online survey, and the page says
  "respondents".
- The reason to avoid AI among those who avoid it: the page shows the seven answers among everyone who answered,
  so the 44.2% who do not avoid it stay visible.
- The change between years is not read as a trend among everyone who works in software: the wording of the
  attitude question and the volunteers differ between the two years.

## What was checked

- `uv run python -m checks`: the core checks and 13 checks of this axis. The reference figures (ladder counts
  for all countries, France, daily users, 20 years or more, 5 to 9 years, 5,000 or more; each indicator by group;
  the reasons; the six levels of the attitude in 2025 and 2026; the comparison for France and for 20 years or
  more) were counted from the raw CSV in a separate script that does not call the app code. They also check that
  tables add up, that the filter behaves like a filter (empty keeps all, subset, choices add up, exact match:
  "Monthly" does not match "Monthly or Infrequent"), the rule of the claim, and that an empty selection and a
  selection of 30 respondents do not fail.
- `streamlit.testing.v1.AppTest` (throwaway script): the default view (title, metrics and captions equal to the
  reference), Countries = France, each own filter, France with weekly users (69 respondents: warning, no figure,
  no exception), France with 9 respondents, the reset button, the nine combinations of indicator and
  dimension, and the 2025 toggle (all countries, France, with a frequency, with a tiny selection).
- The real server on the port given, page `/trust`: HTTP 200, no error or warning in the log.
