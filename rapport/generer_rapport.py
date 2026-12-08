"""Génère le rapport scientifique de six pages depuis les données du dépôt."""

import sys
from math import comb
from pathlib import Path
from textwrap import wrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "Visuels_oral"))
from generer_visuels import BLEU, CORAIL, ENCRE, TEXTE, VERT, carte, chiffres_fr, position_demo, position_source
from audit_resilience import auditer
from simulation_sociale import chemin_temoin, ponts
from sujet2_social_A_COMPLETER import calculer_centralites, comparer_top5, construire_graphe, detecter_communautes


def page(numero, titre, sous_titre):
    fig = plt.figure(figsize=(8.27, 11.69), facecolor="white")
    fig.text(.085, .957, "MAILLAGE  /  RAPPORT DU GROUPE 02", color=VERT, weight="bold", fontsize=9)
    fig.text(.085, .905, titre, color=ENCRE, weight="bold", fontsize=23)
    fig.text(.087, .873, sous_titre, color=TEXTE, fontsize=11)
    fig.add_artist(plt.Line2D([.086, .914], [.052, .052], transform=fig.transFigure, color="#b4c8ce"))
    fig.text(.086, .032, "M2 IA  ·  Théorie des graphes  ·  2026–2027", color=TEXTE, fontsize=8)
    fig.text(.914, .032, f"{numero} / 6", color=TEXTE, fontsize=8, ha="right")
    return fig


def titre_section(fig, y, titre):
    fig.text(.086, y, titre, color=BLEU, weight="bold", fontsize=13, va="top")


def paragraphe(fig, y, texte, *, taille=10.4):
    lignes = wrap(texte, width=92 if taille > 9.5 else 108, break_long_words=False, break_on_hyphens=False)
    fig.text(.086, y, "\n".join(lignes), va="top", fontsize=taille, color=ENCRE, linespacing=1.48)
    return y - .0195 * len(lignes) - .016


def bloc(fig, y, titre, *paragraphes):
    titre_section(fig, y, titre)
    y -= .031
    for texte in paragraphes:
        y = paragraphe(fig, y, texte)
    return y - .013


def legende(fig, y, contenu):
    paragraphe(fig, y, contenu, taille=9)


def tableau(fig, y, titre, entetes, lignes, largeurs):
    titre_section(fig, y, titre)
    hauteur = .034 * (len(lignes) + 1)
    axe = fig.add_axes([.086, y - .031 - hauteur, .828, hauteur])
    axe.axis("off")
    table = axe.table(cellText=lignes, colLabels=entetes, colWidths=largeurs, cellLoc="left", bbox=[0, 0, 1, 1])
    table.auto_set_font_size(False)
    table.set_fontsize(9.2)
    for (rang, _), cellule in table.get_celld().items():
        cellule.set_linewidth(.55)
        cellule.set_edgecolor("#d3e2e5")
        cellule.set_facecolor("#e1eef0" if rang == 0 else "#f5f8f8" if rang % 2 else "white")
        cellule.get_text().set_color(ENCRE)
        if rang == 0:
            cellule.get_text().set_weight("bold")
    return y - .031 - hauteur - .025


def tailles(graphe):
    return sorted(map(len, nx.connected_components(graphe)), reverse=True)


def retirer(graphe, *liens):
    apres = graphe.copy()
    apres.remove_edges_from(liens)
    return apres


def rapport():
    graphe, noeuds = construire_graphe()
    demo, _ = construire_graphe("g2_social_demo_liens.csv", "g2_social_demo_noeuds.csv")
    centralites = calculer_centralites(graphe, noeuds)
    top_inter, top_degre, _ = comparer_top5(centralites)
    _, croise, _, modularite = detecter_communautes(graphe, centralites.copy())
    position = position_source(graphe)
    lien_pont = ("S08", "S09")
    lien_interne = ("S09", "S16")
    apres_pont = retirer(graphe, lien_pont)
    apres_interne = retirer(graphe, lien_interne)
    total = comb(len(graphe), 2)
    audit = {horizon: auditer(graphe, horizon) for horizon in (1, 2)}
    demo_reference, demo_candidats = auditer(demo, 2)
    reference, candidats = audit[1]
    optimum = candidats[0]
    interne = next(p for p in candidats if p.lien_ajoute == ("S01", "S03"))
    nom_optimum = "–".join(optimum.lien_ajoute)
    nb_paires_perdues = total - reference.paires_pire_cas

    fig = page(1, "Connexité d’un réseau social", "Sujet 2  ·  Analyse structurelle et simulation de ruptures")
    y = bloc(fig, .821, "1. Problématique et objectif",
             "Quels comptes et quels liens maintiennent la connexité entre les groupes d’un réseau social fictif ? "
             "Nous cherchons à repérer les points fragiles, à mesurer les conséquences d’une rupture et à déterminer où un seul nouveau lien apporte le plus de protection.",
             "Maillage est le prototype produit qui accompagne l’analyse. Une personne chargée d’organiser les échanges entre groupes peut comparer des plans de renfort et rejouer le pire cas sur la carte.")
    y = bloc(fig, y, "2. Modèle et données",
             "Le réseau est un graphe simple G = (V, E). V contient les comptes fictifs, y compris les comptes éventuellement isolés. E contient les relations mutuelles, modélisées par des arêtes non orientées. "
             "Les liens n’ont ni poids ni date. La longueur d’un chemin s’exprime en nombre de liens parcourus.",
             "Les sommets sont chargés avant les arêtes. Le champ communaute_simulee décrit la génération des données. Nous utilisons cet attribut pour la couleur des figures et pour comparer les partitions après détection.")
    y = tableau(fig, y, "Jeux de données utilisés", ["Jeu", "Comptes", "Liens", "Rôle"], [
        ["Réseau du sujet", str(len(graphe)), str(graphe.number_of_edges()), "Analyse de référence"],
        ["Deux liaisons", str(len(demo)), str(demo.number_of_edges()), "Détour et double rupture"],
    ], [.28, .15, .12, .45])
    paragraphe(fig, y, "Le réseau du sujet provient de g2_social_noeuds.csv et g2_social_liens.csv. Le réseau de démonstration utilise g2_social_demo_noeuds.csv et g2_social_demo_liens.csv. "
                        "Il réunit deux groupes complets de quatre comptes reliés par A1–B1 et A2–B2.")
    yield fig

    fig = page(2, "Mesures et algorithmes", "Les indicateurs distinguent voisinage, rôle de passage et coupure.")
    y = bloc(fig, .821, "3. Connexité et centralités",
             "Nous calculons les composantes connexes et la densité 2m / [n(n−1)], où n désigne le nombre de comptes et m le nombre de liens. Le degré compte les voisins. La centralité de degré rapporte ce nombre à n−1.",
             "L’intermédiarité d’un compte v agrège, pour les paires non ordonnées de comptes distincts de v, la fraction de plus courts chemins qui passent par v. Nous normalisons la somme par le nombre de paires possibles hors de v.",
             "Un pont est un lien dont la suppression augmente le nombre de composantes. Un point d’articulation est un compte dont la suppression, avec ses liens incidents, augmente ce même nombre. Les trois calculs de centralité, les ponts et les articulations utilisent NetworkX.")
    y = bloc(fig, y, "4. Comparaison et contrôle",
             "Nous comparons le degré à l’intermédiarité, puis une rupture de pont à une rupture de lien interne. Chaque essai part d’une copie du réseau intact. Nous observons les tailles des composantes et, lorsque le graphe reste connexe, la variation des distances.",
             "La détection de communautés utilise Louvain avec une graine de 42 ainsi que la modularité gloutonne. Les algorithmes s’appuient uniquement sur la topologie. La modularité et un tableau croisé servent à comparer les résultats.")
    carte(fig, [.085, .127, .83, .206], graphe, position, marquer=True, petit=True)
    legende(fig, .113, "Figure 1. Réseau initial. Les couleurs représentent les groupes simulés, le pointillé rouge signale un pont et un contour rouge signale un point d’articulation.")
    yield fig

    fig = page(3, "Les comptes qui relient les groupes", "Le réseau initial forme une seule composante.")
    y = bloc(fig, .821, "5. Structure et classement",
             f"Le réseau du sujet compte {len(graphe)} sommets et {graphe.number_of_edges()} liens. Sa densité est de {chiffres_fr(nx.density(graphe),4)}. Son diamètre atteint {nx.diameter(graphe)} sauts et sa distance moyenne est de "
             f"{chiffres_fr(nx.average_shortest_path_length(graphe),4)} sauts. Le clustering moyen est nul, en cohérence avec l’absence de triangles.")
    top = [
        [str(i + 1), inter.node, str(inter.degre), chiffres_fr(inter.centralite_intermediarite, 4), degre.node]
        for i, (inter, degre) in enumerate(zip(top_inter.itertuples(), top_degre.itertuples(), strict=True))
    ]
    y = tableau(fig, y, "Top 5 et comparaison des critères",
                ["Rang", "Par intermédiarité", "Degré", "Intermédiarité", "Par degré"], top,
                [.10, .25, .13, .25, .27])
    y = paragraphe(fig, y, "L’intermédiarité est le critère principal, car la question porte sur la connexion entre groupes. "
                          "S16 se classe deuxième par intermédiarité avec trois voisins, devant S17 qui en a quatre. "
                          "Les ex æquo sont départagés par l’autre critère, puis par l’identifiant du compte.")
    y = bloc(fig, y, "6. Validation sur le graphe",
             "Les ponts sont S08–S09 et S16–S17. Les quatre points d’articulation sont S08, S09, S16 et S17. "
             "L’essai indépendant de chacun des 34 retraits confirme que seuls ces deux liens fragmentent le réseau.",
             "Contrôle manuel de l’intermédiarité : pour S08, les 7 × 16 = 112 paires de part et d’autre du pont qui excluent S08 passent toutes par lui. "
             "La borne est donc 112 / 253 ≈ 0,4427, en accord avec le score mesuré de 0,4480. "
             "Pour S09, le même raisonnement donne 120 / 253 ≈ 0,4743, inférieur au score mesuré de 0,5652.")
    paragraphe(fig, y, f"Louvain et la modularité gloutonne donnent trois communautés de huit comptes. "
                        f"La modularité vaut {chiffres_fr(modularite,4)} et le tableau croisé associe les {int(croise.iloc[:, 1:].to_numpy().diagonal().sum())} comptes aux blocs simulés correspondants.")
    yield fig

    fig = page(4, "Deux effets d’une rupture", "Une panne peut séparer des comptes ou allonger leurs trajets.")
    for x, etiquette in ((.09, "Avant retrait"), (.53, "Après le retrait de S08–S09")):
        fig.text(x, .802, etiquette, color=BLEU, fontsize=10, weight="bold")
    carte(fig, [.082, .64, .39, .142], graphe, position, comp=True, petit=True)
    carte(fig, [.523, .64, .39, .142], apres_pont, position, comp=True, petit=True, ruptures=[lien_pont])
    legende(fig, .628, "Figure 2. Le réseau passe de 24 comptes connectés à des composantes de 16 et 8. La croix rouge indique le lien supprimé. Les couleurs de ce visuel indiquent les composantes.")
    y = paragraphe(fig, .568, f"La rupture du pont laisse {nb_paires_perdues} paires sans chemin, soit {chiffres_fr(100 * nb_paires_perdues / total,1)} % des {total} paires. "
                             f"Le retrait de S09–S16 maintient les {len(graphe)} comptes dans une composante, mais fait passer le diamètre de {nx.diameter(graphe)} à {nx.diameter(apres_interne)} et le nombre de ponts de {len(ponts(graphe))} à {len(ponts(apres_interne))}. "
                             "La seule connexité masque donc une fragilisation après un retrait.")
    premier, second = ("A1", "B1"), ("A2", "B2")
    demo1, demo2 = retirer(demo, premier), retirer(demo, premier, second)
    y = tableau(fig, y, "Deuxième réseau · trajet témoin A1 vers B1", ["État", "Composantes", "Plus court chemin"], [
        ["Graphe intact", str(tailles(demo)), "A1 → B1 (1 saut)"],
        ["Retrait A1–B1", str(tailles(demo1)), " → ".join(chemin_temoin(demo1, *premier)) + " (3 sauts)"],
        ["Puis retrait A2–B2", str(tailles(demo2)), "Aucun chemin"],
    ], [.32, .20, .48])
    for i, (etat, ruptures) in enumerate(((demo, ()), (demo1, (premier,)), (demo2, (premier, second)))):
        carte(fig, [.084 + .283 * i, .158, .256, .108], etat, position_demo(), petit=True,
              chemins=chemin_temoin(etat, *premier) or (), ruptures=ruptures)
    legende(fig, .145, "Figure 3. De gauche à droite, le réseau intact, le détour après une rupture et la séparation après deux ruptures. Le vert indique le trajet sélectionné.")
    yield fig

    fig = page(5, "L’audit de résilience Maillage", "Optimiser le choix d’un seul lien en tenant compte du pire cas.")
    y = bloc(fig, .821, "7. Méthode de décision",
             "Une paire reste joignable quand ses deux comptes appartiennent à la même composante. Le score d’un état est la somme de s(s−1)/2 sur les composantes de taille s. "
             "Le score garanti d’un plan est le minimum observé sur toutes les suppressions simultanées d’un ou deux liens, selon l’horizon choisi.",
             "Chaque liaison absente est candidate. Si elle survit, elle peut fusionner deux composantes de tailles a et b, ce qui ajoute a × b paires joignables. Si elle est retirée, le score est celui de la panne restante sur le graphe initial. "
             f"Cette décomposition évite de recomposer chaque graphe renforcé pour chaque panne. Sur le réseau du sujet, l’audit compare {len(candidats)} candidats.")
    y = tableau(fig, y, "Une rupture sur le réseau du sujet", ["Plan", "Lien ajouté", "Paires garanties", "Retraits testés"], [
        ["Sans ajout", "—", f"{reference.paires_pire_cas} / {total}", str(reference.scenarios_testes)],
        ["Ajout intérieur", "S01–S03", f"{interne.paires_pire_cas} / {total}", str(interne.scenarios_testes)],
        ["Plan conseillé", nom_optimum, f"{optimum.paires_pire_cas} / {total}", str(optimum.scenarios_testes)],
    ], [.28, .23, .25, .24])
    y = paragraphe(fig, y, f"Le renfort {nom_optimum} ferme un cycle entre les trois groupes et rend les deux ponts redondants. "
                          "Il maximise la garantie à une rupture. En cas d’égalité pour deux ruptures, l’audit privilégie la garantie à une rupture, puis la connexité intacte et l’ordre des identifiants.")
    y = tableau(fig, y, "Deux ruptures simultanées", ["Réseau", "Sans ajout", "Meilleur renfort"], [
        ["Réseau du sujet", f"{audit[2][0].paires_pire_cas} / {total}", f"{audit[2][1][0].paires_pire_cas} / {total}"],
        ["Deux liaisons", f"{demo_reference.paires_pire_cas} / 28", f"{demo_candidats[0].paires_pire_cas} / 28"],
    ], [.38, .31, .31])
    paragraphe(fig, y, "L’interface affiche les liens retirés dans le pire cas, permet de le rejouer sur la carte et exporte les plans en CSV. Les tests comparent les calculs optimisés à une énumération directe sur des petits graphes.")
    yield fig

    fig = page(6, "Discussion et conclusion", "Le résultat est une garantie structurelle sur les scénarios étudiés.")
    y = bloc(fig, .821, "8. Limites et interprétation",
             "Les comptes et les liens sont fictifs. L’absence de poids, de sens et de chronologie empêche d’estimer la fréquence des échanges ou la probabilité d’une panne. "
             "Les communautés simulées décrivent les blocs construits pour cet exercice. La concordance des partitions vaut seulement pour ces données.",
             "Le budget attribue un coût identique aux liens candidats. Un ajout utile dans ce modèle peut être impossible ou coûteux sur le terrain. La garantie donne un nombre de paires encore joignables. Elle ne mesure ni les délais, ni la capacité, ni la tolérance aux suppressions de comptes.")
    y = bloc(fig, y, "9. Conclusion",
             "Les deux ponts et leurs quatre comptes d’extrémité expliquent la fragilité du réseau du sujet. Le scénario de lien interne et le deuxième graphe montrent deux effets supplémentaires : la création de nouveaux ponts et l’allongement d’un trajet.",
             f"À budget égal, ajouter {nom_optimum} offre une garantie de {optimum.paires_pire_cas} paires pour une rupture, contre {interne.paires_pire_cas} pour l’ajout intérieur. "
             "La garantie à deux ruptures révèle la limite d’un renfort unique sur le réseau du sujet.")
    y = bloc(fig, y, "10. Sources et reproduction",
             "Sources : Énoncé du projet Graphes M2 IA 2026–2027, sujet Réseau social. Les CSV du sujet proviennent du kit de démarrage et le réseau Deux liaisons est un cas pédagogique construit par l’équipe.",
             f"Outils utilisés : Python {sys.version_info.major}.{sys.version_info.minor}, NetworkX {nx.__version__}, pandas {pd.__version__}, Matplotlib {matplotlib.__version__} et Tkinter. "
             "Le README décrit l’installation, l’interface et la régénération des résultats. Les quatre CSV et les tests sont fournis.")
    for commande in (
        "python -m pip install -r requirements.txt",
        "python codes/sujet2_social_A_COMPLETER.py",
        "python -m unittest discover -s tests",
        "python codes/interface_sociale.py",
    ):
        fig.text(.09, y, commande, va="top", fontsize=9, family="monospace", color=BLEU)
        y -= .023
    yield fig


def main():
    cible = Path(__file__).with_name("Rapport_Groupe02.pdf")
    with PdfPages(cible, metadata={"Title": "Maillage · Rapport du groupe 02", "Author": "Groupe 02"}) as pdf:
        for figure in rapport():
            pdf.savefig(figure)
            plt.close(figure)
    print(cible)


if __name__ == "__main__":
    main()
