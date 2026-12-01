"""Checks of the Tools axis against figures computed independently from the raw survey files
(a scratch script that counts the answers of the CSV with pandas, without calling logic/tools.py).

They need the survey files: uv run python get_data.py
"""
# CONTRÔLES de l'axe Tools : on compare ce que calcule logic/tools.py à des chiffres recomptés À PART
# depuis le fichier CSV brut, par un autre code. Si un calcul de l'appli est faux, un assert échoue.
# Lancer : uv run python -m checks
import math
from functools import cache

import pandas as pd

from logic import common, data, tools


# population() charge les répondants une seule fois (cache), pour que les contrôles restent rapides.
@cache
def population(year=2026):
    return data.load_respondents(year)


# Transforme une part en pourcentage arrondi à une décimale, pour la comparer aux chiffres de référence.
def pct(share):
    """A share as a percentage with one decimal."""
    return round(100 * share, 1)


# Extrait (utilisés, voulus, gardés) de quelques outils d'un tableau, pour les comparer aux références.
def counts(table, tool_names):
    """(used, wanted, kept) respondents of the tools of the list, as {tool: (used, wanted, kept)}."""
    rows = table.set_index("tool")
    return {t: (int(rows.loc[t, "used_users"]), int(rows.loc[t, "want_users"]), int(rows.loc[t, "kept_users"]))
            for t in tool_names}


# Les outils et fournisseurs vérifiés (quelques grands et quelques petits).
ASSISTANTS = ["Claude Code", "GitHub Copilot", "OpenAI Codex", "Cursor", "Pi", "Open Code", "Emdash"]
VENDORS = ["Anthropic", "OpenAI", "Google AI", "Microsoft", "Mistral AI", "Moonshot AI", "Reka"]

# Reference (used, wanted, kept) per tool and n, counted from the raw file.
# Chiffres de référence : (n, [(utilisés, voulus, gardés) de chaque outil]), pour tous les pays, la France
# et les organisations de 5 000 personnes ou plus. Comptés depuis le CSV brut, sans le code de l'appli.
ASSISTANTS_ALL = (10408, [(7110, 4384, 3322), (6167, 2002, 1708), (3107, 1767, 1061), (2713, 1161, 589),
                          (436, 647, 187), (1370, 1168, 615), (53, 162, 12)])
ASSISTANTS_FRANCE = (371, [(245, 158, 116), (199, 68, 59), (64, 48, 25), (80, 24, 13), (13, 17, 6), (45, 39, 19), (0, 1, 0)])
ASSISTANTS_5000 = (2113, [(1314, 901, 645), (1430, 542, 481), (582, 395, 225), (509, 254, 119), (79, 132, 33),
                          (251, 229, 120), (10, 29, 1)])
VENDORS_ALL = (10008, [(7689, 5036, 4681), (7401, 3205, 3085), (5275, 2516, 2319), (2735, 979, 885), (958, 892, 417),
                       (355, 416, 213), (20, 34, 8)])
VENDORS_FRANCE = (355, [(274, 185, 172), (248, 92, 91), (136, 75, 68), (72, 17, 14), (107, 106, 60), (6, 10, 4), (0, 1, 0)])
VENDORS_5000 = (2089, [(1579, 1028, 952), (1528, 683, 653), (1074, 541, 487), (736, 274, 248), (175, 171, 78),
                       (59, 68, 31), (6, 7, 2)])

# Reference (users in 2026, users in 2025) per vendor present in both years, and the two n.
# Références de la comparaison 2025/2026 : (n 2026, n 2025, {fournisseur: (utilisateurs 2026, utilisateurs 2025)}).
COMPARE_ALL = (9820, 14172, {"Anthropic": (7689, 6341), "OpenAI": (7401, 12069), "Google AI": (5275, 5881),
                             "Microsoft": (2735, 727), "DeepSeek": (1721, 3559), "Alibaba Qwen": (975, 698),
                             "Mistral AI": (958, 1471), "xAI": (706, 1480), "Meta AI": (548, 2560),
                             "Cohere": (86, 109), "Reka": (20, 39)})
COMPARE_FRANCE = (351, 505, {"Anthropic": (274, 215), "OpenAI": (248, 413), "Google AI": (136, 153),
                             "Microsoft": (72, 12), "Mistral AI": (107, 168), "Meta AI": (10, 76)})
COMPARE_5000 = (2041, 2454, {"Anthropic": (1579, 1010), "OpenAI": (1528, 2059), "Microsoft": (736, 160),
                             "DeepSeek": (278, 548), "Meta AI": (108, 473)})


# Contrôle 1 : qui a répondu. Les questions ne sont pas réservées aux utilisateurs d'IA (des non-utilisateurs ont répondu).
def check_who_was_asked():
    """Neither matrix question is gated on the use of AI tools: non-users and respondents who skipped
    AISelect answered some columns. 10,408 answered the assistants question, 10,008 the vendors one."""
    table = population()
    users = table["uses_ai"]
    for family, n, non_users, skipped in [(tools.ASSISTANTS, 10408, 458, 49), (tools.VENDORS, 10008, 360, 466)]:
        answered = tools.answered_matrix(table, family)
        assert len(answered) == n
        assert (answered["uses_ai"] == False).sum() == non_users        # noqa: E712 (a missing value is no False)
        assert answered["uses_ai"].isna().sum() == skipped
    assert len(tools.answered_matrix(table[users == True], tools.ASSISTANTS)) == 9901   # noqa: E712
    # a respondent with only "wanted" filled answered the question too (350 respondents)
    only_want = table[table["AICodeAgentHaveWorkedWith"].isna() & table["AICodeAgentWantToUseNext6Months"].notna()]
    assert len(only_want) == 350 and len(tools.answered_matrix(only_want, tools.ASSISTANTS)) == 350


# Contrôle 2 : « admired » vaut exactement « utilisé ET voulu », ce qui justifie le calcul « veulent le garder ».
def check_admired_is_used_and_wanted():
    """Admired is exactly "used AND wanted" in the raw answers of both matrices, which is what makes
    "kept / used" the share of a tool's users who want to keep it."""
    table = population()
    for used, want, admired in [("AICodeAgentHaveWorkedWith", "AICodeAgentWantToUseNext6Months", "AICodeAgentAdmired"),
                                ("LLMHaveWorkedWith", "LLMWantToWorkWith", "LLMAdmired")]:
        def as_set(column):
            return table[column].fillna("").apply(lambda text: {o for o in text.split(";") if o})
        both = [h & w for h, w in zip(as_set(used), as_set(want))]
        assert all(b == a for b, a in zip(both, as_set(admired)))


# Contrôle 3 : pour 7 assistants, les nombres d'utilisateurs / de « veulent » / de « gardés » sont ceux du CSV brut (3 sélections).
def check_assistants_counts():
    """Used, wanted and kept respondents of seven assistants, all countries, France and 5,000 or more
    employees, against the raw file; n is the respondents who answered the question."""
    table = population()
    for selection, (n_ref, reference) in [
            (table, ASSISTANTS_ALL), (common.filter_respondents(table, "France"), ASSISTANTS_FRANCE),
            (common.filter_respondents(table, org_sizes=["5,000 or more"]), ASSISTANTS_5000)]:
        result, n = tools.tool_table(selection, tools.ASSISTANTS)
        assert n == n_ref
        assert counts(result, ASSISTANTS) == dict(zip(ASSISTANTS, reference))
    result, n = tools.tool_table(table, tools.ASSISTANTS)
    assert len(result) == 33 and result["tool"].is_unique


# Contrôle 4 : la même chose pour 7 fournisseurs ; « Other, please specify » compte dans n mais n'est pas une ligne.
def check_vendors_counts():
    """The same for seven model vendors; "Other, please specify" counts in n and is not a row."""
    table = population()
    for selection, (n_ref, reference) in [
            (table, VENDORS_ALL), (common.filter_respondents(table, "France"), VENDORS_FRANCE),
            (common.filter_respondents(table, org_sizes=["5,000 or more"]), VENDORS_5000)]:
        result, n = tools.tool_table(selection, tools.VENDORS)
        assert n == n_ref
        assert counts(result, VENDORS) == dict(zip(VENDORS, reference))
    result, _ = tools.tool_table(table, tools.VENDORS)
    assert len(result) == 22 and "Other, please specify" not in result["tool"].tolist()


# Contrôle 5 : les tableaux sont cohérents (part × n = nombre, gardés ≤ utilisés, tri, jamais 0 sans utilisateur).
def check_tables_add_up():
    """Shares are counts over n, kept is never more than used or wanted, tools come most used first,
    and the n of an assistant selection is not the sum of anything drawn."""
    for family in (tools.ASSISTANTS, tools.VENDORS):
        for selection in (population(), common.filter_respondents(population(), "France")):
            result, n = tools.tool_table(selection, family)
            assert (result["used_users"] <= n).all() and (result["want_users"] <= n).all()
            assert (result["kept_users"] <= result["used_users"]).all()
            assert (result["kept_users"] <= result["want_users"]).all()
            assert ((result["used_share"] * n).round() == result["used_users"]).all()
            assert ((result["want_share"] * n).round() == result["want_users"]).all()
            assert result["used_users"].is_monotonic_decreasing
            assert (result["enough"] == (result["used_users"] >= common.MIN_RESPONDENTS)).all()
            has_users = result["used_users"] > 0
            assert ((result.loc[has_users, "keep_share"] * result.loc[has_users, "used_users"]).round()
                    == result.loc[has_users, "kept_users"]).all()
            assert result.loc[~has_users, "keep_share"].isna().all()           # never 0 without users
    assert tools.most_used(tools.tool_table(population(), tools.ASSISTANTS)[0], 3)["tool"].tolist() == \
        ["Claude Code", "GitHub Copilot", "OpenAI Codex"]
    assert len(tools.most_used(tools.tool_table(population(), tools.ASSISTANTS)[0], 500)) == 33


# Contrôle 6 : le constat. Claude Code 42,1 % contre 19,2 % ; même chose en France ; chez les 5 000+, Copilot est le plus utilisé.
def check_finding_and_claim():
    """The finding of the page: Claude Code is the most wanted assistant, 42.1% against 19.2% for GitHub
    Copilot; the same in France and in the largest organisations, where Copilot is the most used."""
    table = population()
    result, n = tools.tool_table(table, tools.ASSISTANTS)
    summary = tools.finding_summary(result, n)
    assert summary["n"] == 10408
    assert summary["most_used"][0] == "Claude Code" and pct(summary["most_used"][1]) == 68.3
    assert summary["most_wanted"][0] == "Claude Code" and pct(summary["most_wanted"][1]) == 42.1
    assert summary["second_wanted"][0] == "GitHub Copilot" and pct(summary["second_wanted"][1]) == 19.2
    assert abs(summary["want_ratio"] - 4384 / 2002) < 1e-12
    assert tools.claim_holds(summary)
    france = tools.finding_summary(*tools.tool_table(common.filter_respondents(table, "France"), tools.ASSISTANTS))
    assert france["n"] == 371 and france["most_used"][0] == "Claude Code" and france["most_wanted"][0] == "Claude Code"
    assert (pct(france["most_wanted"][1]), pct(france["second_wanted"][1])) == (42.6, 18.3)
    assert tools.claim_holds(france)
    large = tools.finding_summary(*tools.tool_table(common.filter_respondents(table, org_sizes=["5,000 or more"]),
                                                    tools.ASSISTANTS))
    assert large["n"] == 2113 and large["most_used"][0] == "GitHub Copilot" and large["most_wanted"][0] == "Claude Code"
    assert (pct(large["most_wanted"][1]), pct(large["second_wanted"][1])) == (42.6, 25.7)
    vendors = tools.finding_summary(*tools.tool_table(table, tools.VENDORS))
    assert vendors["n"] == 10008 and vendors["most_wanted"][0] == "Anthropic" and vendors["second_wanted"][0] == "OpenAI"
    assert (pct(vendors["most_used"][1]), pct(vendors["most_wanted"][1]), pct(vendors["second_wanted"][1])) == (76.8, 50.3, 32.0)


# Contrôle 7 : la règle du constat (seuil de 1,5, moins de 100 répondants, rapport impossible à calculer).
def check_claim_rule():
    """The claim fails when the most wanted tool is not far enough ahead, when the ratio cannot be
    computed, or when fewer than 100 respondents answered."""
    base = {"n": 500, "most_used": ("A", 0.6), "most_wanted": ("A", 0.4), "second_wanted": ("B", 0.2), "want_ratio": 2.0}
    assert tools.claim_holds(base)
    assert tools.claim_holds({**base, "want_ratio": tools.CLAIM_MIN_RATIO})
    assert not tools.claim_holds({**base, "want_ratio": 1.2})
    assert not tools.claim_holds({**base, "want_ratio": None})
    assert not tools.claim_holds({**base, "n": 99})


# Contrôle 8 : l'onglet Explore. 26 outils dessinés et 7 écartés ; en France 2 dessinés et 25 écartés ; Zhipu AI en tête par la part.
def check_keep_table():
    """Tools with at least 100 users, sorted by the share of their users who want to keep them; the
    others are only counted. All countries: 26 tools drawn and 7 left out; France: 2 and 25."""
    table = population()
    result, n = tools.tool_table(table, tools.ASSISTANTS)
    drawn, left_out = tools.keep_table(result)
    assert (len(drawn), left_out) == (26, 7)
    assert (drawn["used_users"] >= common.MIN_RESPONDENTS).all()
    assert drawn["keep_share"].is_monotonic_decreasing and drawn.loc[0, "tool"] == "Claude Code"
    assert pct(drawn.loc[0, "keep_share"]) == 46.7 and abs(drawn.loc[0, "keep_share"] - 3322 / 7110) < 1e-12
    assert "Windsurf" in drawn["tool"].tolist() and pct(drawn.set_index("tool").loc["Windsurf", "keep_share"]) == 11.6
    assert (len(drawn) + left_out) == len(result)                 # every tool with users is drawn or counted
    france, left_out = tools.keep_table(tools.tool_table(common.filter_respondents(table, "France"), tools.ASSISTANTS)[0])
    assert (france["tool"].tolist(), left_out) == (["Claude Code", "GitHub Copilot"], 25)
    drawn, left_out = tools.keep_table(tools.tool_table(table, tools.VENDORS)[0])
    assert (len(drawn), left_out) == (13, 9)
    # a vendor with 183 users leads by share (126 of them want to keep it): the title must say "share"
    assert drawn.loc[0, "tool"] == "Zhipu AI" and abs(drawn.loc[0, "keep_share"] - 126 / 183) < 1e-12


# Contrôle 9 : un filtre donne un sous-ensemble, ne modifie pas la table d'origine, et compare les options EXACTEMENT.
def check_filters_are_filters():
    """The organisation-size filter returns a subset that adds up, the table received is untouched, and an
    option is matched exactly: "Cursor" is not "Cursor Pro", "Google AI" is not "Google AI Studio"."""
    table = population()
    before = table["AICodeAgentHaveWorkedWith"].copy()
    sizes = {s: len(common.filter_respondents(table, org_sizes=[s])) for s in common.ORG_SIZE_GROUPS}
    assert sum(sizes.values()) < len(table)                       # "I don’t know" is in no group
    total = sum(tools.tool_table(common.filter_respondents(table, org_sizes=[s]), tools.ASSISTANTS)[1] for s in sizes)
    assert total <= tools.tool_table(table, tools.ASSISTANTS)[1]
    assert table["AICodeAgentHaveWorkedWith"].equals(before)
    fake = pd.DataFrame({"AICodeAgentHaveWorkedWith": ["Cursor;Cursor Pro", "Cursor Pro", None],
                         "AICodeAgentWantToUseNext6Months": [None, "Cursor", None],
                         "AICodeAgentAdmired": [None, None, None]})
    result, n = tools.tool_table(fake, tools.ASSISTANTS)
    assert n == 2
    assert counts(result, ["Cursor", "Cursor Pro"]) == {"Cursor": (1, 1, 0), "Cursor Pro": (2, 0, 0)}
    fake = pd.DataFrame({"LLMHaveWorkedWith": ["Google AI Studio;Other, please specify", "Google AI"],
                         "LLMWantToWorkWith": [None, None], "LLMUsedInAgents": [None, None], "LLMAdmired": [None, None]})
    result, n = tools.tool_table(fake, tools.VENDORS)
    assert n == 2 and counts(result, ["Google AI", "Google AI Studio"]) == {"Google AI": (1, 0, 0), "Google AI Studio": (1, 0, 0)}


# Contrôle 10 : comparaison 2025/2026 des fournisseurs, comparée au CSV brut (tous pays, France, 5 000+).
def check_compare_vendors():
    """The share of each vendor used in 2025 and in 2026, among respondents who named a model they used,
    against the raw files: all countries, France and 5,000 or more. Same population in both years."""
    for selections, (n_2026, n_2025, reference) in [
            ((population(), population(2025)), COMPARE_ALL),
            (tuple(common.filter_respondents(population(y), "France") for y in (2026, 2025)), COMPARE_FRANCE),
            (tuple(common.filter_respondents(population(y), org_sizes=["5,000 or more"]) for y in (2026, 2025)), COMPARE_5000)]:
        table, n_a, n_b = tools.compare_vendors(*selections)
        assert (n_a, n_b) == (n_2026, n_2025)
        rows = table.set_index("vendor")
        for vendor, (users_2026, users_2025) in reference.items():
            assert (rows.loc[vendor, "users_2026"], rows.loc[vendor, "users_2025"]) == (users_2026, users_2025), vendor
            assert abs(rows.loc[vendor, "share_2026"] - users_2026 / n_2026) < 1e-12
            assert abs(rows.loc[vendor, "share_2025"] - users_2025 / n_2025) < 1e-12
            assert abs(rows.loc[vendor, "change"] - (users_2026 / n_2026 - users_2025 / n_2025)) < 1e-12
        assert table["users_2026"].is_monotonic_decreasing and len(table) == 11
    table, _, _ = tools.compare_vendors(population(), population(2025))
    assert set(table["vendor"]) == set(tools.COMPARED_VENDORS) and "Perplexity" not in table["vendor"].tolist()
    notes = table.set_index("vendor")["note"]
    assert "artefact" in notes["Microsoft"] and "understated" in notes["Anthropic"] and notes["OpenAI"] == ""
    assert (pct(table.set_index("vendor").loc["Anthropic", "share_2025"]), pct(table.set_index("vendor").loc["OpenAI", "share_2025"])) == (44.7, 85.2)


# Contrôle 11 : la règle de population de 2025 (14 172 répondants qui ont cité un modèle ; 9 820 en 2026).
def check_compare_population_rule():
    """In the 2025 file the model question was shown to those who answered Yes to AIModelsChoice (13,752
    answered it), nobody who answered No, and 420 who skipped that gate also answered. The comparison
    counts the respondents who named a model in both years: 14,172 in 2025, 9,820 in 2026."""
    table_2025 = population(2025)
    assert table_2025["LLMHaveWorkedWith"].notna().sum() == 14172
    assert population()["LLMHaveWorkedWith"].notna().sum() == 9820
    table, n_2026, n_2025 = tools.compare_vendors(population(), table_2025)
    assert (n_2026, n_2025) == (9820, 14172)
    # a respondent who only named families without a 2026 vendor stays in the 2025 denominator
    only_unmapped = table_2025[table_2025["LLMHaveWorkedWith"] == ""]
    assert len(only_unmapped) > 0
    smaller, _, n_without = tools.compare_vendors(population(), table_2025.drop(only_unmapped.index))
    assert n_without == 14172 - len(only_unmapped)


# Contrôle 12 : une sélection vide ou minuscule (95 répondants) ne plante pas ; les parts sont NaN ou None, jamais 0.
def check_empty_and_tiny_selections():
    """An empty selection and one of 95 respondents (Fewer than 20 employees, France) do not fail: n is 0
    or small, shares are NaN or None (never 0), nothing is drawn and the claim does not hold."""
    empty = population().iloc[:0]
    tiny = common.filter_respondents(population(), "France", org_sizes=["Fewer than 20"])
    for family in (tools.ASSISTANTS, tools.VENDORS):
        for selection in (empty, tiny):
            result, n = tools.tool_table(selection, family)
            assert n < common.MIN_RESPONDENTS
            summary = tools.finding_summary(result, n)
            assert not tools.claim_holds(summary)
            drawn, left_out = tools.keep_table(result)
            assert drawn.empty and left_out == int((result["used_users"] > 0).sum())
            tools.most_used(result, 10)
        result, n = tools.tool_table(empty, family)
        assert n == 0 and result.empty
        assert all(value is None for key, value in tools.finding_summary(result, n).items() if key != "n")
    result, n = tools.tool_table(tiny, tools.ASSISTANTS)
    assert n == 95 and counts(result, ["Claude Code"]) == {"Claude Code": (64, 42, 31)}
    table, n_2026, n_2025 = tools.compare_vendors(empty, empty)
    assert (n_2026, n_2025) == (0, 0) and table["share_2026"].isna().all() and table["change"].isna().all()
    table, n_2026, n_2025 = tools.compare_vendors(tiny, population(2025))
    assert n_2026 < common.MIN_RESPONDENTS and table["change"].isna().all()
    assert all(math.isnan(x) for x in table["change"])


# Lance tous les contrôles ci-dessus (toutes les fonctions dont le nom commence par check_) et renvoie leur nombre.
def main():
    """Run every check of this module, print one line each, return how many passed."""
    checks = [value for name, value in globals().items() if name.startswith("check_")]
    for check in checks:
        check()
        print(f"  ok  {check.__name__}: {check.__doc__.splitlines()[0]}")
    return len(checks)


if __name__ == "__main__":
    main()
