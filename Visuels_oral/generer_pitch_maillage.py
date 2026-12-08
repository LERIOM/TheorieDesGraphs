"""Génère le pitch produit de Maillage à partir de l'audit et des deux CSV."""

from math import comb

import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from generer_visuels import (
    BLEU, CORAIL, DESTINATION, ENCRE, PALE, TEXTE, VERT,
    bande, bas, carte, chiffres_fr, diapo, exporter_powerpoint, position_source, stat, texte,
)
from audit_resilience import auditer
from sujet2_social_A_COMPLETER import construire_graphe


def visuels():
    graphe, _ = construire_graphe()
    demo, _ = construire_graphe("g2_social_demo_liens.csv", "g2_social_demo_noeuds.csv")
    reference, candidats = auditer(graphe, 1)
    _, candidats_deux = auditer(graphe, 2)
    reference_demo, _ = auditer(demo, 1)
    reference_demo_deux, plans_demo_deux = auditer(demo, 2)
    plan = candidats[0]
    interne = next(p for p in candidats if p.lien_ajoute == ("S01", "S03"))
    total = comb(len(graphe), 2)
    lien = "–".join(plan.lien_ajoute)
    perte = total - reference.paires_pire_cas
    renforce = graphe.copy()
    renforce.add_edge(*plan.lien_ajoute)
    positions = position_source(graphe)

    fig = diapo("Maillage", "Un outil pour choisir où ajouter un lien quand le réseau doit résister à une rupture.",
                "Soutenance · Projet de théorie des graphes · Équipe du sujet Réseau social")
    carte(fig, [.060, .29, .87, .46], graphe, positions, marquer=True)
    stat(fig, .065, .116, .265, len(graphe), "comptes dans le cas d’étude")
    stat(fig, .365, .116, .265, graphe.number_of_edges(), "liens déjà présents")
    stat(fig, .665, .116, .265, 1, "lien à financer", BLEU)
    yield fig, ("Nous présentons Maillage à la personne qui organise des échanges entre groupes. "
                "Si elle peut financer une seule nouvelle liaison, où doit-elle la placer ?")

    fig = diapo("Une rupture peut séparer 128 paires de comptes", "Le réseau du sujet se sépare si S08–S09 disparaît.")
    coupe = graphe.copy()
    coupe.remove_edge("S08", "S09")
    carte(fig, [.060, .33, .87, .407], coupe, positions, ruptures=[("S08", "S09")], comp=True)
    stat(fig, .09, .195, .34, f"{perte} / {total}", "paires séparées dans le pire cas", CORAIL, 31)
    stat(fig, .57, .195, .34, "16 + 8", "comptes dans les deux composantes", BLEU)
    bas(fig, "Maillage compte les paires encore joignables après chaque retrait.")
    yield fig, ("La personne qui décide peut lire un effet concret. Huit comptes ne peuvent plus joindre les seize autres. "
                "Cela représente 8 × 16 paires. C'est l'unité utilisée dans le comparatif.")

    fig = diapo("Même budget, deux résultats", "Paires qui restent joignables après n’importe quelle rupture d’un lien.")
    plans = [("Conserver le réseau", reference, TEXTE), ("Ajouter S01–S03", interne, BLEU), (f"Ajouter {lien}", plan, VERT)]
    for i, (titre, resultat, couleur) in enumerate(plans):
        x = .06 + .30 * i
        bande(fig, x, .286, .277, .416)
        texte(fig, x + .023, .651, titre, 21, ENCRE, True)
        texte(fig, x + .023, .535, f"{resultat.paires_pire_cas} / {total}", 32, couleur, True)
        texte(fig, x + .023, .465, f"{chiffres_fr(100 * resultat.paires_pire_cas / total, 1)} % des paires", 15)
        bande(fig, x + .026, .378, .22, .023, PALE)
        bande(fig, x + .026, .378, .22 * resultat.paires_pire_cas / total, .023, couleur)
        texte(fig, x + .023, .327, f"{resultat.scenarios_testes} retraits vérifiés", 14)
    bas(fig, f"Le lien conseillé protège {plan.paires_pire_cas - reference.paires_pire_cas} paires supplémentaires dans le pire cas.")
    yield fig, ("Ouvrir Audit de résilience sur le réseau du sujet. Comparer les trois lignes. "
                "Le lien interne et le lien conseillé ont le même coût dans le modèle.")

    capture = DESTINATION / "Pitch_Maillage" / "Interface_audit.png"
    fig = diapo("Le comparatif dans Maillage", "Les plans, leurs garanties et la rupture qui produit le pire cas.")
    axe = fig.add_axes([.065, .201, .87, .55])
    axe.imshow(plt.imread(capture), interpolation="antialiased")
    axe.set_axis_off()
    bas(fig, "Sélectionnez un plan pour appliquer son renfort ou reproduire la panne sur la carte.")
    yield fig, "Cette capture présente l'écran réel du prototype et sert de secours si la démonstration en direct s'interrompt."

    fig = diapo("Vérifiez la recommandation sur la carte", f"Le renfort {lien} rend les deux ponts redondants.")
    rupture = ("S08", "S09")
    renforce.remove_edge(*rupture)
    carte(fig, [.06, .28, .87, .46], renforce, positions, ruptures=[rupture],
          ajouts=[plan.lien_ajoute], comp=True)
    texte(fig, .09, .23, f"Vert · lien ajouté {lien}", 17, VERT, True)
    texte(fig, .53, .23, "Pointillé rouge · lien retiré S08–S09", 17, CORAIL, True)
    bas(fig, "Les 24 comptes restent dans la même composante.")
    yield fig, ("Dans le simulateur, appliquer le plan conseillé. Puis retirer S08–S09 comme au début. "
                "Montrer que les 24 comptes restent ensemble. Le bouton Voir le pire cas permet aussi de rejouer une panne vérifiée.")

    fig = diapo("La décision change quand on exige deux ruptures", "Chaque garantie dépend du graphe et du nombre de liens qui peuvent tomber.",
                "Comparaison des deux jeux de données · Budget maximal d’un lien")
    lignes = [
        ("Réseau du sujet · 24 comptes", f"{plan.paires_pire_cas} / {total}", f"{candidats_deux[0].paires_pire_cas} / {total}"),
        ("Deux liaisons · 8 comptes", f"{reference_demo.paires_pire_cas} / 28", f"{plans_demo_deux[0].paires_pire_cas} / 28"),
    ]
    bande(fig, .06, .286, .88, .414)
    texte(fig, .55, .646, "1 rupture", 20, ENCRE, True, ha="center")
    texte(fig, .79, .646, "2 ruptures", 20, ENCRE, True, ha="center")
    for i, (nom, un, deux) in enumerate(lignes):
        y = .538 - i * .12
        texte(fig, .085, y, nom, 19, ENCRE, True)
        texte(fig, .55, y, un, 28, VERT, True, ha="center")
        texte(fig, .79, y, deux, 28, CORAIL if i == 0 else VERT, True, ha="center")
    texte(fig, .086, .316, "Meilleure garantie avec un budget maximal d’un lien ajouté", 13, TEXTE)
    bas(fig, f"Sur le réseau à 8 comptes, la garantie à 2 ruptures passe de {reference_demo_deux.paires_pire_cas} à 28 paires.")
    yield fig, ("Passer à deux ruptures dans l'audit. Sur le grand graphe, aucun lien seul ne garantit 276 paires. "
                "Sur le petit réseau, une troisième liaison entre groupes suffit à conserver les 28 paires.")

    fig = diapo("Du diagnostic à la décision", "Trois opérations dans l’interface et un comparatif exportable.")
    etapes = [
        ("Fixer l’exigence", "Choisir une ou deux ruptures simultanées."),
        ("Comparer les plans", "Lire le pire cas à budget égal et choisir le lien."),
        ("Rejouer et exporter", "Vérifier la rupture sur la carte et conserver le CSV."),
    ]
    for i, (titre, detail) in enumerate(etapes):
        y = .60 - i * .127
        bande(fig, .06, y, .88, .098)
        texte(fig, .087, y + .048, titre, 22, VERT, True)
        texte(fig, .415, y + .048, detail, 17)
    bas(fig, "La garantie porte sur les suppressions de liens testées dans deux réseaux fictifs.")
    yield fig, ("Conclure sur le livrable utilisable avec la recommandation chiffrée, son pire cas et une trace exportable. "
                "La garantie reste limitée au modèle et aux pannes de liens étudiées.")


def main():
    sortie = DESTINATION / "Pitch_Maillage"
    sortie.mkdir(exist_ok=True)
    images = []
    with PdfPages(sortie / "Maillage_pitch_produit.pdf") as pdf:
        for i, (fig, note) in enumerate(visuels(), 1):
            image = sortie / f"{i:02d}_Maillage.png"
            texte(fig, .94, .047, f"{i:02d}", 11, ha="right")
            fig.savefig(image, dpi=120)
            pdf.savefig(fig)
            plt.close(fig)
            images.append((image, note))
    exporter_powerpoint(sortie / "Maillage_pitch_produit.pptx", images, "Maillage · Pitch produit")


if __name__ == "__main__":
    main()
