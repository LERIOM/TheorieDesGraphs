import sys
import unittest
from itertools import combinations
from math import comb
from pathlib import Path

import networkx as nx

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "codes"))
from audit_resilience import auditer
from sujet2_social_A_COMPLETER import calculer_centralites, comparer_top5, construire_graphe


class AuditResilienceTest(unittest.TestCase):
    def test_entetes_du_top5_correspondent_aux_valeurs(self):
        graphe, noeuds = construire_graphe()
        _, top_degre, export = comparer_top5(calculer_centralites(graphe, noeuds))
        self.assertListEqual(export["centralite_degre_du_top_degre"].tolist(), top_degre["centralite_degre"].tolist())
        self.assertListEqual(export["intermediarite_du_top_degre"].tolist(), top_degre["centralite_intermediarite"].tolist())

    def test_scoring_projet(self):
        sujet, _ = construire_graphe()
        for horizon, avant, apres, interne in ((1, 148, 276, 148), (2, 84, 148, 84)):
            with self.subTest(horizon=horizon):
                reference, candidats = auditer(sujet, horizon)
                self.assertEqual(reference.paires_pire_cas, avant)
                self.assertEqual(candidats[0].paires_pire_cas, apres)
                self.assertEqual(candidats[0].lien_ajoute, ("S01", "S17"))
                comparaison = next(plan for plan in candidats if plan.lien_ajoute == ("S01", "S03"))
                self.assertEqual(comparaison.paires_pire_cas, interne)

    def test_scoring_demo(self):
        demo, _ = construire_graphe("g2_social_demo_liens.csv", "g2_social_demo_noeuds.csv")
        for horizon, avant in ((1, 28), (2, 12)):
            with self.subTest(horizon=horizon):
                reference, candidats = auditer(demo, horizon)
                self.assertEqual((reference.paires_pire_cas, candidats[0].paires_pire_cas), (avant, 28))

    def test_audit_optimise_identique_au_recalcul_direct(self):
        graphes = [
            nx.empty_graph(),
            nx.Graph([("A", "B")]),
            nx.Graph([("A", "B"), ("A", "C"), ("C", "D"), ("D", "E")]),
            nx.Graph([("A", "B"), ("C", "D"), ("D", "E")]),
        ]
        graphes[1].add_nodes_from(("C", "D"))
        for graphe in graphes:
            for horizon in (1, 2):
                reference, candidats = auditer(graphe, horizon)
                for plan in [reference, *candidats]:
                    with self.subTest(liens=list(graphe.edges), horizon=horizon, ajout=plan.lien_ajoute):
                        renforce = graphe.copy()
                        if plan.lien_ajoute:
                            renforce.add_edge(*plan.lien_ajoute)
                        scores = []
                        for retraits in combinations(renforce.edges, min(horizon, renforce.number_of_edges())):
                            apres = renforce.copy()
                            apres.remove_edges_from(retraits)
                            scores.append(sum(comb(len(groupe), 2) for groupe in nx.connected_components(apres)))
                        self.assertEqual(plan.paires_pire_cas, min(scores))
                        self.assertEqual(plan.scenarios_testes, len(scores))
                        renforce.remove_edges_from(plan.liens_retires)
                        self.assertEqual(plan.paires_pire_cas, sum(comb(len(groupe), 2) for groupe in nx.connected_components(renforce)))
