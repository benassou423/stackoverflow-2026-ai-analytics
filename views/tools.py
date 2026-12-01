# PAGE « Tools » (axe 3). Ce fichier AFFICHE seulement : tous les calculs sont dans logic/tools.py.
# Streamlit relit ce fichier de haut en bas à chaque fois que le lecteur touche un filtre.
import math

import matplotlib.pyplot as plt
import streamlit as st
from matplotlib.patches import Patch

import ui
from logic import common, tools

# Le constat de l'axe : c'est le titre de la page sur la vue par défaut (tous pays, assistants, toutes tailles).
# Il est vrai sur cette vue : Claude Code est voulu par 42 % des répondants, GitHub Copilot par 19 %.
CLAIM = ("Claude Code is the coding assistant respondents most want to use next, far ahead of GitHub Copilot, "
         "the other tool most of them already use")

# What the reader sees for each family: the noun, the title of a descriptive figure, the question.
# Textes qui changent selon la famille choisie (assistants de code ou fournisseurs de modèles) :
# le nom de l'objet, la question posée, le titre neutre et l'aide du filtre.
NOUN = {tools.ASSISTANTS: "coding assistant", tools.VENDORS: "model vendor"}
QUESTION = {tools.ASSISTANTS: "coding assistants and agents question", tools.VENDORS: "model vendors question"}
DESCRIPTIVE_TITLE = {tools.ASSISTANTS: "Coding assistants: used in the past year and wanted next, in this selection",
                     tools.VENDORS: "Model vendors: used in the past year and wanted next, in this selection"}
FAMILY_HELP = ("Coding assistants and agents: tools such as Claude Code or GitHub Copilot (AICodeAgent questions). "
               "Model vendors: the companies whose models power the tools, such as Anthropic or OpenAI (LLM questions).")


# Graphique à deux barres par ligne (ex. : « utilisé » en gris et « voulu » en rouge).
# On le dessine ici avec matplotlib car ui.share_bars ne sait tracer qu'une seule série.
# Cette fonction ne calcule aucun pourcentage : elle reçoit des parts déjà calculées par logic/tools.py.
def two_series_bars(names, first, second, labels, title, colours, xlabel):
    """Two shares per name as grouped horizontal bars, first name at the top, shown with st.pyplot.
    first and second: fractions between 0 and 1 (NaN when not computable); labels: the name of each
    series; colours: the colour of each series; the title is the message of the figure, on the left."""
    # La hauteur de la figure grandit avec le nombre de lignes pour que les barres restent lisibles.
    fig, ax = plt.subplots(figsize=(9, 0.8 * len(names) + 1.6), layout="constrained")
    # Pour chaque ligne i : la barre de la série 1 est un peu au-dessus (-0.2), celle de la série 2 un peu en dessous (+0.2).
    for i, (a, b) in enumerate(zip(first, second)):
        for offset, share, colour in ((-0.2, a, colours[0]), (0.2, b, colours[1])):
            # Une part impossible à calculer (None ou NaN) n'est pas dessinée : on ne l'affiche jamais comme 0 %.
            if share is None or math.isnan(share):
                continue
            # On trace la barre, puis on écrit sa valeur juste à droite.
            ax.barh(i + offset, share, height=0.36, color=colour)
            ax.text(share + 0.01, i + offset, f"{share:.0%}", va="center", fontsize=9)
    # Mise en forme : les noms à gauche, le premier nom en haut (axe inversé), l'axe des x va de 0 % à 100 %.
    ax.set_yticks(range(len(names)), names)
    ax.set_ylim(len(names) - 0.5, -0.5)
    ax.set_xlim(0, 1.05)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1], ["0%", "25%", "50%", "75%", "100%"])
    ax.set_xlabel(xlabel)
    ax.set_title(title, loc="left", fontsize=13, fontweight="bold")
    # Légende construite à la main (Patch) pour avoir les bonnes couleurs.
    ax.legend(handles=[Patch(color=colours[0], label=labels[0]), Patch(color=colours[1], label=labels[1])],
              frameon=False, loc="lower right")
    # Règle de style du projet : pas de cadre en haut ni à droite.
    ax.spines[["top", "right"]].set_visible(False)
    # On affiche la figure dans la page, puis on la ferme pour ne pas encombrer la mémoire.
    st.pyplot(fig)
    plt.close(fig)


# Graphique à une série : la part des utilisateurs d'un outil qui veulent le garder (onglet Explore).
# Seule la première barre (celle que le titre nomme) est en rouge : la couleur ne sert qu'à ce qui porte le message.
def keep_bars(names, shares, users, title):
    """Horizontal bars of the share of each tool's users who want to use it next, highest first, shown
    with st.pyplot. users: the number of respondents who used each tool, written after the value. Only the
    first bar, the one the title names, is in the accent colour."""
    fig, ax = plt.subplots(figsize=(9, 0.4 * len(names) + 1.3), layout="constrained")
    for i, (share, n) in enumerate(zip(shares, users)):
        # Rouge pour la première barre (la meilleure), gris pour les autres ; on écrit la part et le nombre d'utilisateurs (n).
        ax.barh(i, share, color=ui.ACCENT if i == 0 else ui.GREY)
        ax.text(share + 0.01, i, f"{share:.0%}  (n = {n:,} users)", va="center", fontsize=9)
    ax.set_yticks(range(len(names)), names)
    ax.set_ylim(len(names) - 0.5, -0.5)
    ax.set_xlim(0, 1.3)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1], ["0%", "25%", "50%", "75%", "100%"])
    # L'axe dit bien sur qui porte la part : les utilisateurs de l'outil, pas tous les répondants.
    ax.set_xlabel("Share of the tool's users (used it in the past year) who also want to use it next")
    ax.set_title(title, loc="left", fontsize=13, fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)
    st.pyplot(fig)
    plt.close(fig)


# --- DONNÉES : les répondants en emploi de 2026 (chargés une seule fois grâce au cache de ui.py).
respondents = ui.get_respondents(2026)

# ---------------------------------------------------------------- filters (sidebar)
# Filtre « Countries » (tous pays / France), partagé par toutes les pages.
# `version` est un compteur mis dans la clé de chaque widget : quand on clique sur « Reset filters »,
# il augmente, les widgets ont de nouvelles clés et reviennent donc à leur valeur par défaut.
countries, version = ui.shared_filters()
# Tout ce qui est dans ce bloc apparaît dans la barre latérale (les filtres).
with st.sidebar:
    # Filtre 1 : la famille. Par défaut (index=0) : les assistants de code.
    family = st.radio("Family", [tools.ASSISTANTS, tools.VENDORS], index=0, key=f"family_{version}",
                      help=FAMILY_HELP)
    # Filtre 2 : combien d'outils on dessine dans le graphique principal (de 3 à 20, 10 par défaut).
    shown = st.slider("Number of tools shown", min_value=3, max_value=20, value=10, key=f"shown_{version}",
                      help="How many of the most used tools the key figure of the first tab draws. The Explore "
                           "tab always shows every tool with enough users.")
    # Filtre 3 : la taille de l'organisation. Liste vide = pas de filtre = toutes les tailles (c'est le défaut).
    org_sizes = st.multiselect(
        "Organisation size", options=list(common.ORG_SIZE_GROUPS), default=[], key=f"org_sizes_{version}",
        placeholder="Empty selection = all sizes",
        help="Number of employees of the organisation, in four groups: " + " · ".join(common.ORG_SIZE_GROUPS)
             + ". Freelancers count in Fewer than 20. Respondents who answered \"I don’t know\" are in no group.")
    # Bouton « Reset filters » : remet tout à zéro, Countries compris.
    ui.reset_button()

    # Petit texte qui explique l'axe, la source des données, et rappelle que ce sont des volontaires d'une enquête en ligne.
    st.subheader("About this axis")
    st.write("Which coding assistants and which model vendors should be shortlisted? The two questions were "
             "shown to respondents whether or not they use AI tools: the respondents counted are those who "
             "answered at least one of their columns (used, wanted next, admired).")
    st.caption("Source: Stack Overflow Developer Survey 2026 (2025 for the comparison). The respondents are "
               "volunteers who answered an online survey: the shares describe them, not everyone who works "
               "in software.")

# --- CALCULS (faits dans logic/, jamais ici) ---
# 1) On applique les filtres (pays, taille d'organisation).
# 2) tool_table calcule, pour chaque outil : qui l'a utilisé, qui le veut, qui veut le garder ;
#    n = nombre de répondants qui ont répondu à la question (la base de calcul des parts).
# 3) finding_summary en tire les chiffres du constat : outil le plus utilisé, le plus voulu, le deuxième.
selection = common.filter_respondents(respondents, countries, org_sizes)
table, n = tools.tool_table(selection, family)
summary = tools.finding_summary(table, n)
noun, question = NOUN[family], QUESTION[family]
# Vue par défaut = aucun filtre touché ET famille « assistants » : c'est la seule où l'on affiche le titre-message fixe.
is_default = countries == common.ALL_COUNTRIES and not org_sizes and family == tools.ASSISTANTS

# ---------------------------------------------------------------- header
# The title only claims what the current selection supports.
# Choix du titre. Il ne dit que ce que la sélection permet de dire :
# - moins de 100 répondants : on le dit, on n'affirme rien ;
# - vue par défaut : le titre-message (CLAIM) ;
# - autre sélection où l'écart tient (au moins 1,5 fois) : même phrase, avec les chiffres de la sélection ;
# - sinon : un titre neutre qui ne prétend rien.
if n < common.MIN_RESPONDENTS:
    title = f"{family}: too few respondents in this selection"
elif is_default:
    title = CLAIM
elif tools.claim_holds(summary):
    title = (f"In this selection, {summary['most_wanted'][0]} is the {noun} respondents most want to use next "
             f"({ui.percent(summary['most_wanted'][1], n, 0)}), ahead of {summary['second_wanted'][0]} "
             f"({ui.percent(summary['second_wanted'][1], n, 0)})")
else:
    title = DESCRIPTIVE_TITLE[family]
st.title(title)

# Construction des textes de légende : on y nomme exactement la population comptée
# (« répondants en emploi, vivant en France, qui ont répondu à la question … »).
scope = []
if org_sizes:
    scope.append("organisation size " + ", ".join(org_sizes))
living = f" living in {countries}" if countries != common.ALL_COUNTRIES else ""
filters_text = " (" + "; ".join(scope) + ")" if scope else ""
who = "Respondents in work" + living + filters_text
who_answered = f"{who} who answered the {question}"
# Légende sous le titre : qui, quelle année, n = nombre de répondants, et le rappel « volontaires ».
ui.population_caption(who_answered, 2026, n, note="source: Stack Overflow Developer Survey 2026")

# Les quatre onglets de la page.
finding, explore, compare, data_tab = st.tabs(["The finding", "Explore", "Compare with 2025", "Data"])

# The tabs are filled in this order because the finding tab can end the run (see ui.require_minimum):
# the others must already be drawn.
# ---------------------------------------------------------------- tab 2: explore
# ===== ONGLET EXPLORE : parmi les utilisateurs d'un outil, quelle part veut le garder ? =====
with explore:
    st.subheader(f"Which {noun}s keep their users")
    # keep_table garde les outils qui ont au moins 100 utilisateurs, triés par part décroissante,
    # et compte (left_out) ceux qu'elle écarte parce qu'ils ont moins de 100 utilisateurs.
    kept, left_out = tools.keep_table(table)
    # Aucun outil n'a assez d'utilisateurs : on le dit au lieu de dessiner un graphique trompeur.
    if kept.empty:
        st.info(f"No {noun} has at least {common.MIN_RESPONDENTS} users among the respondents who answered the "
                f"{question} with these filters: nothing is drawn. Widen the filters or reset them.")
    else:
        keep_bars(kept["tool"].tolist(), kept["keep_share"].tolist(), kept["used_users"].tolist(),
                  f"Share of each {noun}'s users who want to use it next: {kept.loc[0, 'tool']} leads with "
                  f"{ui.percent(kept.loc[0, 'keep_share'], kept.loc[0, 'used_users'], 0)}")
    # La légende rappelle la définition de « admired » (utilisé ET voulu) et combien d'outils ont été écartés.
    ui.population_caption(f"{who_answered}; each bar counts only the respondents who used its tool", 2026, n,
                          note="the survey's own \"admired\": used in the past year AND wanted next · "
                               f"{left_out} {noun}s with fewer than {common.MIN_RESPONDENTS} users are left out")

# ---------------------------------------------------------------- tab 3: compare with 2025
# ===== ONGLET COMPARE WITH 2025 (fournisseurs de modèles seulement) =====
# `comparison` reste None tant que la comparaison n'est pas calculée ; l'onglet Data s'en sert.
comparison = None
with compare:
    # Bascule éteinte par défaut : le fichier 2025 (141 Mo) n'est lu que si le lecteur le demande.
    compare_on = st.toggle("Compare with the 2025 survey", value=False, key=f"compare_{version}",
                           help="Off by default: the 2025 file (141 MB) is only read when you ask. The same "
                                "filters are applied to both years. Model vendors only.")
    # On explique honnêtement la limite : en 2025 la question était filtrée, en 2026 non.
    # On compare donc ceux qui ont cité au moins un modèle utilisé : la population la plus proche, pas une population identique.
    if family == tools.VENDORS:
        st.info("**The closest common population, not an identical one.** In 2025 the model question was shown to "
                "respondents who answered Yes to \"did you use or integrate specific LLMs to power your development "
                "tools or applications in the last year\" (a few who skipped that question answered it too); those "
                "who answered No never saw it. In 2026 nothing gates the question. Both years are therefore counted "
                "among the respondents who named at least one model they used in the past year, but the 2025 gate "
                "has no 2026 counterpart (docs/HARMONISATION.md, section 4). The wording also differs (2025: "
                "\"development work\", 2026: \"work\"), and the 2025 list names model families, not vendors.")
    # Trois cas : ce n'est pas la bonne famille (message), la bascule est éteinte (invitation), la bascule est allumée (on calcule).
    if family != tools.VENDORS:
        st.caption("The comparison exists for model vendors only: the 2025 survey did not ask about coding "
                   "assistants and agents in the same way. Choose \"Model vendors\" in the Family filter.")
    elif not compare_on:
        st.caption("Turn it on to compare the share of respondents who used each vendor in 2025 and 2026.")
    else:
        # On applique les MÊMES filtres (pays, taille) à 2025 qu'à 2026, puis compare_vendors fait la comparaison.
        selection_2025 = common.filter_respondents(ui.get_respondents(2025), countries, org_sizes)
        comparison = tools.compare_vendors(selection, selection_2025)
        compared, n_2026, n_2025 = comparison
        # Règle des 100 répondants : si l'une des deux années est trop petite, on ne dessine rien.
        if min(n_2026, n_2025) < common.MIN_RESPONDENTS:
            st.warning(f"Too few respondents named a model they used in one of the years (2026: {n_2026:,}, "
                       f"2025: {n_2025:,}): nothing is drawn. Widen the filters or reset them.")
        else:
            two_series_bars(compared["vendor"].tolist(), compared["share_2025"].tolist(),
                            compared["share_2026"].tolist(), ("2025", "2026"),
                            "Share of respondents who used each model vendor, in 2025 and in 2026",
                            (ui.GREY, ui.ACCENT), "Share of respondents who named at least one model they used")
            ui.population_caption(f"{who}, who named at least one model vendor they used", "2025 and 2026",
                                  min(n_2026, n_2025),
                                  note=f"n = {n_2026:,} in 2026 and {n_2025:,} in 2025; vendors present in both years")
            # Les notes sur Anthropic et Microsoft : leurs hausses viennent en partie de la liste 2025, pas seulement du marché.
            for row in compared[compared["note"] != ""].itertuples():
                st.caption(f"**{row.vendor}.** {row.note}")
            st.caption("The volunteers who answer change from one year to the next: a difference is a "
                       "difference between two groups of respondents, not proof of a change among everyone who "
                       "works in software.")

# ---------------------------------------------------------------- tab 4: data
# ===== ONGLET DATA : les tableaux derrière chaque graphique, avec leur n =====
with data_tab:
    # A share under the minimum is blanked here as in the figures; the counts stay.
    st.subheader(f"Each {noun}: used, wanted next, kept")
    # Les parts sous 100 répondants sont laissées vides (NaN) ici comme dans les graphiques ; les décomptes restent affichés.
    st.dataframe(table.assign(used_share=table["used_share"] if n >= common.MIN_RESPONDENTS else float("nan"),
                              want_share=table["want_share"] if n >= common.MIN_RESPONDENTS else float("nan"),
                              keep_share=table["keep_share"].where(table["enough"])),
                 hide_index=True,
                 column_config={"tool": "Tool", "used_users": "Respondents who used it",
                                "used_share": st.column_config.NumberColumn("Used in the past year", format="percent"),
                                "want_users": "Respondents who want it next",
                                "want_share": st.column_config.NumberColumn("Want it next", format="percent"),
                                "kept_users": "Used and want it next",
                                "keep_share": st.column_config.NumberColumn("Users who want to keep it", format="percent"),
                                "enough": f"At least {common.MIN_RESPONDENTS} users"})
    ui.population_caption(who_answered, 2026, n,
                          note="used and wanted shares are among these respondents; the share of users who want to "
                               f"keep a tool is among its users and left blank under {common.MIN_RESPONDENTS} of them")

    st.subheader("Model vendors in 2025 and 2026")
    # Le tableau de comparaison n'existe que si la bascule de l'onglet Compare est allumée.
    if comparison is None:
        st.caption("Turn on the comparison in the tab \"Compare with 2025\", with the family \"Model vendors\", "
                   "to see its table here.")
    else:
        compared, n_2026, n_2025 = comparison
        enough = min(n_2026, n_2025) >= common.MIN_RESPONDENTS
        st.dataframe(compared.assign(share_2026=compared["share_2026"] if n_2026 >= common.MIN_RESPONDENTS else float("nan"),
                                     share_2025=compared["share_2025"] if n_2025 >= common.MIN_RESPONDENTS else float("nan"),
                                     change=compared["change"] if enough else float("nan")),
                     hide_index=True,
                     column_config={"vendor": "Vendor", "users_2026": "Respondents 2026", "users_2025": "Respondents 2025",
                                    "share_2026": st.column_config.NumberColumn("Share 2026", format="percent"),
                                    "share_2025": st.column_config.NumberColumn("Share 2025", format="percent"),
                                    "change": st.column_config.NumberColumn("Change, 2026 minus 2025", format="percent"),
                                    "note": "Note"})
        ui.population_caption(f"{who}, who named at least one model vendor they used", "2025 and 2026",
                              min(n_2026, n_2025), note=f"n = {n_2026:,} in 2026 and {n_2025:,} in 2025")

# ---------------------------------------------------------------- tab 1: the finding
# ===== ONGLET THE FINDING (rempli en dernier) =====
# ui.require_minimum peut arrêter toute la page (st.stop) : on a donc rempli les autres onglets avant.
with finding:
    # Moins de 100 répondants : avertissement et arrêt de la page, aucun chiffre n'est affiché.
    ui.require_minimum(n, f"the {question}")

    # Trois chiffres clés : nombre de répondants, outil le plus utilisé, outil le plus voulu.
    c1, c2, c3 = st.columns(3)
    c1.metric("Answered the question", f"{n:,}",
              help=f"Respondents in work who answered the {question} (at least one column filled), after the filters.")
    most_used_name, most_used_share = summary["most_used"]
    most_wanted_name, most_wanted_share = summary["most_wanted"]
    c2.metric(f"Most used: {most_used_name}", ui.percent(most_used_share, n),
              help=f"Share of respondents who used it in the past year, among those who answered the {question}.")
    c3.metric(f"Most wanted next: {most_wanted_name}", ui.percent(most_wanted_share, n),
              help=f"Share of respondents who want to use it next, among those who answered the {question}.")
    ui.population_caption(who_answered, 2026, n,
                          note="the shares are among these respondents; one who ticked nothing in a column counts "
                               "as not using, or not wanting, the tool")

    # Graphique principal : les `shown` outils les plus utilisés, « utilisé » (gris) à côté de « voulu » (rouge).
    drawn = tools.most_used(table, shown)
    # the title may only name tools that are drawn
    # Le titre du graphique n'a le droit de nommer que des outils réellement dessinés (correction faite par le groupe).
    if tools.claim_holds(summary) and {summary["most_wanted"][0], summary["second_wanted"][0]} <= set(drawn["tool"]):
        figure_title = (f"{summary['most_wanted'][0]} is wanted next by {ui.percent(summary['most_wanted'][1], n, 0)} "
                        f"of respondents, {summary['second_wanted'][0]} by {ui.percent(summary['second_wanted'][1], n, 0)}")
    else:
        figure_title = f"Used in the past year and wanted next, for the most used {noun}s"
    two_series_bars(drawn["tool"].tolist(), drawn["used_share"].tolist(), drawn["want_share"].tolist(),
                    ("Used in the past year", "Want to use next"), figure_title, (ui.GREY, ui.ACCENT),
                    "Share of respondents who answered the question")
    ui.population_caption(who_answered, 2026, n,
                          note=f"the {len(drawn)} most used {noun}s, most used first; \"Other, please specify\" "
                               "is not listed")

    # Encadré « Et en France ? » : on refait le calcul sur les répondants vivant en France (mêmes filtres de taille)
    # et on n'écrit un chiffre que s'il y a au moins 100 répondants.
    if countries == common.ALL_COUNTRIES:
        france_table, n_france = tools.tool_table(common.filter_respondents(respondents, "France", org_sizes), family)
        france = tools.finding_summary(france_table, n_france)
        if n_france >= common.MIN_RESPONDENTS:
            used_text = f"{ui.percent(france['most_used'][1], n_france)} used it"
            wanted_text = f"{ui.percent(france['most_wanted'][1], n_france)} want it next"
            # La phrase change selon que le même outil est en tête des deux classements (utilisé et voulu) ou non.
            if france["most_used"][0] == france["most_wanted"][0]:
                ranking = f"{france['most_used'][0]} is both the most used and the most wanted next ({used_text}, {wanted_text})"
            else:
                ranking = (f"{france['most_wanted'][0]} is the most wanted next "
                           f"({ui.percent(france['most_wanted'][1], n_france)}) and {france['most_used'][0]} the most "
                           f"used ({ui.percent(france['most_used'][1], n_france)})")
            st.info(f"**And in France?** Among the {n_france:,} respondents in work living in France{filters_text} "
                    f"who answered the {question}, {ranking}. This sample is enough for the leading tools, "
                    "not for most of the smaller ones.")
        else:
            st.info(f"Only {n_france:,} respondents living in France answered the {question} with these "
                    "filters: no figure is given for France.")
