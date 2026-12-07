"""Outils techniques fournis aux étudiants — aucun algorithme de projet résolu."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # enregistre les figures sans ouvrir de fenêtre
import matplotlib.pyplot as plt
import networkx as nx

RACINE = Path(__file__).resolve().parents[1]
DONNEES = RACINE / "donnees"
FIGURES = RACINE / "figures"
RESULTATS = RACINE / "resultats"
FIGURES.mkdir(exist_ok=True)
RESULTATS.mkdir(exist_ok=True)


def charger_csv(nom):
    """Lit un CSV encodé en UTF-8 ; fonctionne depuis PyCharm ou un terminal."""
    chemin = DONNEES / nom
    if not chemin.exists():
        raise FileNotFoundError(f"Fichier absent : {chemin}")
    return pd.read_csv(chemin, encoding="utf-8-sig")


def statistiques_de_base(graphe):
    """Calculs initiaux communs : n, m et densité (sans interprétation)."""
    return {
        "nombre_sommets": graphe.number_of_nodes(),
        "nombre_aretes_ou_arcs": graphe.number_of_edges(),
        "densite": round(nx.density(graphe), 4),
        "oriente": graphe.is_directed(),
    }


def exporter_figure(graphe, nom, titre, positions=None):
    """Dessine une première figure ; à enrichir selon la question métier."""
    if positions is None:
        positions = nx.spring_layout(graphe, seed=42)
    fig, ax = plt.subplots(figsize=(10, 6))
    nx.draw_networkx(
        graphe, pos=positions, ax=ax, node_size=520,
        node_color="#bddcf1", edge_color="#8498a9", font_size=8,
        arrows=graphe.is_directed(),
    )
    ax.set_title(titre, fontweight="bold")
    ax.axis("off")
    fig.tight_layout()
    cible = FIGURES / nom
    fig.savefig(cible, dpi=170)
    plt.close(fig)
    return cible


def exporter_tableau(df, nom):
    """Enregistre les résultats que les étudiants calculeront eux-mêmes."""
    cible = RESULTATS / nom
    df.to_csv(cible, index=False, encoding="utf-8-sig")
    return cible
