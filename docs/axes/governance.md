# Axis 5: Risks and governance

**Owner:** Lauris Pepin
**Branch:** `axis/governance`
**Files:** `logic/governance.py` (analysis), `views/governance.py` (page), `checks/check_governance.py` (checks), this note.

## The reader's question

What goes wrong with AI output, how is it checked before use, and how do organisations frame AI use?

## The finding

**Title of the default view:** "Plausible but wrong code is the AI mistake that costs the most time: 7 in 10 AI users name it".

- Population: **AI users in work who answered the AI mistakes question** (`Disruption`). Several answers, so the shares add up to more than 100%.
- All countries: **70.7%** (n = 9,759). Next: hard-to-review generated code 56.2%, missing context 50.9%, hallucinated package or config 45.3%.
- France: **68.1%** (n = 323). France has 661 respondents in work, but only 323 of them are AI users who answered this question. The claim holds on that n, so the title can state it.

Other figures of the page:

- What AI users do before using an AI answer (`AIWorkNext`, asked to AI users only, n = 11,163): run it locally 77.1%, compare with codebase context 65.7%, inspect tests or security implications 54.5%, read official docs 37.7%, **use as-is 9.1%**.
- AI policy by organisation size (respondents in work who answered the policy question and gave their size, n = 12,359): "Measured in performance" grows from 3.7% in organisations of fewer than 20 people (n = 3,150) to 18.8% in those of 5,000 or more (n = 2,531), and "Approved tools and guidance" from 10.2% to 35.0%. Larger organisations frame AI use more formally; this describes the respondents, not a cause.
- Use as-is by AI policy: from 7.9% (optional, left to individuals, n = 3,062) to 13.5% (measured in performance, n = 1,229). Organisations that measure AI use in performance have the highest share of use-as-is of the seven policies (the others range from 7.9% to 10.3%); this is a difference in the data, not a cause.

## Who was asked each question

| Question | Who was asked (from the data) | Answered, all in work | Denominator used |
| --- | --- | --- | --- |
| `Disruption` | All respondents in work; 9,759 AI users and 1,130 non-users answered | 11,286 | AI users who answered: 9,759 |
| `AIWorkNext` | AI users only: no non-user answered it | 11,163 | AI users who answered: 11,163 |
| `AIUse` | All respondents in work (1,836 non-users among the answers) | 12,620 | Those who answered, and those who gave their organisation size: 12,359 |
| `AIAdopt` | All respondents in work (1,474 non-users among the answers) | 11,344 | Those who answered: 11,344 |
| `AIToken` | All respondents in work (1,606 non-users among the answers) | 11,351 | Those who answered: 11,351 |
| `AITry` | Not used on this page | 12,496 | Not used |

Decision on `Disruption`: the claim is computed on AI users only, as chosen by the group. It matches the rest of the app, and it avoids counting non-users' guesses about AI mistakes. The all-respondents figure is 70.4% (n = 11,286), close to the same answer.

`AIWorkNext` also has the answer "I do not use AI tools.": 154 AI users ticked it (1.4%). It is kept as an answer and counted in the shares.

## Filters

All filters have an explicit default that shows the whole population; each has the version in its key, and the reset button brings every one back.

| Filter | Question it applies to | Default | Why |
| --- | --- | --- | --- |
| Countries (shared) | all | All countries | Shared with every page |
| Organisation size | `OrgSize`, four groups | Empty = all sizes | Tests whether the picture differs for small and large employers |
| Years of professional experience | `WorkExp`, four bands | Empty = all levels | Same bands as the other pages, so the reader can see whether the picture changes with experience |
| AI policy of the organisation | `AIUse`, short labels | Empty = all policies | Tests how the policy relates to checks and to the claim |

## Views

- **The finding:** three metrics (plausible but wrong code, run locally, use as-is) and the key figure: AI mistakes that cost the most time, most cited first, with the top one in the accent colour. On all countries, a box gives the same two findings for France, with their n, when at least 100 respondents in France answered.
- **Explore:** the checks before using an AI answer; one check (chosen by the reader, default "Use as-is") compared across AI policies or organisation sizes; how organisations frame AI use by organisation size, as one matrix (a row per policy, a column per size, the n of each size in its header); the criteria to adopt a tool; what organisations did about usage and spending.
- **Data:** the table behind every figure, with its n, including the policy by organisation size with its counts. A share on fewer than 100 respondents is left empty, and its count stays.

## What is not shown, and why

- **No comparison with 2025.** These questions are new in 2026 (`docs/HARMONISATION.md`). There is no "Compare with 2025" tab.
- **The AI policy figures under an AI policy filter.** With a policy selected, a figure by AI policy would only show 100% for the chosen policy and 0% for the others. These figures are not drawn; the page says why in one line.
- **Groups under 100 respondents** are not drawn in the comparison; they are counted in the caption and in the Data tab.
- **The title on another selection** is replaced by a descriptive title when the claim no longer holds, or by "too few respondents" below 100 respondents.

## What was checked

- `uv run python -m checks`: the 16 core checks pass, and the 10 governance checks pass (the tenth checks the matrix of the policy by organisation size against the long table).
- The governance checks compare the logic with reference figures computed from the raw CSV in a scratch script outside the repository (not with the repository's own functions). They also check that tables add up, that filters are filters, that options match exactly, and that empty and tiny selections do not fail.
- `AppTest`, outside the repository: the default view, France, each filter, a selection under 100 respondents (warning, no figure, no exception), the reset button, the comparison by organisation size, and the policy filter notices. No exception on any of them.
- The real app, opened in a headless browser: no exception on the page, the three tabs render, and the server was stopped by its PID.
- The descriptive title branch: two selections make the claim fail on this data. Under 5 years with "Expected for some work" (n = 155), hard-to-review code ties with plausible but wrong code (105 against 105); 5 to 9 years with "Measured in performance" (n = 211), hard-to-review code leads (158 against 157). The page then writes a descriptive title (checked with AppTest on the first one during the group review, where a second reader also recomputed the figures of the page from the raw file).
