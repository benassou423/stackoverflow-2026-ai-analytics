"""How the 2025 answers are brought to the 2026 form. No Streamlit inside.

The rules are written in docs/HARMONISATION.md. This is the only module that brings the
2025 answers to the 2026 form (data.py reads the file): everything else reads the table returned by harmonise_2025.
"""
import pandas as pd

# 1. Uses at least one AI tool: the three "Yes" answers of 2025 are users, the two "No" are not.
USES_AI_2025 = {
    "Yes, I use AI tools daily": True,
    "Yes, I use AI tools weekly": True,
    "Yes, I use AI tools monthly or infrequently": True,
    "No, but I plan to soon": False,
    "No, and I don't plan to": False,
}

# 2. Attitude: the 2025 labels become the 2026 labels. The compared indicator is the share of
# the first two (favourable), never one level alone. In 2026 only AI users were asked, so 2025 is
# restricted to AI users too (uses_ai true), in dashboard.compare_years.
SENTIMENT_2025_TO_2026 = {
    "Very favorable": "Very favorable",
    "Favorable": "Somewhat favorable",
    "Indifferent": "Neutral",
    "Unfavorable": "Somewhat unfavorable",
    "Very unfavorable": "Very unfavorable",
    "Unsure": "Not sure",
}
FAVOURABLE = ["Very favorable", "Somewhat favorable"]

# 3. Complex tasks: same six answers both years, asked to AI users only in 2026 (so 2025 is restricted
# to AI users too). The compared indicator is the share of these two; "I don't use AI tools for
# complex tasks / I don't know" stays in the denominator.
COMPLEX_WELL = ["Very well at handling complex tasks", "Good, but not great at handling complex tasks"]

# 4. Model vendors: a 2025 model family becomes the 2026 vendor. A respondent used a vendor when they
# ticked at least one family of that vendor. Perplexity and Amazon have no 2026 counterpart.
VENDOR_OF_FAMILY = {
    "openAI GPT (chatbot models)": "OpenAI",
    "openAI Reasoning models": "OpenAI",
    "openAI Image generating models": "OpenAI",
    "Anthropic: Claude Sonnet": "Anthropic",
    "Gemini (Flash general purpose models)": "Google AI",
    "Gemini (Pro Reasoning models)": "Google AI",
    "DeepSeek (R- Reasoning models)": "DeepSeek",
    "DeepSeek (V- General purpose models)": "DeepSeek",
    "Meta Llama (all models)": "Meta AI",
    "X Grok models": "xAI",
    "Mistral AI models": "Mistral AI",
    "Alibaba Cloud Qwen models": "Alibaba Qwen",
    "Microsoft Phi-4 models": "Microsoft",
    "Cohere: Command A": "Cohere",
    "Reka (Flash 3 or other Reka models)": "Reka",
}
NOT_COMPARED_FAMILIES = ["Perplexity Sonar models", "Amazon Titan models"]

# What the app compares, shown to the reader (Compare with 2025 tab).
COMPARISONS = pd.DataFrame(
    [
        ("Uses at least one AI tool", "AISelect", "AISelect",
         "2026: anything but the only answer \"I don’t use AI tools\". 2025: the three \"Yes\" answers.",
         "2025 asks about the development process, 2026 about the role at work, which is wider: part of "
         "the rise can come from the wording."),
        ("Favourable attitude towards AI tools", "AISentiment", "AISent",
         "Share of the two favourable answers among respondents who use an AI tool and answered; 2025 labels renamed to the 2026 ones.",
         "2026 asked only AI users, so 2025 is limited to them too (2025 also asked non-users). \"Somewhat favorable\" is a weaker statement than \"Favorable\": only the grouped share is compared, the six levels are shown but not differenced."),
        ("Handles complex tasks well or good", "AIComplex", "AIComplex",
         "Share of \"Very well\" and \"Good, but not great\" among respondents who use an AI tool and answered; same six answers.",
         "2026 asked only AI users, so 2025 is limited to them too (2025 also asked non-users). \"I don't use AI tools for complex tasks / I don't know\" stays in the denominator in both years."),
        ("Model vendors used", "LLMHaveWorkedWith", "AIModelsHaveWorkedWith",
         "2025 model families grouped by vendor; a vendor counts when one of its families is ticked.",
         "Only vendors present in both years; the 2025 list names few families per vendor, so a 2025 share can be understated."),
    ],
    columns=["Indicator", "2026 column", "2025 column", "Rule", "Limit"],
)


def _vendors(families):
    """The sorted, ";"-separated vendors of a 2025 answer (a missing answer stays missing)."""
    if pd.isna(families):
        return families
    return ";".join(sorted({VENDOR_OF_FAMILY[f] for f in families.split(";") if f in VENDOR_OF_FAMILY}))


def harmonise_2025(raw: pd.DataFrame) -> pd.DataFrame:
    """The 2025 table (raw columns of the file) with the compared answers in the 2026 form:
    uses_ai (true / false / missing), AISentiment (2026 labels), AIComplex (unchanged) and
    LLMHaveWorkedWith (";"-separated vendors, empty text when only families without a 2026 vendor
    were ticked). AISelect, AISent and AIModelsHaveWorkedWith are dropped: their 2025 meaning is not
    the 2026 one. Returns a new table; the one received is never modified."""
    table = raw.drop(columns=["AISelect", "AISent", "AIModelsHaveWorkedWith"]).copy()
    table["uses_ai"] = raw["AISelect"].map(USES_AI_2025).astype("boolean")
    table["AISentiment"] = raw["AISent"].map(SENTIMENT_2025_TO_2026)
    table["LLMHaveWorkedWith"] = raw["AIModelsHaveWorkedWith"].map(_vendors)
    return table
