"""Analysis of the Tools axis: which coding assistants and which model vendors to shortlist. No Streamlit inside.

Both questions are matrices with several columns (used in the past year, wanted next, "admired" = used AND
wanted). They were not gated on the use of AI tools: respondents who say they use no AI tool also answered
some of them. The respondents who answered a question are therefore those with at least one of its columns
filled, and every share of the finding is among them. A column left empty by such a respondent means "none
ticked": 98% to 99% of those who ticked a tool used and nothing wanted went on to answer later questions.
Every function returns its table with the number of respondents who answered, and never fails on an empty
or tiny selection: a share that cannot be computed is NaN or None, never 0.
Check it without the app:
    uv run python -c "from logic import data, tools; print(tools.tool_table(data.load_respondents(), tools.ASSISTANTS)[1])"
"""
# Rappel : ce module ne contient aucun Streamlit. Il CALCULE ; la page (views/tools.py) AFFICHE.
import pandas as pd

from logic import common, harmonise

# Les deux « familles » de la page : les assistants de code et les fournisseurs de modèles.
ASSISTANTS = "Coding assistants and agents"
VENDORS = "Model vendors"

# For each family: the column of "used in the past year", of "wanted next" and of "admired" (used AND
# wanted), and every column of the matrix (a respondent answered the question when one of them is filled).
# Pour chaque famille : le nom des colonnes du fichier (utilisé / voulu / « admired ») et la liste de toutes les
# colonnes de la question (la « matrice »).
# « admired » = utilisé ET voulu : c'est la définition de l'enquête (vérifiée dans checks/check_tools.py).
FAMILIES = {
    ASSISTANTS: {"used": "AICodeAgentHaveWorkedWith", "want": "AICodeAgentWantToUseNext6Months",
                 "admired": "AICodeAgentAdmired",
                 "matrix": ["AICodeAgentHaveWorkedWith", "AICodeAgentWantToUseNext6Months", "AICodeAgentAdmired"]},
    VENDORS: {"used": "LLMHaveWorkedWith", "want": "LLMWantToWorkWith", "admired": "LLMAdmired",
              "matrix": ["LLMHaveWorkedWith", "LLMWantToWorkWith", "LLMUsedInAgents", "LLMAdmired"]},
}

# The answer "Other, please specify" is not a vendor to shortlist: it stays in n, not in the tables.
# « Other, please specify » (autre fournisseur) compte dans n mais n'est pas un fournisseur à mettre sur la liste courte.
NOT_A_TOOL = ["Other, please specify"]

# The claim holds when the most wanted tool is wanted by at least this many times the share of the second.
# Seuil de notre règle : le constat est vrai si l'outil le plus voulu l'est par au moins 1,5 fois plus de répondants que le deuxième.
CLAIM_MIN_RATIO = 1.5

# Vendors of both years (docs/HARMONISATION.md section 4), and what a reader must know about some of them.
# Fournisseurs présents en 2025 ET en 2026 (grâce à la table de correspondance de logic/harmonise.py).
COMPARED_VENDORS = sorted(set(harmonise.VENDOR_OF_FAMILY.values()))
# Avertissements affichés dans la comparaison 2025 : ces deux hausses viennent en partie de la liste 2025.
VENDOR_NOTES = {
    "Microsoft": "The 2025 list names only the Phi-4 family for Microsoft: its jump is an artefact of the mapping.",
    "Anthropic": "The 2025 list names only Claude Sonnet for Anthropic: the 2025 share can be understated.",
}


# Qui a répondu à la question ? Quelqu'un qui a rempli AU MOINS UNE colonne de la question.
# Ce n'est pas réservé aux utilisateurs d'IA : des non-utilisateurs ont aussi répondu (voir docs/axes/tools.md).
def answered_matrix(respondents: pd.DataFrame, family: str) -> pd.DataFrame:
    """The respondents who answered the question of the family: at least one column of its matrix is
    filled. Returns a subset; the table received is never modified."""
    return respondents[respondents[FAMILIES[family]["matrix"]].notna().any(axis=1)]


# Compte, pour chaque option, les répondants qui l'ont cochée. Le texte est comparé EXACTEMENT : « Cursor » n'est pas « Cursor Pro ».
def _users(answered: pd.DataFrame, column: str) -> pd.Series:
    """Number of respondents who ticked each option of a ";"-separated column, matched exactly."""
    counts = common.multi_choice_shares(answered, column)[0].set_index("option")["respondents"]
    return counts.drop(NOT_A_TOOL, errors="ignore")


# FONCTION CENTRALE de l'axe : pour chaque outil, combien l'ont utilisé, le veulent, veulent le garder.
def tool_table(respondents: pd.DataFrame, family: str):
    """Each tool of the family among the respondents who answered its question. Returns (table, n):
    n is the number of respondents who answered (the denominator of used_share and want_share).
    One row per tool, most used first, with the columns: tool, used_users, used_share (used in the past
    year), want_users, want_share (wanted next), kept_users (used AND wanted), keep_share (kept_users
    among used_users: the share of the tool's users who want to keep it, NaN without users) and enough
    (true when used_users >= MIN_RESPONDENTS: keep_share must not be drawn otherwise)."""
    # 1) On garde les répondants à la question. n = leur nombre = la base de calcul des parts « utilisé » et « voulu ».
    spec = FAMILIES[family]
    answered = answered_matrix(respondents, family)
    n = len(answered)
    # 2) On compte, outil par outil : les utilisateurs, ceux qui le veulent, ceux qui l'ont utilisé ET le veulent.
    used, want, kept = (_users(answered, spec[key]) for key in ("used", "want", "admired"))
    # 3) La liste des outils = tous ceux cités dans au moins une colonne.
    tools = sorted(set(used.index) | set(want.index) | set(kept.index))
    # 4) On construit le tableau, colonne par colonne (nombre de personnes, puis part).
    table = pd.DataFrame({"tool": tools})
    table["used_users"] = used.reindex(tools, fill_value=0).to_numpy(dtype=int)
    table["used_share"] = table["used_users"] / n if n else float("nan")
    table["want_users"] = want.reindex(tools, fill_value=0).to_numpy(dtype=int)
    table["want_share"] = table["want_users"] / n if n else float("nan")
    table["kept_users"] = kept.reindex(tools, fill_value=0).to_numpy(dtype=int)
    # « Veulent le garder » = (utilisé ET voulu) ÷ utilisé : la base est les UTILISATEURS de l'outil.
    # Sans utilisateur : NaN, jamais 0.
    table["keep_share"] = (table["kept_users"] / table["used_users"].where(table["used_users"] > 0)).astype(float)
    # enough = au moins 100 utilisateurs. En dessous, la part « garder » ne sera pas affichée.
    table["enough"] = table["used_users"] >= common.MIN_RESPONDENTS
    # Les outils les plus utilisés en premier.
    table = table.sort_values(["used_users", "tool"], ascending=[False, True]).reset_index(drop=True)
    return table, n


# Les N outils les plus utilisés (pour le graphique principal).
def most_used(table: pd.DataFrame, count: int) -> pd.DataFrame:
    """The `count` most used tools of a tool_table (all of them when there are fewer)."""
    return table.head(count)


# Prépare l'onglet Explore : les outils à 100 utilisateurs ou plus, triés par part « garder » ;
# on compte aussi ceux qu'on écarte (moins de 100 utilisateurs) pour le dire dans la légende.
def keep_table(table: pd.DataFrame):
    """The tools with at least MIN_RESPONDENTS users, sorted by the share of their users who want to keep
    them, highest first. Returns (table, left_out): left_out is the number of tools with users but under
    the minimum, which are not in the table."""
    drawn = table[table["enough"]].sort_values(["keep_share", "tool"], ascending=[False, True])
    left_out = int(((table["used_users"] > 0) & ~table["enough"]).sum())
    return drawn.reset_index(drop=True), left_out


# Les chiffres du constat : outil le plus utilisé, le plus voulu, le deuxième plus voulu, et le rapport entre les deux.
def finding_summary(table: pd.DataFrame, n: int) -> dict:
    """The figures of the finding, from a tool_table and its n: n, most_used and most_wanted (each a
    tuple (tool, share)), second_wanted (the second most wanted, same form) and want_ratio (the share of
    the most wanted over the share of the second). The tuples and the ratio are None when they cannot
    be computed (nobody answered, no second tool, nobody wanted the second)."""
    # Tout démarre à None : si personne n'a répondu, on renvoie None et jamais 0.
    summary = {"n": n, "most_used": None, "most_wanted": None, "second_wanted": None, "want_ratio": None}
    if n == 0 or table.empty:
        return summary
    first = table.iloc[0]
    summary["most_used"] = (first["tool"], float(first["used_share"]))
    # On classe par nombre de personnes qui veulent l'outil (le plus voulu en premier).
    by_want = table.sort_values(["want_users", "tool"], ascending=[False, True]).reset_index(drop=True)
    summary["most_wanted"] = (by_want.loc[0, "tool"], float(by_want.loc[0, "want_share"]))
    # Le rapport = (nombre qui veulent le 1er) ÷ (nombre qui veulent le 2e). C'est lui qui mesure « loin devant » (2,2 par défaut).
    if len(by_want) > 1:
        summary["second_wanted"] = (by_want.loc[1, "tool"], float(by_want.loc[1, "want_share"]))
        if by_want.loc[1, "want_users"] > 0:
            summary["want_ratio"] = float(by_want.loc[0, "want_users"] / by_want.loc[1, "want_users"])
    return summary


# Le constat est vrai si le rapport vaut au moins 1,5 ET si au moins 100 répondants ont répondu. Sert à choisir le titre.
def claim_holds(summary: dict) -> bool:
    """Whether the finding is true for these figures: the most wanted tool is wanted by at least
    CLAIM_MIN_RATIO times as many respondents as the second most wanted. False when it cannot be
    computed or when fewer than MIN_RESPONDENTS respondents answered."""
    if summary["n"] < common.MIN_RESPONDENTS or summary["want_ratio"] is None:
        return False
    return summary["want_ratio"] >= CLAIM_MIN_RATIO


# Population commune des deux années : ceux qui ont cité au moins un modèle utilisé.
def _named_a_vendor(respondents: pd.DataFrame) -> pd.DataFrame:
    """The respondents who named at least one model vendor they used in the past year (2025: a model
    family; the 2025 table holds an empty text when only families without a 2026 vendor were named)."""
    return respondents[respondents["LLMHaveWorkedWith"].notna()]


# Compare 2025 et 2026 pour chaque fournisseur présent dans les deux années, sur la même population.
def compare_vendors(respondents_2026: pd.DataFrame, respondents_2025: pd.DataFrame):
    """The share of respondents who used each vendor present in both years (COMPARED_VENDORS), among the
    respondents who named at least one model they used in the past year, the same population in both
    years (docs/HARMONISATION.md section 4). Both tables must already have the same filters applied
    (Countries, organisation size; the 2025 table has no experience). Returns (table, n_2026, n_2025):
    one row per vendor, most used in 2026 first, with the columns vendor, users_2026, share_2026,
    users_2025, share_2025, change (2026 minus 2025: NaN when a year has fewer than MIN_RESPONDENTS
    respondents) and note (what a reader must know, empty text for most)."""
    # Pour chaque année : on garde ceux qui ont cité un modèle, on note leur nombre (ns) et on compte les utilisateurs de chaque fournisseur.
    counts, ns = {}, {}
    for year, respondents in ((2026, respondents_2026), (2025, respondents_2025)):
        named = _named_a_vendor(respondents)
        ns[year] = len(named)
        counts[year] = _users(named, "LLMHaveWorkedWith").reindex(COMPARED_VENDORS, fill_value=0)
    table = pd.DataFrame({"vendor": COMPARED_VENDORS})
    for year in (2026, 2025):
        table[f"users_{year}"] = counts[year].to_numpy(dtype=int)
        table[f"share_{year}"] = table[f"users_{year}"] / ns[year] if ns[year] else float("nan")
    # L'évolution (2026 moins 2025) n'est calculée que si les deux années ont au moins 100 répondants.
    enough = min(ns.values()) >= common.MIN_RESPONDENTS
    table["change"] = (table["share_2026"] - table["share_2025"]) if enough else float("nan")
    table["note"] = table["vendor"].map(VENDOR_NOTES).fillna("")
    table = table.sort_values(["users_2026", "vendor"], ascending=[False, True]).reset_index(drop=True)
    return table, ns[2026], ns[2025]
