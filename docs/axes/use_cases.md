# Axis 4: Use cases

Owner: Matisse Garlot. Page `views/use_cases.py`, logic `logic/usecases.py`, checks `checks/check_usecases.py`.
Source: Stack Overflow Developer Survey 2026, respondents in work.

## The reader's question

For which tasks does AI help, and where do respondents refuse it? The head of engineering rolling out coding
assistants needs to know where the tools will be picked up on their own, and where an adoption plan would push
against a refusal.

## The finding

> **AI is used first to write, debug and test code; communication and production operations are where
> respondents rule it out.**

This is the title on the default view. On another selection the page writes the same sentence with its own
figures ("In this selection, AI is used first for code (X% for "<task>"); Y% rule it out for "<task>", against Z%
who use it") when the claim holds, a descriptive title when it does not, and "too few respondents" under 100.
The claim holds (`usecases.claim_holds`) when at least 100 respondents answered the task question and each of
the 19 tasks was placed by at least 100 respondents (otherwise the tasks are not ranked at all: ranking the few
tasks above the minimum would present them as the most used or ruled out of all), the three most used tasks are all code tasks (code in a familiar or unfamiliar area, debugging and refactoring, tests),
and the two most ruled-out tasks are emails and messages and production operations, each with more respondents
who do not plan to use AI for it than respondents who use it.

Among respondents in work who use an AI tool and answered the task question (all countries n = 10,711,
France n = 359), each share among the respondents who placed that task in the question:

| Task | Currently use AI, all countries | Do not plan to, all countries | Currently use AI, France | Do not plan to, France |
| --- | --- | --- | --- | --- |
| Code, familiar area | **71.6%** (n = 10,415) | 8.1% | **70.9%** (n = 354) | 14.1% |
| Debugging, refactoring | **65.0%** (n = 10,338) | 8.6% | **65.5%** (n = 354) | 13.6% |
| Tests | **60.4%** (n = 10,244) | 8.0% | **61.3%** (n = 354) | 11.9% |
| Emails, messages | 23.2% (n = 9,915) | **47.1%** | 20.3% (n = 340) | **52.9%** |
| Production operations | 19.7% (n = 9,819) | **37.4%** | 14.2% (n = 337) | **38.6%** |

On 5 of the 19 tasks, more respondents rule AI out than use it: emails and messages, production operations,
tickets and plans (31.5% against 28.7%), development and test environments (29.4% against 28.1%) and
multimedia content (23.7% against 17.1%). France says the same thing, with the same five tasks: its 359
respondents support the ranking of tasks, but France combined with a role or an experience band mostly falls
under 100 (for example France and engineering managers: 9; France and 20 years or more: 102 respondents, but
only 3 tasks placed by 100, so the page ranks no task).

A limit to say at the defence: "test" is the narrowest part of the claim. Tests (60.4%, n = 10,244) are third
ahead of simple technical questions (59.6%, n = 10,160) by 0.75 points; among respondents with under 5 years or
with 20 years or more the order flips, and the page then gives a descriptive title. The code tasks and the
refusal of emails and production are not close calls.

The usefulness question tells the same story by activity. Share who found AI useful or very useful, among
those for whom the activity applies:

| Activity | All countries | France |
| --- | --- | --- |
| Design | 59.7% (n = 8,827) | 57.0% (n = 272) |
| Implementation | 79.1% (n = 10,352) | 77.7% (n = 350) |
| Review | 72.3% (n = 9,658) | 70.7% (n = 311) |
| Debugging/refactoring | 77.4% (n = 10,221) | 77.5% (n = 342) |
| Documentation | 73.5% (n = 9,665) | 75.8% (n = 314) |
| Architecture exploration | 68.2% (n = 9,367) | 69.4% (n = 307) |
| Communication | 42.5% (n = 8,677) | 39.7% (n = 262) |

Satisfaction "greatly" or "somewhat improved", all countries: debugging/refactoring 66.6% (n = 10,209),
documentation 61.5% (n = 10,154), implementation 60.3% (n = 10,254, but also the most "decreased", 20.2%),
communication 32.2% (n = 10,064). The page shows these as distributions, not as a separate claim.

## The outlook: where respondents expect to use AI more

The "expect to use AI more" column of the task matrix says where the use is heading, and it does not follow
today's ranking. Share of the respondents who placed the task, all countries:

| Task | Expect to use AI more | Expect to use it less | Currently use AI |
| --- | --- | --- | --- |
| Security issues | **39.0%** (n = 10,021) | 5.9% | 35.5% |
| Data, logs, metrics | **38.5%** (n = 9,984) | 5.4% | 42.4% |
| Internal knowledge search | **37.1%** (n = 10,034) | 5.4% | 50.2% |
| Code, familiar area | 31.4% (n = 10,415) | 6.8% | 71.6% |
| Emails, messages | 21.2% (n = 9,915) | 7.9% | 23.2% |

Security issues come first in France too (42.2%, n = 339). "Expect less" stays between 4.5% and 10.8% for every
task. For the sponsor, the next wave after code generation is security, data and internal knowledge: on security
issues, more respondents expect to use AI more than use it today. The outlook is descriptive: the page names its first task only
when all 19 tasks have at least 100 respondents (`usecases.outlook`), the rule of the ranking of the finding.
Exploration: `notebooks/04_explore_use_cases.ipynb`, section 7.

## Who was asked, and the denominator of each share

Cross-tabulated against `AISelect` (12,279 respondents in work use at least one AI tool, 1,880 answered that
they use none, 10,707 did not answer it):

| Question | Who was asked | Answered | Denominator of every share |
| --- | --- | --- | --- |
| Task matrix `AIWorkCurrentlyUse`, `AIWorkExpectMore`, `AIWorkExpectLess`, `AIWorkDoNotPlanToUse`, `AIWorkNotInWorkflow` | respondents who use an AI tool: none of the non-users and none of those who skipped `AISelect` answered | 10,711 with at least one of the five columns filled | for a task: the respondents who placed that task in at least one column (9,815 to 10,415) |
| `AIImpact_1` to `_7` (usefulness) | same | 10,833 for at least one activity; 10,612 to 10,726 per activity | the distribution: all who answered for the activity, "Not applicable" included; the useful share: those for whom it applies ("Not applicable" left out, 8,677 to 10,352) |
| `AISat_1` to `_7` (satisfaction) | same; not gated by the usefulness answer (most "Not applicable" respondents also answered it) | 10,064 to 10,254 per activity | all who answered for the activity |

Decisions on the denominators:

- **A task can be in several columns for one respondent.** 26,969 placements repeat a task already placed by
  the same respondent, mostly "currently use" and "expect to use more" (3,314 respondents). The five shares of a
  task therefore add up to more than 100%, and no share is computed as "the rest".
- **The denominator of a task is the respondents who placed that task**, not all 10,711 who answered the
  matrix: 16% of them did not place every one of the 19 tasks, and counting a task left blank as "not used"
  would lower the last tasks of the list. The n of each task is in the Data tab and its range in the caption.
- **"This is not part of my workflow" stays in the denominator** of a task: these respondents answered for
  the task. The Data tab gives its share.
- **"Not applicable" is left out of the useful share** (the respondent does not do the activity) but shown as
  the last bar of the usefulness distribution, so the reader sees how many it concerns.

The captions therefore say "respondents in work who use an AI tool, who answered the task question" (or the
usefulness or satisfaction question for the activity).

## Filters

All have an explicit default that shows the whole population, carry the version of the reset in their key,
and are applied to every view.

| Filter | Question it answers | Default |
| --- | --- | --- |
| Countries (shared) | "And in France?" | All countries |
| Role (`Role`): the 33 roles held by at least 100 respondents in work | "And for our back-end developers, our managers?" | empty = all roles |
| Years of professional experience | "And our senior engineers?" | empty = all levels |
| Number of tasks shown (4 to 19) | "Show me more of the list" | 10 |

The number of tasks takes the tasks in turn from the most used and the most ruled out (so the default shows
the five most used and the five most ruled out), then sorts them by current use. Sorting by current use alone
and keeping the first ten would hide every task the finding is about. The tasks named by the figure title are
drawn from five tasks on; below that, the figure gets a descriptive title.

## Views

- **The finding.** Three metrics (the most used task and its share, the most ruled-out task and its share,
  the number of tasks ruled out more than used), then the key figure: for each task shown, the share who
  currently use AI for it (grey) next to the share who do not plan to (accent colour), sorted by current use.
  A task under 100 respondents is hatched. A box gives the same figures for France. The tab stops the run below
  100 respondents, after the others are drawn.
- **Explore.** The reader chooses one of the seven activities (default Design): the distribution of the
  usefulness answers and of the satisfaction answers, each with its n, then the useful share for the seven
  activities side by side, the chosen one in the accent colour. An activity under 100 respondents is not drawn.
  Then the outlook: the tasks most often in "expect to use AI more" (accent colour) next to "expect to use it
  less" (grey), as many as the filter of tasks shown, the most expected first. A task under 100 respondents is
  hatched and comes last.
  Last, one task across groups: the reader chooses a task (default tests), an answer of the question (default
  "currently use AI for it") and the groups (years of experience or organisation size); one bar per group, each
  among the respondents of that group who placed the task, its n beside it (`usecases.task_by_group`). The other
  filters of the page still apply. It answers "and for our juniors?" or "and in companies of our size?" without
  a new filter: the use of AI for tests rises from 51.8% under 5 years (n = 1,383) to 64.1% at 10 to 19 years
  (n = 3,516), while the use for emails stays between 21.3% and 25.5%; the refusal of emails is 43.1% in
  organisations of fewer than 20 people (n = 2,361) and 49.7% from 20 to 499 (n = 3,524). Exploration:
  `notebooks/04_explore_use_cases.ipynb`, section 8.
- **Data.** The table behind every figure with its n: the 19 tasks (short label and survey wording, counts and
  the five shares), the two distributions of the chosen activity, and the useful share by activity. A share
  resting on fewer than 100 respondents is left blank as in the figures; the counts stay.

## What is not shown, and why

- **No comparison with 2025.** The 2025 survey asked about 13 other tasks over a horizon of three to five
  years, and had no usefulness or satisfaction question by activity (`docs/HARMONISATION.md`). The page says
  so in the About block and the Data tab.
- Any share on fewer than 100 respondents: tasks are hatched, activities are not drawn, metrics show "n/a",
  the page stops.
- The "expect more" and "expect less" columns in the key figure: they have their own figure, the outlook of the
  Explore tab, and their shares are in the Data tab. The key figure keeps the two answers that carry the question
  of the axis, use and refusal.
- A share of all developers: the respondents are volunteers who answered an online survey.
- Roles held by fewer than 100 respondents in work (for example database administrators, 84) are not offered.
  An offered role can still have fewer than 100 who answered the task question (system administrators: 233 in
  work, 97 answered): the page then warns and draws nothing.

## What was checked

- `uv run python -m checks`: the core checks and 14 checks of this axis. The reference figures (counts of three
  tasks in the five columns for all countries, France, back-end developers, 20 years or more, France and
  full-stack developers, back-end developers or engineering managers; the expect more and expect less counts of
  security issues, data and logs, and internal knowledge for all countries and France; tests and emails by
  experience and the refusal of emails by organisation size; usefulness counts of the seven activities
  for all countries and France; two distributions of usefulness and three of satisfaction; who was asked; the
  number of respondents with a task in two columns) were counted from the raw CSV in a separate script that
  does not call the app code. They also check that tables add up, that the role filter behaves like a filter
  (empty keeps all, subset, roles add up, exact match: "Developer" matches nobody), that a task is matched
  exactly ("Generating code" matches nobody), the rule of the claim, that no task is ranked when only a few
  tasks reach 100 respondents, the tasks shown, and that an empty selection and a selection of 30 respondents
  do not fail.
- An independent review recomputed every figure of the page from the raw CSV with its own code (default view,
  France, each filter, several combinations) and compared it with the page: all figures matched. It found two
  problems, both fixed: tasks were ranked among the few above the minimum on small selections, and the role
  filter counted respondents who answered the task question instead of respondents in work.
- `streamlit.testing.v1.AppTest` (throwaway script): the default view (title, metrics, captions equal to the
  reference), Countries = France, each role, two roles, an experience band, 4 and 19 tasks shown, another
  activity, France and full-stack developers (116 respondents), France and engineering managers (9: warning, no
  figure, no exception), the same with under 5 years (0), and the reset button.
- The real app (`uv run streamlit run app.py`), page Use cases: the three tabs read in a browser, no error or
  warning in the terminal.
