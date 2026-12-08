"""SUJET 2 — RÉSEAU SOCIAL ET VULNÉRABILITÉ STRUCTURELLE

Script complété pour l'analyse de vulnérabilité structurelle du réseau social
synthétique (données `g2_social_liens.csv` et `g2_social_noeuds.csv`).

Fonctionnalités implémentées :
1. Construction du graphe non orienté (sommets isolés inclus) et stats de base.
2. Analyse des composantes connexes et métriques globales (clustering, diamètre).
3. Calcul des centralités (degré, intermédiarité, proximité) et comparaison.
4. Identification des ponts et des points d'articulation.
5. Extraction et comparaison de classements Top-5 (degré vs intermédiarité).
6. Simulation de rupture d'un lien critique (pont) vs d'un lien non critique.
7. Détection de communautés (Louvain / modularité gloutonne) et comparaison
   descriptive avec `communaute_simulee`.
8. Export des tableaux (CSV) dans `resultats/` et des figures (PNG) dans `figures/`.

Lancement : python codes/sujet2_social_A_COMPLETER.py
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import networkx as nx
import pandas as pd

from outils_communs import (
    FIGURES,
    charger_csv,
    exporter_figure,
    exporter_tableau,
    statistiques_de_base,
)


def construire_graphe(fichier_liens="g2_social_liens.csv", fichier_noeuds="g2_social_noeuds.csv"):
    """Construit un graphe non orienté à partir des CSV de comptes et de liens."""
    liens = charger_csv(fichier_liens)
    noeuds = charger_csv(fichier_noeuds)
    G = nx.Graph()  # lien mutuel : pas de direction
    G.add_nodes_from(noeuds["node"].astype(str))
    G.add_edges_from(zip(liens["source"].astype(str), liens["target"].astype(str)))

    # Attacher l'attribut descriptif 'communaute_simulee' aux sommets
    comm_map = dict(zip(noeuds["node"].astype(str), noeuds["communaute_simulee"]))
    nx.set_node_attributes(G, comm_map, "communaute_simulee")
    return G, noeuds


def analyser_composantes(G, label="Graphe"):
    """Compte les composantes connexes et retourne leurs tailles triées."""
    composantes = sorted(nx.connected_components(G), key=len, reverse=True)
    tailles = [len(c) for c in composantes]
    print(f"[{label}] Nombre de composantes connexes : {len(composantes)} | Tailles : {tailles}")
    return composantes, tailles


def calculer_centralites(G, noeuds):
    """Calcule degré, centralité de degré, d'intermédiarité et de proximité."""
    degres = dict(G.degree())
    cent_degre = nx.degree_centrality(G)
    cent_inter = nx.betweenness_centrality(G, normalized=True)
    cent_prox = nx.closeness_centrality(G)
    articulations = set(nx.articulation_points(G))

    df = pd.DataFrame({
        "node": sorted(G.nodes()),
    })
    df["degre"] = df["node"].map(degres)
    df["centralite_degre"] = df["node"].map(cent_degre).round(4)
    df["centralite_intermediarite"] = df["node"].map(cent_inter).round(4)
    df["centralite_proximite"] = df["node"].map(cent_prox).round(4)
    df["est_articulation"] = df["node"].isin(articulations)

    # Fusion avec la métadonnée descriptive fournie
    df = df.merge(noeuds[["node", "communaute_simulee"]], on="node", how="left")
    return df


def comparer_top5(df):
    """Compare le Top-5 selon le degré vs selon la centralité d'intermédiarité."""
    top5_inter = (
        df.sort_values(by=["centralite_intermediarite", "degre", "node"], ascending=[False, False, True])
        .head(5)
        .reset_index(drop=True)
    )
    top5_degre = (
        df.sort_values(by=["degre", "centralite_intermediarite", "node"], ascending=[False, False, True])
        .head(5)
        .reset_index(drop=True)
    )

    comparaison = pd.DataFrame({
        "rang": [1, 2, 3, 4, 5],
        "node_top_intermediarite": top5_inter["node"],
        "intermediarite": top5_inter["centralite_intermediarite"],
        "degre_du_top_inter": top5_inter["degre"],
        "node_top_degre": top5_degre["node"],
        "degre": top5_degre["degre"],
        "centralite_degre_du_top_degre": top5_degre["centralite_degre"],
        "intermediarite_du_top_degre": top5_degre["centralite_intermediarite"],
    })
    return top5_inter, top5_degre, comparaison


def detecter_communautes(G, df):
    """Détecte les communautés par modularité gloutonne et Louvain (sans utiliser communaute_simulee)."""
    comm_greedy = list(nx.community.greedy_modularity_communities(G))
    comm_louvain = list(nx.community.louvain_communities(G, seed=42))

    mod_greedy = nx.community.modularity(G, comm_greedy)
    mod_louvain = nx.community.modularity(G, comm_louvain)

    # Associer chaque sommet à sa communauté détectée (Louvain, triée par premier sommet)
    comm_louvain_sorted = sorted(comm_louvain, key=lambda c: sorted(c)[0])
    node_to_comm = {}
    for idx, comp in enumerate(comm_louvain_sorted, start=1):
        for n in comp:
            node_to_comm[n] = idx

    df["communaute_detectee_louvain"] = df["node"].map(node_to_comm)

    # Tableau croisé descriptif (sans traiter communaute_simulee comme vérité sociale)
    croise = pd.crosstab(
        df["communaute_detectee_louvain"],
        df["communaute_simulee"],
        rownames=["communaute_detectee_louvain"],
        colnames=["communaute_simulee"],
    ).reset_index()

    print(f"Communautés (Greedy Modularity) : {len(comm_greedy)} groupes | Modularité = {mod_greedy:.4f}")
    print(f"Communautés (Louvain, seed=42)  : {len(comm_louvain)} groupes | Modularité = {mod_louvain:.4f}")
    return df, croise, comm_louvain_sorted, mod_louvain


def mesurer_etat_graphe(G, scenario):
    """Calcule un résumé chiffré d'un graphe pour la comparaison avant/après rupture."""
    composantes = sorted(nx.connected_components(G), key=len, reverse=True)
    plus_grande = G.subgraph(composantes[0] if composantes else [])
    return {
        "scenario": scenario,
        "sommets": G.number_of_nodes(),
        "aretes": G.number_of_edges(),
        "densite": round(nx.density(G), 4),
        "nb_composantes": len(composantes),
        "tailles_composantes": str([len(c) for c in composantes]),
        "diametre_plus_grande_comp": nx.diameter(plus_grande) if composantes else None,
        "dist_moy_plus_grande_comp": (
            round(nx.average_shortest_path_length(plus_grande), 4) if composantes else None
        ),
        "nb_ponts": len(list(nx.bridges(G))),
        "nb_articulations": len(list(nx.articulation_points(G))),
    }


def simuler_ruptures(G, ponts):
    """Compare l'état initial, la rupture d'un pont critique et celle d'un lien interne."""
    edge_betw = nx.edge_betweenness_centrality(G, normalized=True)
    # Choisir le pont ayant la plus forte intermédiarité d'arête
    pont_critique = max(ponts, key=lambda e: edge_betw.get(e, edge_betw.get((e[1], e[0]), 0.0)))

    # Choisir un lien interne non-pont pour comparaison (contrôle)
    ponts_set = {tuple(sorted(e)) for e in ponts}
    liens_internes = [e for e in G.edges() if tuple(sorted(e)) not in ponts_set]
    lien_interne = max(liens_internes, key=lambda e: edge_betw.get(e, 0.0))

    G_apres_pont = G.copy()
    G_apres_pont.remove_edge(*pont_critique)

    G_apres_interne = G.copy()
    G_apres_interne.remove_edge(*lien_interne)

    lignes = [
        mesurer_etat_graphe(G, "1. Initial (intact)"),
        mesurer_etat_graphe(G_apres_pont, f"2. Rupture pont {pont_critique[0]}-{pont_critique[1]}"),
        mesurer_etat_graphe(G_apres_interne, f"3. Rupture lien interne {lien_interne[0]}-{lien_interne[1]}"),
    ]
    df_comp = pd.DataFrame(lignes)
    return pont_critique, lien_interne, G_apres_pont, df_comp


def validation_manuelle(G, df):
    """Contrôle analytique : vérifie la borne inférieure d'intermédiarité des sommets du pont (S08, S09)."""
    # Le pont (S08, S09) sépare 8 sommets (S01..S08) de 16 sommets (S09..S24).
    # Pour S08 (dans le bloc de 8), toutes les 7 * 16 = 112 paires entre {S01..S07} et {S09..S24} passent par S08.
    # Pour S09 (dans le bloc de 16), toutes les 8 * 15 = 120 paires entre {S01..S08} et {S10..S24} passent par S09.
    n = G.number_of_nodes()
    norm_factor = (n - 1) * (n - 2) / 2  # C(23, 2) = 253 paires hors sommet évalué
    borne_s08 = (7 * 16) / norm_factor
    borne_s09 = (8 * 15) / norm_factor
    val_s08 = df.loc[df["node"] == "S08", "centralite_intermediarite"].values[0]
    val_s09 = df.loc[df["node"] == "S09", "centralite_intermediarite"].values[0]
    assert val_s08 >= borne_s08 and val_s09 >= borne_s09
    print(
        f"[Validation analytique] Bornes inférieures exactes : "
        f"S08 >= {borne_s08:.4f} (observé {val_s08:.4f}) | "
        f"S09 >= {borne_s09:.4f} (observé {val_s09:.4f}) -> OK"
    )


def tracer_reseau_annote(G, df, ponts, articulations, positions):
    """Figure 2 : Réseau annoté (communautés détectées, ponts en rouge, articulations cerclées)."""
    palette = {1: "#a6cee3", 2: "#b2df8a", 3: "#fdbf6f", 4: "#cab2d6"}
    comm_map = dict(zip(df["node"], df["communaute_detectee_louvain"]))
    inter_map = dict(zip(df["node"], df["centralite_intermediarite"]))

    node_colors = [palette.get(comm_map[n], "#cccccc") for n in G.nodes()]
    node_sizes = [420 + 1600 * inter_map[n] for n in G.nodes()]
    edge_borders = ["#d62728" if n in articulations else "#333333" for n in G.nodes()]
    line_widths = [2.6 if n in articulations else 1.0 for n in G.nodes()]

    ponts_set = {tuple(sorted(e)) for e in ponts}
    aretes_normales = [e for e in G.edges() if tuple(sorted(e)) not in ponts_set]
    aretes_ponts = [e for e in G.edges() if tuple(sorted(e)) in ponts_set]

    fig, ax = plt.subplots(figsize=(11, 7))
    nx.draw_networkx_edges(G, positions, edgelist=aretes_normales, edge_color="#8fa3b0", width=1.4, ax=ax)
    nx.draw_networkx_edges(G, positions, edgelist=aretes_ponts, edge_color="#d62728", width=3.0, style="dashed", ax=ax)
    nx.draw_networkx_nodes(
        G, positions, node_color=node_colors, node_size=node_sizes,
        edgecolors=edge_borders, linewidths=line_widths, ax=ax
    )
    nx.draw_networkx_labels(G, positions, font_size=8.5, font_weight="bold", ax=ax)

    legende = [
        mpatches.Patch(color="#a6cee3", label="Communauté détectée 1"),
        mpatches.Patch(color="#b2df8a", label="Communauté détectée 2"),
        mpatches.Patch(color="#fdbf6f", label="Communauté détectée 3"),
        plt.Line2D([0], [0], color="#d62728", lw=3, ls="--", label="Pont critique (arête)"),
        plt.Line2D([0], [0], marker="o", color="w", markerfacecolor="#ffffff",
                   markeredgecolor="#d62728", markeredgewidth=2.2, markersize=10,
                   label="Point d'articulation (taille ∝ intermédiarité)"),
    ]
    ax.legend(handles=legende, loc="upper left", frameon=True, fontsize=8.5)
    ax.set_title("Sujet 2 — Réseau social annoté : communautés, ponts et points d'articulation", fontweight="bold")
    ax.axis("off")
    fig.tight_layout()
    cible = FIGURES / "sujet2_reseau_annote.png"
    fig.savefig(cible, dpi=180)
    plt.close(fig)
    return cible


def tracer_comparaison_centralites(df):
    """Figure 3 : Comparaison Degré normalisé vs Intermédiarité pour tous les sommets."""
    df_sorted = df.sort_values(by="centralite_intermediarite", ascending=False)
    x = range(len(df_sorted))
    width = 0.4

    fig, ax = plt.subplots(figsize=(12, 5.5))
    ax.bar([i - width / 2 for i in x], df_sorted["centralite_degre"], width=width,
           color="#6baed6", label="Centralité de degré (normalisée)")
    ax.bar([i + width / 2 for i in x], df_sorted["centralite_intermediarite"], width=width,
           color="#e6550d", label="Centralité d'intermédiarité (normalisée)")

    ax.set_xticks(list(x))
    ax.set_xticklabels(df_sorted["node"], rotation=45, ha="right", fontsize=8.5)
    ax.set_ylabel("Score de centralité (0 à 1)")
    ax.set_title("Comparaison Degré vs Intermédiarité — Rôle de passerelle des points d'articulation", fontweight="bold")
    ax.legend()
    ax.grid(axis="y", linestyle=":", alpha=0.6)
    fig.tight_layout()
    cible = FIGURES / "sujet2_comparaison_centralites.png"
    fig.savefig(cible, dpi=180)
    plt.close(fig)
    return cible


def tracer_rupture_lien(G, G_apres, pont_critique, positions):
    """Figure 4 : Comparaison visuelle avant / après suppression d'un pont critique."""
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.5))

    # Avant rupture
    nx.draw_networkx(
        G, pos=positions, ax=axes[0], node_size=420,
        node_color="#bddcf1", edge_color="#8498a9", font_size=8
    )
    nx.draw_networkx_edges(G, positions, edgelist=[pont_critique], edge_color="#d62728", width=3.2, ax=axes[0])
    axes[0].set_title(f"Avant rupture : 1 composante (24 sommets)\nPont ciblé : {pont_critique[0]}–{pont_critique[1]}",
                      fontweight="bold")
    axes[0].axis("off")

    # Après rupture : colorer les 2 composantes
    comps = sorted(nx.connected_components(G_apres), key=len, reverse=True)
    comp_colors = []
    for n in G_apres.nodes():
        comp_colors.append("#b2df8a" if n in comps[0] else "#fdbf6f")

    nx.draw_networkx(
        G_apres, pos=positions, ax=axes[1], node_size=420,
        node_color=comp_colors, edge_color="#8498a9", font_size=8
    )
    tailles = [len(c) for c in comps]
    axes[1].set_title(f"Après rupture de {pont_critique[0]}–{pont_critique[1]} : {len(comps)} composantes\nTailles : {tailles}",
                      fontweight="bold")
    axes[1].axis("off")

    fig.suptitle("Simulation de vulnérabilité structurelle par suppression d'un pont", fontsize=13, fontweight="bold")
    fig.tight_layout()
    cible = FIGURES / "sujet2_rupture_lien.png"
    fig.savefig(cible, dpi=180)
    plt.close(fig)
    return cible


def main():
    G, noeuds = construire_graphe()
    stats = statistiques_de_base(G)
    print("SUJET 2 |", stats)
    positions = nx.spring_layout(G, seed=42)
    fig_init = exporter_figure(G, "sujet2_graphe_initial.png", "Sujet 2 — Réseau social", positions=positions)
    print("Figure initiale :", fig_init)

    # 1. Composantes connexes et métriques globales complémentaires
    analyser_composantes(G, "Initial")
    print(f"Clustering moyen : {nx.average_clustering(G):.4f} | Diamètre : {nx.diameter(G)} | "
          f"Distance moyenne : {nx.average_shortest_path_length(G):.4f}")

    # 2. Centralités et comparaison Degré vs Intermédiarité
    df_cent = calculer_centralites(G, noeuds)

    # 3. Ponts et points d'articulation
    ponts = list(nx.bridges(G))
    articulations = sorted(nx.articulation_points(G))
    print(f"Ponts identifiés ({len(ponts)}) : {ponts}")
    print(f"Points d'articulation ({len(articulations)}) : {articulations}")

    # 4. Top-5 et comparaison des critères
    top5_inter, top5_degre, df_top5 = comparer_top5(df_cent)
    print("\n--- Top 5 par centralité d'intermédiarité ---")
    print(top5_inter[["node", "degre", "centralite_degre", "centralite_intermediarite", "est_articulation"]].to_string(index=False))
    print("\n--- Top 5 par degré ---")
    print(top5_degre[["node", "degre", "centralite_degre", "centralite_intermediarite", "est_articulation"]].to_string(index=False))

    # 5. Simulation de rupture d'un lien important vs lien interne
    pont_critique, lien_interne, G_apres_pont, df_rupture = simuler_ruptures(G, ponts)
    print(f"\n--- Simulation de rupture (pont critique : {pont_critique} vs lien interne : {lien_interne}) ---")
    print(df_rupture.to_string(index=False))

    # 6. Détection de communautés (comparée à titre descriptif à communaute_simulee)
    print("\n--- Détection de communautés ---")
    df_cent, df_croise, _, _ = detecter_communautes(G, df_cent)
    print("Tableau croisé (communauté détectée Louvain vs 'communaute_simulee' descriptive) :")
    print(df_croise.to_string(index=False))

    # Validation analytique
    print()
    validation_manuelle(G, df_cent)

    # 7. Export des tableaux et figures
    t1 = exporter_tableau(df_cent, "sujet2_centralites.csv")
    t2 = exporter_tableau(df_top5, "sujet2_top5_comparaison.csv")
    t3 = exporter_tableau(df_rupture, "sujet2_comparaison_rupture.csv")
    t4 = exporter_tableau(df_croise, "sujet2_communautes_comparaison.csv")

    f2 = tracer_reseau_annote(G, df_cent, ponts, set(articulations), positions)
    f3 = tracer_comparaison_centralites(df_cent)
    f4 = tracer_rupture_lien(G, G_apres_pont, pont_critique, positions)

    print("\nTableaux exportés :", [str(p) for p in (t1, t2, t3, t4)])
    print("Figures exportées :", [str(p) for p in (fig_init, f2, f3, f4)])
    print("\nLimites : données synthétiques (24 comptes fictifs), liens non pondérés/non datés ; "
          "'communaute_simulee' décrit la génération synthétique et non une vérité sociale.")


if __name__ == "__main__":
    main()
