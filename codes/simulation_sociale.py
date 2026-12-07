"""Calculs du simulateur de connexité pour les deux jeux de données."""

import networkx as nx

from sujet2_social_A_COMPLETER import mesurer_etat_graphe


def chemin_temoin(graphe, depart, arrivee):
    """Renvoie un plus court chemin, ou None si le trajet est impossible."""
    if depart not in graphe or arrivee not in graphe:
        return None
    try:
        return nx.shortest_path(graphe, depart, arrivee)
    except nx.NetworkXNoPath:
        return None


def bilan(graphe, scenario, depart, arrivee):
    """Complète les mesures du rapport avec le trajet et les comptes isolés."""
    chemin = chemin_temoin(graphe, depart, arrivee)
    mesures = mesurer_etat_graphe(graphe, scenario)
    return {
        **mesures,
        "taille_plus_grande_comp": max(map(len, nx.connected_components(graphe)), default=0),
        "comptes_isoles": ", ".join(sorted(nx.isolates(graphe))),
        "depart": depart,
        "arrivee": arrivee,
        "sauts": len(chemin) - 1 if chemin is not None else None,
        "chemin": " → ".join(chemin) if chemin is not None else "",
    }


def ponts(graphe):
    return {tuple(sorted(lien)) for lien in nx.bridges(graphe)}


def recommander_liens(graphe, limite=5):
    """Classe les ajouts utiles par composantes restantes, puis par ponts restants."""
    ponts_initiaux = ponts(graphe)
    score_initial = (nx.number_connected_components(graphe), len(ponts_initiaux))
    suggestions = []
    essai = graphe.copy()
    for lien in sorted(tuple(sorted(lien)) for lien in nx.non_edges(graphe)):
        essai.add_edge(*lien)
        ponts_restants = ponts(essai)
        score = (nx.number_connected_components(essai), len(ponts_restants))
        if score < score_initial:
            suggestions.append((score, lien, sorted(ponts_initiaux - ponts_restants)))
        essai.remove_edge(*lien)
    return sorted(suggestions)[:limite]
