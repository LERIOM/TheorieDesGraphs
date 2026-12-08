"""Reconstruit le support technique de présentation à partir des CSV du projet."""

import argparse
import sys
from itertools import combinations
from math import cos, pi, sin
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch

DESTINATION = Path(__file__).resolve().parent
sys.path.insert(0, str(DESTINATION.parent / "codes"))
from simulation_sociale import chemin_temoin, ponts
from sujet2_social_A_COMPLETER import calculer_centralites, comparer_top5, construire_graphe, detecter_communautes


FOND = "#f4f7f7"
ENCRE = "#102837"
TEXTE = "#425c67"
BLEU = "#23719a"
VERT = "#158274"
VIOLET = "#6b5794"
CORAIL = "#b93847"
PALE = "#e5eef0"
LIGNE = "#a9bac1"
COULEURS = [BLEU, VERT, VIOLET]

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "text.color": ENCRE,
    "axes.labelcolor": TEXTE,
    "axes.edgecolor": LIGNE,
    "xtick.color": TEXTE,
    "ytick.color": TEXTE,
    "pdf.fonttype": 42,
})


def texte(fig, x, y, contenu, taille=16, couleur=TEXTE, gras=False, **kwargs):
    fig.text(x, y, contenu, fontsize=taille, color=couleur, weight="bold" if gras else "normal",
             va="center", **kwargs)


def bande(fig, x, y, largeur, hauteur, couleur="white"):
    fig.add_artist(FancyBboxPatch(
        (x, y), largeur, hauteur, transform=fig.transFigure,
        boxstyle="round,pad=0.005,rounding_size=0.014",
        facecolor=couleur, edgecolor="none", zorder=-1,
    ))


def diapo(titre, sous_titre, source="Réseau du sujet · 24 comptes fictifs"):
    fig = plt.figure(figsize=(16, 9), facecolor=FOND)
    texte(fig, .055, .943, "THÉORIE DES GRAPHES   /   GROUPE 2", 12, VERT, True)
    texte(fig, .055, .874, titre, 36, ENCRE, True)
    texte(fig, .057, .810, sous_titre, 17)
    texte(fig, .057, .047, source, 11)
    return fig


def bas(fig, contenu, couleur=ENCRE):
    bande(fig, .055, .087, .89, .087, PALE)
    texte(fig, .075, .13, contenu, 16, couleur, True)


def stat(fig, x, y, largeur, valeur, libelle, couleur=VERT, taille=38):
    bande(fig, x, y, largeur, .132)
    texte(fig, x + .019, y + .087, str(valeur), taille, couleur, True)
    texte(fig, x + .020, y + .034, libelle, 14)


def taille_comp(graphe):
    return sorted(map(len, nx.connected_components(graphe)), reverse=True)


def paire(lien):
    return tuple(sorted(lien))


def sans_lien(graphe, *liens):
    copie = graphe.copy()
    copie.remove_edges_from(liens)
    return copie


def position_source(graphe):
    groupes = nx.get_node_attributes(graphe, "communaute_simulee")
    # Les extrémités des deux ponts sont placées face à face.
    angles = {
        1: [1, 2, 3, 4, 5, 6, 7, 0],
        2: [4, 3, 2, 1, 7, 6, 5, 0],
        3: [4, 3, 2, 1, 0, 7, 6, 5],
    }
    positions = {}
    for groupe, ordre in angles.items():
        ids = sorted(n for n, valeur in groupes.items() if valeur == groupe)
        for n, index in zip(ids, ordre):
            angle = index * pi / 4
            positions[n] = (2.78 * (groupe - 1) + .94 * cos(angle), .94 * sin(angle))
    return positions


def position_demo():
    return {
        "A1": (-.8, .61), "A2": (-.8, -.61), "A3": (-1.9, .61), "A4": (-1.9, -.61),
        "B1": (.8, .61), "B2": (.8, -.61), "B3": (1.9, .61), "B4": (1.9, -.61),
    }


def carte(fig, zone, graphe, positions, *, chemins=(), ruptures=(), ajouts=(), marquer=False,
          comp=False, petit=False, important=(), comptes_retires=()):
    axe = fig.add_axes(zone)
    axe.set_axis_off()
    axe.set_aspect("equal")
    xs, ys = zip(*positions.values())
    axe.set_xlim(min(xs) - .36, max(xs) + .36)
    axe.set_ylim(min(ys) - (.80 if ajouts else .34), max(ys) + .34)
    trajet = {paire(lien) for lien in zip(chemins, chemins[1:])}
    nouveaux = {paire(lien) for lien in ajouts}
    fragiles = ponts(graphe) if marquer else set()
    articulations = (set(nx.articulation_points(graphe)) if marquer else set()) | set(important)
    couleurs = nx.get_node_attributes(graphe, "communaute_simulee")
    if comp:
        composantes = sorted(nx.connected_components(graphe), key=lambda c: min(c))
        couleurs = {n: i for i, groupe in enumerate(composantes, 1) for n in groupe}

    def ligne(lien, couleur, largeur, style="-", alpha=1):
        x, y = zip(*(positions[n] for n in lien))
        axe.plot(x, y, color=couleur, lw=largeur, ls=style, alpha=alpha, solid_capstyle="round")

    for lien in sorted(map(paire, graphe.edges)):
        if lien not in trajet | nouveaux | fragiles:
            ligne(lien, LIGNE, 1.15 if petit else 1.55)
    for lien in sorted(fragiles - trajet - nouveaux):
        ligne(lien, CORAIL, 2.4, "--")
    for lien in sorted(trajet - nouveaux):
        ligne(lien, VERT, 3.2)
    for depart, arrivee in sorted(nouveaux):
        axe.annotate("", xy=positions[arrivee], xytext=positions[depart],
                     arrowprops={"arrowstyle": "-", "connectionstyle": "arc3,rad=-0.26",
                                 "color": VERT, "lw": 3.2})
    for lien in ruptures:
        ligne(lien, CORAIL, 2.5, ":", .88)
        x, y = zip(*(positions[n] for n in lien))
        axe.scatter(sum(x) / 2, sum(y) / 2, marker="x", s=68, color=CORAIL, linewidths=2, zorder=4)

    for n in comptes_retires:
        x, y = positions[n]
        axe.scatter(x, y, s=350, facecolor=FOND, edgecolor=CORAIL, linewidths=1.5, zorder=5)
        axe.text(x, y, n, ha="center", va="center", fontsize=8, color=CORAIL, weight="bold", zorder=6)

    for n in graphe:
        x, y = positions[n]
        couleur = COULEURS[(couleurs[n] - 1) % len(COULEURS)]
        axe.scatter(x, y, s=235 if petit else 430, color=couleur,
                    edgecolor=CORAIL if n in articulations else "white",
                    linewidths=2.4 if n in articulations else 1.15, zorder=5)
        axe.text(x, y, n, fontsize=7.6 if petit else 10, ha="center", va="center",
                 color="white", weight="bold", zorder=6)


def titre_carte(fig, x, haut, titre, detail):
    texte(fig, x, haut, titre, 21, ENCRE, True)
    texte(fig, x, haut - .049, detail, 14)


def chiffres_fr(nombre, decimales=2):
    return f"{nombre:.{decimales}f}".replace(".", ",")


def visuels():
    g, comptes = construire_graphe()
    demo, _ = construire_graphe("g2_social_demo_liens.csv", "g2_social_demo_noeuds.csv")
    pos, pos_demo = position_source(g), position_demo()
    df = calculer_centralites(g, comptes)
    top_inter, top_degre, _ = comparer_top5(df)
    pont = ("S08", "S09")
    interne = ("S09", "S16")
    ponts_initiaux = ponts(g)
    renfort = ("S07", "S18")
    coupe = sans_lien(g, pont)
    controle = sans_lien(g, interne)
    renforce = g.copy()
    renforce.add_edge(*renfort)
    renforce_coupe = sans_lien(renforce, pont)
    apres_compte = g.copy()
    apres_compte.remove_node("S08")
    deux_liens = (("A1", "B1"), ("A2", "B2"))
    demo_un = sans_lien(demo, deux_liens[0])
    demo_deux = sans_lien(demo, *deux_liens)
    separations = sum(not nx.has_path(coupe, u, v) for u, v in combinations(coupe, 2))
    paires = g.number_of_nodes() * (g.number_of_nodes() - 1) // 2
    essais = [sans_lien(g, lien) for lien in g.edges]
    fragmentation = sum(nx.number_connected_components(essai) > 1 for essai in essais)
    assert taille_comp(coupe) == [16, 8] and taille_comp(apres_compte) == [16, 7]
    assert taille_comp(renforce_coupe) == [24] and not ponts(renforce)
    assert taille_comp(demo_un) == [8] and nx.shortest_path_length(demo_un, "A1", "B1") == 3
    assert taille_comp(demo_deux) == [4, 4] and fragmentation == len(ponts_initiaux) == 2

    fig = diapo("Qu’est-ce qui tient le réseau ensemble ?", "Analyse de la connexité d’un réseau social synthétique")
    carte(fig, [.060, .286, .87, .458], g, pos, marquer=True)
    for i, (valeur, libelle) in enumerate(((g.number_of_nodes(), "comptes"), (g.number_of_edges(), "liens mutuels"),
                                           (len(ponts_initiaux), "ponts"))):
        stat(fig, .065 + i * .30, .116, .265, valeur, libelle)
    yield "01_question_et_reseau", fig

    fig = diapo("Des comptes et des liens mutuels", "Un graphe simple, non orienté et non pondéré construit à partir de deux CSV.")
    carte(fig, [.065, .285, .87, .435], g, pos)
    for i, (nom, couleur) in enumerate(zip(("Groupe simulé 1", "Groupe simulé 2", "Groupe simulé 3"), COULEURS)):
        texte(fig, .23 + .27 * i, .248, nom, 15, couleur, True, ha="center")
    bas(fig, f"Une composante de 24 comptes  ·  Densité {chiffres_fr(nx.density(g), 4)}  ·  Diamètre {nx.diameter(g)} sauts")
    yield "02_modelisation", fig

    fig = diapo("Même degré, rôle différent", "L’intermédiarité mesure la part des plus courts chemins qui passent par un compte.")
    axe = fig.add_axes([.09, .224, .59, .50], facecolor="white")
    points = df.sort_values(["degre", "centralite_intermediarite", "node"])
    for degre, lignes in points.groupby("degre"):
        abscisses = [degre + (i % 5 - 2) * .026 for i in range(len(lignes))]
        couleurs = [CORAIL if n in {"S16", "S14"} else BLEU for n in lignes["node"]]
        axe.scatter(abscisses, lignes["centralite_intermediarite"],
                    s=83, c=couleurs, alpha=.82, edgecolors="white", linewidths=.7, zorder=3)
    axe.set(xlim=(1.68, 4.35), ylim=(-.015, .62), xticks=[2, 3, 4],
            xlabel="Degré · nombre de voisins", ylabel="Intermédiarité normalisée")
    axe.grid(axis="y", color=PALE)
    for y, compte in ((.57, "S16"), (.34, "S14")):
        score = df.set_index("node").at[compte, "centralite_intermediarite"]
        stat(fig, .728, y, .21, chiffres_fr(score, 4), f"{compte} · 3 voisins", CORAIL, 30)
    bas(fig, "S16 et S14 ont chacun trois voisins. S16 intervient bien plus souvent entre les groupes.")
    yield "03_degre_intermediarite", fig

    fig = diapo("Le Top 5 dépend du critère", "L’intermédiarité privilégie les comptes qui relient des zones éloignées du réseau.")
    for x, titre, classement, mesure, formatter in (
        (.065, "Par intermédiarité", top_inter, "centralite_intermediarite", lambda n: chiffres_fr(n, 4)),
        (.532, "Par degré", top_degre, "degre", str),
    ):
        bande(fig, x, .235, .405, .51)
        texte(fig, x + .024, .698, titre, 22, ENCRE, True)
        for i, (_, ligne) in enumerate(classement.iterrows(), start=1):
            y = .63 - (i - 1) * .077
            couleur = CORAIL if ligne["node"] in {"S16", "S17"} else ENCRE
            texte(fig, x + .027, y, str(i), 14, TEXTE)
            texte(fig, x + .088, y, ligne["node"], 20, couleur, True)
            texte(fig, x + .365, y, formatter(ligne[mesure]), 20, couleur, True, ha="right")
    bas(fig, "S16 est 2ᵉ par intermédiarité. S17 est devant lui au classement par degré.")
    yield "04_top5_compare", fig

    fig = diapo("Deux ponts et quatre comptes pivots", "Un pont est un lien dont le retrait augmente le nombre de composantes.")
    carte(fig, [.065, .275, .87, .46], g, pos, marquer=True)
    texte(fig, .09, .235, "Pointillé rouge · pont", 15, CORAIL, True)
    texte(fig, .49, .235, "Contour rouge · point d’articulation", 15, CORAIL, True)
    bas(fig, "Ponts  S08–S09 et S16–S17     |     Articulations  S08, S09, S16 et S17")
    yield "05_ponts_et_articulations", fig

    fig = diapo("Retirer un pont sépare le réseau", "On retire S08–S09 et on conserve les positions des comptes pour comparer.")
    titre_carte(fig, .065, .690, "Avant", "Une composante de 24 comptes")
    titre_carte(fig, .535, .690, "Après le retrait", "Deux composantes de 16 et 8 comptes")
    carte(fig, [.058, .26, .415, .36], g, pos, chemins=pont, comp=True, petit=True)
    carte(fig, [.528, .26, .415, .36], coupe, pos, ruptures=[pont], comp=True, petit=True)
    bas(fig, f"{separations} paires sur {paires} perdent tout chemin, soit {chiffres_fr(100 * separations / paires, 1)} % des paires.")
    yield "06_rupture_pont_avant_apres", fig

    fig = diapo("Un réseau connecté peut devenir plus fragile", "Le retrait du lien interne S09–S16 fournit un scénario témoin.")
    scenarios = [("État initial", g), ("Retrait de S08–S09", coupe), ("Retrait de S09–S16", controle)]
    tableau = [
        ("Composantes", lambda h: str(len(taille_comp(h)))),
        ("Comptes par composante", lambda h: " + ".join(map(str, taille_comp(h)))),
        ("Ponts restants", lambda h: str(len(ponts(h)))),
        ("Plus court chemin S09 → S16", lambda h: str(nx.shortest_path_length(h, "S09", "S16")) + " saut(s)"),
    ]
    bande(fig, .058, .232, .884, .505)
    for i, (nom, _) in enumerate(scenarios):
        texte(fig, .455 + i * .193, .686, nom, 16, ENCRE, True, ha="center")
    for j, (nom, obtenir) in enumerate(tableau):
        y = .599 - j * .097
        texte(fig, .077, y, nom, 15)
        for i, (_, h) in enumerate(scenarios):
            texte(fig, .455 + i * .193, y, obtenir(h), 21, VERT if i == 2 else ENCRE, True, ha="center")
    bas(fig, f"Après le retrait de S09–S16, les 24 comptes restent ensemble et le nombre de ponts passe de {len(ponts_initiaux)} à {len(ponts(controle))}.")
    yield "07_lien_interne_scenario_temoin", fig

    fig = diapo("Que se passe-t-il si un compte disparaît ?", "La suppression d’un sommet retire aussi tous ses liens incidents.")
    titre_carte(fig, .065, .690, "Avant", "S08 relie le premier groupe au reste du réseau")
    titre_carte(fig, .535, .690, "Après le retrait de S08", "Deux composantes de 16 et 7 comptes")
    carte(fig, [.058, .26, .415, .36], g, pos, important=("S08",), comp=True, petit=True)
    carte(fig, [.528, .26, .415, .36], apres_compte, pos, comp=True, petit=True, comptes_retires=("S08",))
    bas(fig, "La suppression de S08 laisse 23 comptes. Le retrait du pont S08–S09 en laisse 24.")
    yield "08_retrait_articulation", fig

    fig = diapo("Deux liaisons offrent un détour", "Deux groupes de quatre comptes reliés par A1–B1 et A2–B2.",
                "Réseau de démonstration · 8 comptes fictifs · 14 liens")
    for i, (titre, detail, graphe, ruptures) in enumerate((
        ("État initial", "8 comptes ensemble · 1 saut", demo, ()),
        ("Un lien retiré", "8 comptes ensemble · 3 sauts", demo_un, deux_liens[:1]),
        ("Deux liens retirés", "4 + 4 comptes · aucun chemin", demo_deux, deux_liens),
    )):
        x = .059 + i * .299
        titre_carte(fig, x + .008, .689, titre, detail)
        carte(fig, [x, .255, .281, .358], graphe, pos_demo, ruptures=ruptures,
              chemins=chemin_temoin(graphe, "A1", "B1") or ())
    bas(fig, "Le trajet de A1 vers B1 emprunte A2 et B2 après la première rupture.")
    yield "09_deux_liaisons_trois_etats", fig

    fig = diapo("Un lien ajouté rend les deux ponts redondants", "S07–S18 ferme un cycle qui traverse les trois groupes.")
    titre_carte(fig, .065, .690, "Ajout de S07–S18", "Les deux ponts d’origine deviennent redondants")
    titre_carte(fig, .535, .690, "Puis retrait de S08–S09", "Les 24 comptes restent connectés")
    carte(fig, [.058, .26, .415, .36], renforce, pos, ajouts=[renfort], petit=True)
    carte(fig, [.528, .26, .415, .36], renforce_coupe, pos, ruptures=[pont], ajouts=[renfort], petit=True)
    bas(fig, "Avant ajout  2 ponts     →     Après ajout  0 pont     →     Après rupture  1 composante")
    yield "10_renfort_un_lien", fig

    fig = diapo("Les communautés retrouvées par Louvain", "Les étiquettes des groupes simulés servent à la comparaison après détection.")
    _, croise, _, modularite = detecter_communautes(g, df.copy())
    matrice = croise.set_index("communaute_detectee_louvain")
    axe = fig.add_axes([.11, .234, .42, .51])
    axe.imshow(matrice.values, cmap="GnBu", vmin=0, vmax=8)
    axe.set(xticks=range(len(matrice.columns)), xticklabels=list(matrice.columns),
            yticks=range(len(matrice)), yticklabels=list(matrice.index),
            xlabel="Groupe simulé", ylabel="Communauté détectée")
    axe.tick_params(labelsize=15, length=0)
    for i, ligne in enumerate(matrice.values):
        for j, valeur in enumerate(ligne):
            axe.text(j, i, str(valeur), ha="center", va="center", fontsize=26,
                     color="white" if valeur > 4 else TEXTE, weight="bold")
    stat(fig, .57, .583, .305, chiffres_fr(modularite, 4), "modularité de la partition", VERT)
    stat(fig, .57, .363, .305, int(sum(matrice.values.diagonal())), "comptes dans les cellules diagonales", BLEU)
    bas(fig, "Sur ces données synthétiques, les trois communautés détectées coïncident avec les trois groupes simulés.")
    yield "11_communautes_louvain", fig

    fig = diapo("Tester le retrait de chacun des 34 liens", "Chaque lien est retiré à tour de rôle sur une copie du réseau initial.")
    axe = fig.add_axes([.305, .335, .565, .35], facecolor=FOND)
    labels = ["Le réseau reste connecté", "Le réseau se sépare"]
    valeurs = [len(essais) - fragmentation, fragmentation]
    barres = axe.barh(labels, valeurs, color=[VERT, CORAIL], height=.41)
    axe.invert_yaxis()
    axe.set_xlim(0, 36)
    axe.bar_label(barres, padding=8, fontsize=26, fontweight="bold", color=ENCRE)
    axe.tick_params(axis="y", labelsize=18, length=0, pad=14)
    axe.xaxis.set_visible(False)
    axe.spines[:].set_visible(False)
    bas(fig, f"Un lien choisi uniformément a {fragmentation} chances sur {len(essais)} de fragmenter ce graphe, soit {chiffres_fr(100 * fragmentation / len(essais), 1)} %.")
    yield "12_test_exhaustif_des_liens", fig

    fig = diapo("Trois résultats à retenir", "Une analyse fondée sur deux graphes synthétiques non pondérés.")
    for i, (titre, ligne, couleur) in enumerate((
        ("Couper", "S08–S09 : le réseau du sujet se sépare en deux composantes.", CORAIL),
        ("Détourner", "A1–B1 : les comptes restent connectés et le trajet passe à trois sauts.", BLEU),
        ("Renforcer", "S07–S18 : un nouveau lien suffit à rendre les deux ponts redondants.", VERT),
    )):
        y = .605 - i * .14
        bande(fig, .06, y, .88, .106)
        texte(fig, .085, y + .055, titre, 23, couleur, True)
        texte(fig, .278, y + .055, ligne, 18)
    bas(fig, "Les résultats décrivent la structure des liens dans ces jeux fictifs.")
    yield "13_synthese", fig


NOTES = (
    "Poser la question des liens qui assurent la connexité entre groupes.",
    "Un compte est un sommet. Une relation mutuelle est une arête non orientée.",
    "S16 et S14 ont le même degré. Leur intermédiarité diffère fortement.",
    "Présenter le critère de classement et l’inversion de S16 et S17.",
    "Un pont se définit par le retrait d’une arête et un point d’articulation par le retrait d’un sommet.",
    "La rupture du pont sépare 16 comptes de 8 autres. Le produit 16 × 8 donne les 128 paires perdues.",
    "Le retrait de S09–S16 laisse le graphe connecté et fait passer le nombre de ponts de deux à trois.",
    "Retirer S08 retire aussi ses liens incidents. Il reste 23 comptes dans deux composantes.",
    "Retirer A1–B1, puis A2–B2, pour comparer le détour et la disparition du chemin.",
    "Le nouvel arc ferme un cycle entre les trois groupes et rend les deux ponts redondants.",
    "Les communautés simulées servent à la comparaison après détection.",
    "Chaque retrait est indépendant et part du graphe initial.",
    "Résumer la séparation, le détour et le renfort dans les jeux synthétiques.",
)


def exporter_powerpoint(destination, images_et_notes, titre):
    from pptx import Presentation
    from pptx.util import Inches

    presentation = Presentation()
    presentation.slide_width = Inches(16)
    presentation.slide_height = Inches(9)
    presentation.core_properties.title = titre
    for image, note in images_et_notes:
        slide = presentation.slides.add_slide(presentation.slide_layouts[6])
        slide.shapes.add_picture(str(image), 0, 0,
                                 width=presentation.slide_width, height=presentation.slide_height)
        slide.notes_slide.notes_text_frame.text = note
    presentation.save(destination)


def main():
    options = argparse.ArgumentParser(description=__doc__)
    options.add_argument("--powerpoint", action="store_true", help="Exporte également le PPTX (python-pptx requis).")
    arguments = options.parse_args()
    dossier_png = DESTINATION / "PNG"
    dossier_png.mkdir(exist_ok=True)
    support = DESTINATION / "Visuels_oral_reseau_social"
    images = []
    with PdfPages(support.with_suffix(".pdf")) as pdf:
        for nombre, ((nom, figure), note) in enumerate(zip(visuels(), NOTES, strict=True), 1):
            texte(figure, .94, .047, f"{nombre:02d}", 11, ha="right")
            image = dossier_png / f"{nom}.png"
            figure.savefig(image, dpi=120)
            pdf.savefig(figure)
            plt.close(figure)
            images.append((image, note))
    if arguments.powerpoint:
        exporter_powerpoint(support.with_suffix(".pptx"), images, "Connexité d’un réseau social · Groupe 2")
    print(f"{len(images)} visuels exportés dans {DESTINATION}")


if __name__ == "__main__":
    main()
