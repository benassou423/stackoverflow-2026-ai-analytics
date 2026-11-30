# Harmonisation of 2025 and 2026

The questionnaire changed between the two editions. A comparison is shown in the app only when the
question and its answers can be brought to a common form, and the rule is written here. The code that
applies these rules is `logic/harmonise.py`: `logic/data.py` reads the 2025 file, and `harmonise.py` is the
only place that brings its answers to the 2026 form.

Source files: `packages/archive/2026/survey_results_public.csv` and `packages/archive/2025/results.csv`
of the official Stack Overflow archive, with their schema files.

## Population, both years

| | 2026 | 2025 | Rule |
| --- | --- | --- | --- |
| Column | `Employment` | `Employment` | Same question, same answers |
| In work | "Employed" or "Independent contractor, freelancer, or self-employed" | same two answers | Kept as is |
| Country | `Country` | `Country` | Same labels ("France") |
| Experience | `WorkExp` (years) | `WorkExp` (years) | Same bands: under 5, 5 to 9, 10 to 19, 20 or more |
| Organisation size | `OrgSize` | `OrgSize` | Same nine answers, grouped the same way |

## Compared questions

### 1. Uses at least one AI tool

| | 2026 | 2025 |
| --- | --- | --- |
| Column | `AISelect` | `AISelect` |
| Question | "Do you currently use AI tools or AI agents in your role at work?" | "Do you currently use AI tools in your development process?" |
| Answers | several kinds of tools can be ticked, or "I don't use AI tools" | one answer: yes daily, yes weekly, yes monthly or infrequently, no but I plan to soon, no and I don't plan to |

- **Common form:** `uses_ai`, true or false, among the respondents who answered the question.
- **2026:** false when the only answer is "I don't use AI tools", true otherwise. The 50 respondents in
  work who ticked both "I don't use AI tools" and a kind of tool are counted as users: they named a tool.
- **2025:** true for the three "Yes" answers, false for the two "No" answers.
- **Limit:** 2025 asks about the "development process", 2026 about the "role at work", which is wider.
  Part of the rise can come from the wording. The app says so under the figure.

### 2. Attitude towards AI tools

| 2026 `AISentiment` | 2025 `AISent` |
| --- | --- |
| Very favorable | Very favorable |
| Somewhat favorable | Favorable |
| Neutral | Indifferent |
| Somewhat unfavorable | Unfavorable |
| Very unfavorable | Very unfavorable |
| Not sure | Unsure |

- **Common form:** the 2026 labels. Compared indicator: share of favourable answers (the first two rows)
  among the respondents who use at least one AI tool (`uses_ai` true) and answered.
- **Who was asked:** in 2026 only AI users (none of the 1,880 non-users in work answered); in 2025 non-users
  answered too (5,688 of 5,729). Both years are therefore limited to respondents with `uses_ai` true, which
  gives 63.5% (n = 12,186) in 2026 and 73.5% (n = 22,716) in 2025. Without this rule the two years would
  describe different groups, and the change would even have the wrong sign.
- **Limit:** "Somewhat favorable" is a weaker statement than "Favorable"; the compared indicator is the
  grouped share of the two favourable answers, never one level alone.
- **Showing the levels:** the Trust page also draws the six levels of each year, one chart per year, with the
  same population (AI users who answered) and the same filters. The levels are shown, not compared: no
  difference is computed for a level, and the caption under the charts says that "Favorable" in 2025 is the
  level named "Somewhat favorable" in 2026 and is a stronger word.

### 3. How well AI tools handle complex tasks

`AIComplex` has the same six answers in both years. Compared indicator: share of "Very well" or "Good,
but not great" among the respondents who use at least one AI tool and answered, with the same rule as the
attitude (2026 asked only AI users; 2025 non-users are left out): 56.0% (n = 12,120) in 2026, 35.8%
(n = 22,630) in 2025. The answer "I don't use AI tools for complex tasks / I don't know" stays in the
denominator both years.

The same rule applies wherever another page compares these two questions between the two years.

### 4. Model vendors used

| | 2026 | 2025 |
| --- | --- | --- |
| Column | `LLMHaveWorkedWith` | `AIModelsHaveWorkedWith` |
| Unit of the answers | a vendor ("Anthropic", "OpenAI") | a model family ("Anthropic: Claude Sonnet") |

- **Common form:** the vendor. A 2025 respondent "used a vendor" when they ticked at least one model
  family of that vendor.

| 2025 model family | Vendor (2026 label) |
| --- | --- |
| openAI GPT (chatbot models), openAI Reasoning models, openAI Image generating models | OpenAI |
| Anthropic: Claude Sonnet | Anthropic |
| Gemini (Flash general purpose models), Gemini (Pro Reasoning models) | Google AI |
| DeepSeek (R- Reasoning models), DeepSeek (V- General purpose models) | DeepSeek |
| Meta Llama (all models) | Meta AI |
| X Grok models | xAI |
| Mistral AI models | Mistral AI |
| Alibaba Cloud Qwen models | Alibaba Qwen |
| Microsoft Phi-4 models | Microsoft |
| Cohere: Command A | Cohere |
| Reka (Flash 3 or other Reka models) | Reka |
| Perplexity Sonar models, Amazon Titan models | not compared: no 2026 counterpart |

- **Limit:** only vendors present in both years are compared. The 2025 list names a few model families
  per vendor, so a 2025 share can be slightly understated.
- **Who was asked, and the population compared.** In 2025 the model question was shown to the respondents who
  answered "Yes" to `AIModelsChoice` ("did you use or integrate specific LLMs to power your development tools
  or applications in the last year"): of the 40,458 respondents in work, 13,752 of the 14,779 who said Yes
  answered it, none of the 11,083 who said No did, and 420 who skipped that gate answered it too (14,172 in
  all). In 2026 nothing gates the matrix `LLMHaveWorkedWith` / `LLMWantToWorkWith` / `LLMUsedInAgents` /
  `LLMAdmired`: 10,008 respondents in work answered at least one of its columns, among them respondents
  who use no AI tool, and 9,820 named at least one vendor they used. The two years are therefore compared
  among the respondents who **named at least one model they used in the past year** (n = 14,172 in 2025,
  n = 9,820 in 2026), the same population in both years. A respondent who named only families with no 2026
  vendor (Perplexity, Amazon) stays in the 2025 denominator. The Tools axis applies the Countries and
  organisation-size filters to both years; the 2025 table has no filter on experience or role.
- **Limits that remain.** The 2025 question speaks of "development work", the 2026 one of "work"; the 2025
  gate has no 2026 counterpart (a 2026 respondent counts when they named a vendor, a 2025 one when they said
  Yes and named a family). The 2025 list names only Claude Sonnet for Anthropic and only the Phi-4 family for
  Microsoft: the rise of Anthropic (44.7% to 78.3%) is partly the list, and the jump of Microsoft (5.1% to
  27.9%) is an artefact of the mapping. The page shows both with this note and neither is a headline of the
  comparison.

## Questions that are not compared

| 2026 | 2025 | Why |
| --- | --- | --- |
| `AITrust` (in which situations the output is trusted) | `AIAcc` (how much the accuracy is trusted, five levels) | Different question and different answers: no honest mapping |
| `AIFreq_*`, `AIDaily` | frequency folded into `AISelect` | 2026 asks the frequency per kind of tool, 2025 one global frequency |
| `AICodeAgent*` | `AIAgentExternal` (asked to agent users only) | Different population asked |
| `AIWork*` (19 tasks, use at work) | `AITool*` (13 tasks, plans over 3 to 5 years) | Different tasks, different horizon |
| `Disruption`, `AIWorkNext`, `AIUse`, `AITry`, `AIToken`, `AIAdopt`, `AIImpact_*`, `AISat_*` | none | New in 2026 |
