"""Audit exhaustif des pannes de liens et des renforts à coût unitaire."""

from dataclasses import dataclass
from itertools import combinations
from math import comb

import networkx as nx


@dataclass(frozen=True)
class ResultatAudit:
    lien_ajoute: tuple[str, str] | None
    paires_avant_panne: int
    paires_pire_cas: int
    liens_retires: tuple[tuple[str, str], ...]
    scenarios_testes: int


def _situations(graphe, nb_pannes):
    liens = sorted(tuple(sorted(lien)) for lien in graphe.edges)
    copie = graphe.copy()
    for retires in combinations(liens, min(nb_pannes, len(liens))):
        copie.remove_edges_from(retires)
        groupes = list(nx.connected_components(copie))
        tailles = [len(groupe) for groupe in groupes]
        groupe_de = {compte: i for i, groupe in enumerate(groupes) for compte in groupe}
        yield retires, sum(comb(taille, 2) for taille in tailles), groupe_de, tailles
        copie.add_edges_from(retires)


def auditer(graphe, nb_pannes):
    """Compare le pire cas sans ajout et après chacun des ajouts possibles."""
    if nb_pannes not in (1, 2):
        raise ValueError("L’audit accepte une ou deux ruptures.")
    scenarios = list(_situations(graphe, nb_pannes))
    intact = sum(comb(len(groupe), 2) for groupe in nx.connected_components(graphe))
    retraits, paires, _, _ = min(scenarios, key=lambda ligne: ligne[1])
    reference = ResultatAudit(None, intact, paires, retraits, len(scenarios))

    nb_liens = graphe.number_of_edges()
    nb_retraits = min(nb_pannes, nb_liens + 1)
    scenarios_sans_renfort = list(_situations(graphe, nb_retraits - 1))
    retraits_sans_renfort, paires_sans_renfort, _, _ = min(scenarios_sans_renfort, key=lambda ligne: ligne[1])
    _, _, groupe_intact, tailles_intactes = next(_situations(graphe, 0))
    nb_scenarios = comb(nb_liens + 1, nb_retraits)
    candidats = []
    for u, v in sorted(tuple(sorted(lien)) for lien in nx.non_edges(graphe)):
        lien = (u, v)
        pire = (paires_sans_renfort, tuple(sorted((*retraits_sans_renfort, lien))))
        # Si le renfort survit, il peut fusionner au plus deux composantes.
        if nb_retraits <= nb_liens:
            for retires, joignables, groupe_de, tailles in scenarios:
                a, b = groupe_de[u], groupe_de[v]
                supplement = tailles[a] * tailles[b] if a != b else 0
                pire = min(pire, (joignables + supplement, retires))
        a, b = groupe_intact[u], groupe_intact[v]
        paires_avec_ajout = intact + (tailles_intactes[a] * tailles_intactes[b] if a != b else 0)
        candidats.append(ResultatAudit(lien, paires_avec_ajout, *pire, nb_scenarios))

    score_une_panne = {}
    if nb_pannes == 2:
        _, plans_une_panne = auditer(graphe, 1)
        score_une_panne = {plan.lien_ajoute: plan.paires_pire_cas for plan in plans_une_panne}
    candidats.sort(key=lambda plan: (
        -plan.paires_pire_cas,
        -score_une_panne.get(plan.lien_ajoute, 0),
        -plan.paires_avant_panne,
        plan.lien_ajoute,
    ))
    return reference, candidats
