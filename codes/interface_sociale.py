"""Interface locale du sujet 2. Lancement : python codes/interface_sociale.py."""

import tkinter as tk
from pathlib import Path
from tempfile import mkdtemp
from tkinter import filedialog, messagebox, ttk

import networkx as nx
import pandas as pd
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from matplotlib.lines import Line2D

from interface_audit import FenetreAudit
from simulation_sociale import bilan, chemin_temoin, ponts, recommander_liens
from sujet2_social_A_COMPLETER import calculer_centralites, construire_graphe, detecter_communautes


RESEAU_SUJET = "Réseau du sujet · 24 comptes"
RESEAU_DEMO = "Deux liaisons · 8 comptes"
COULEURS = ("#1e70a0", "#007f72", "#895399", "#ab5619", "#627831", "#775552")
ROUGE = "#b52d47"
BLEU = "#173a60"
GRIS = "#a6b6c4"
ORANGE = "#c46a13"


def nom_lien(lien):
    return " – ".join(lien)


class Simulateur:
    def __init__(self, fenetre):
        self.fenetre = fenetre
        fenetre.title("Maillage | Diagnostic de connexité")
        fenetre.geometry("1200x790")
        fenetre.minsize(1000, 710)

        style = ttk.Style(fenetre)
        style.theme_use("clam")
        style.configure(".", background="#f4f7f7", foreground="#102837", font=("Segoe UI", 9))
        style.configure("Titre.TLabel", font=("Segoe UI", 21, "bold"), foreground=BLEU)
        style.configure("TLabelframe.Label", font=("Segoe UI", 10, "bold"), foreground=BLEU)
        style.configure("TButton", padding=(8, 5))
        style.configure("Accent.TButton", background=BLEU, foreground="white", padding=(11, 6))
        style.map("Accent.TButton", background=[("active", "#23719a"), ("disabled", "#dce6eb")],
                  foreground=[("disabled", "#425c67")])
        style.configure("Treeview", rowheight=26, fieldbackground="white")
        style.configure("Treeview.Heading", background="#e5eef0", foreground=BLEU, font=("Segoe UI", 9, "bold"))
        style.map("Treeview", background=[("selected", BLEU)], foreground=[("selected", "white")])

        cadre = ttk.Frame(fenetre, padding=16)
        cadre.pack(fill="both", expand=True)
        barre = ttk.Frame(cadre)
        barre.pack(fill="x", pady=(0, 12))
        ttk.Label(barre, text="Maillage", style="Titre.TLabel").pack(side="left", padx=(0, 14))
        self.reseau = self.choix(barre, "Jeu de données", (RESEAU_SUJET, RESEAU_DEMO), self.charger, 31)
        ttk.Button(barre, text="Réinitialiser", command=self.reinitialiser).pack(side="right", padx=(8, 0))
        ttk.Button(barre, text="Exporter PNG et CSV", command=self.exporter).pack(side="right")
        ttk.Button(barre, text="Audit de résilience", style="Accent.TButton", command=self.ouvrir_audit).pack(side="right", padx=(0, 8))

        corps = ttk.Frame(cadre)
        corps.pack(fill="both", expand=True)
        panneau = ttk.Frame(corps)
        panneau.pack(side="right", fill="y", padx=(12, 0))
        cartes = ttk.Frame(corps)
        cartes.pack(side="left", fill="both", expand=True)

        self.figure = Figure(figsize=(8, 4), facecolor="#f5f8fb")
        self.avant, self.apres = self.figure.subplots(1, 2)
        self.figure.subplots_adjust(left=0.02, right=0.98, bottom=0.10, top=0.93, wspace=0.10)
        self.canvas = FigureCanvasTkAgg(self.figure, master=cartes)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
        self.canvas.mpl_connect("button_press_event", self.selection_carte)

        self.resume = ttk.Label(cartes, wraplength=660, justify="left")
        self.resume.pack(anchor="w", pady=8)
        ttk.Label(cartes, text="Sur la carte « Après », cliquez sur un compte ou un lien pour le sélectionner.").pack(anchor="w")

        action = ttk.LabelFrame(panneau, text="Simuler une rupture", padding=8)
        action.pack(fill="x", pady=(0, 8))
        self.lien = self.choix(action, "Lien", (), self.afficher, 18)
        ttk.Button(action, text="Retirer le lien", command=self.retirer_lien).pack(side="right")

        compte = ttk.LabelFrame(panneau, text="Inspecter un compte", padding=8)
        compte.pack(fill="x", pady=(0, 8))
        ligne = ttk.Frame(compte)
        ligne.pack(fill="x")
        self.compte = self.choix(ligne, "Compte", (), self.choisir_compte, 10)
        ttk.Button(ligne, text="Retirer le compte", command=self.retirer_compte).pack(side="right")
        self.detail = ttk.Label(compte, wraplength=270, justify="left")
        self.detail.pack(anchor="w", pady=(5, 0))

        trajet = ttk.LabelFrame(panneau, text="Plus court chemin", padding=8)
        trajet.pack(fill="x", pady=(0, 8))
        self.depart = self.choix(trajet, "De", (), self.afficher, 7)
        self.arrivee = self.choix(trajet, "À", (), self.afficher, 7)

        renfort = ttk.LabelFrame(panneau, text="Renforcer le réseau", padding=8)
        renfort.pack(fill="x", pady=(0, 8))
        ligne = ttk.Frame(renfort)
        ligne.pack(fill="x")
        self.renfort = self.choix(ligne, "Ajout", (), self.expliquer_renfort, 16)
        self.ajout = ttk.Button(ligne, text="Tester l’ajout", command=self.ajouter_lien)
        self.ajout.pack(side="right")
        self.explication = ttk.Label(renfort, wraplength=270, justify="left")
        self.explication.pack(anchor="w", pady=(5, 0))

        classement = ttk.LabelFrame(panneau, text="Top 5 des comptes après simulation", padding=8)
        classement.pack(fill="x")
        ligne = ttk.Frame(classement)
        ligne.pack(fill="x")
        self.critere = self.choix(ligne, "Trier", ("Intermédiarité", "Degré"), self.afficher_top, 19)
        self.critere.current(0)
        self.top = ttk.Treeview(classement, columns=("compte", "degre", "inter"), show="headings", height=5)
        for colonne, titre, largeur in (("compte", "Compte", 74), ("degre", "Degré", 60), ("inter", "Intermédiarité", 105)):
            self.top.heading(colonne, text=titre)
            self.top.column(colonne, width=largeur, anchor="center")
        self.top.pack(fill="x", pady=(5, 0))
        self.top.bind("<<TreeviewSelect>>", self.choisir_top)

        options = ttk.Frame(panneau)
        options.pack(fill="x", pady=(8, 0))
        self.marquer = tk.BooleanVar(value=True)
        ttk.Checkbutton(options, text="Ponts et articulations", variable=self.marquer, command=self.afficher).pack(side="left")
        ttk.Button(options, text="Communautés", command=self.afficher_communautes).pack(side="right")

        self.reseau.current(0)
        self.charger()

    @staticmethod
    def choix(parent, titre, valeurs, action, largeur):
        ttk.Label(parent, text=titre).pack(side="left", padx=(0, 5))
        liste = ttk.Combobox(parent, values=valeurs, state="readonly", width=largeur)
        liste.pack(side="left", padx=(0, 8))
        if action:
            liste.bind("<<ComboboxSelected>>", lambda _event: action())
        return liste

    def charger(self):
        if self.reseau.get() == RESEAU_DEMO:
            self.initial, self.noeuds = construire_graphe("g2_social_demo_liens.csv", "g2_social_demo_noeuds.csv")
            paire = ("A1", "B1")
            self.positions = {
                "A1": (-1, 0.6), "A2": (-1, -0.6), "A3": (-2, 0.6), "A4": (-2, -0.6),
                "B1": (1, 0.6), "B2": (1, -0.6), "B3": (2, 0.6), "B4": (2, -0.6),
            }
        else:
            self.initial, self.noeuds = construire_graphe()
            paire = ("S08", "S09")
            self.positions = nx.spring_layout(self.initial, seed=42)
        comptes = sorted(self.initial)
        for liste, valeur in zip((self.depart, self.arrivee), paire):
            liste.configure(values=comptes)
            liste.set(valeur)
        self.reinitialiser()

    def reinitialiser(self):
        self.graphe = self.initial.copy()
        self.compte.set("")
        self.lien.set("")
        self.actualiser()

    def ouvrir_audit(self):
        FenetreAudit(self.fenetre, self.graphe, self.reseau.get(), self.appliquer_audit)

    def appliquer_audit(self, graphe):
        self.graphe = graphe
        self.actualiser()

    def actualiser(self):
        self.liens = {nom_lien(lien): lien for lien in sorted(tuple(sorted(lien)) for lien in self.graphe.edges)}
        self.lien.configure(values=list(self.liens))
        if self.lien.get() not in self.liens:
            self.lien.set("")
        self.compte.configure(values=sorted(self.graphe))
        if self.compte.get() not in self.graphe:
            self.compte.set("")
        self.centralites = calculer_centralites(self.graphe, self.noeuds) if self.graphe else pd.DataFrame(
            columns=["node", "degre", "centralite_intermediarite"]
        )
        self.suggestions = {nom_lien(lien): (score, lien, redondants) for score, lien, redondants in recommander_liens(self.graphe)}
        self.renfort.configure(values=list(self.suggestions))
        self.renfort.set(next(iter(self.suggestions), ""))
        self.ajout.configure(state="normal" if self.suggestions else "disabled")
        self.expliquer_renfort()
        self.afficher_top()
        self.choisir_compte()

    def retirer_lien(self):
        lien = self.liens.get(self.lien.get())
        if lien:
            self.graphe.remove_edge(*lien)
            self.actualiser()

    def retirer_compte(self):
        if self.compte.get() in self.graphe:
            self.graphe.remove_node(self.compte.get())
            self.actualiser()

    def expliquer_renfort(self):
        choix = self.suggestions.get(self.renfort.get())
        if choix:
            (composantes, ponts_restants), _, redondants = choix
            texte = f"Après ajout · {composantes} composante(s), {ponts_restants} pont(s)."
            if redondants:
                texte += "\nPonts rendus redondants · " + ", ".join(map(nom_lien, redondants))
        else:
            texte = "Aucun ajout ne réduit le nombre de composantes ou de ponts."
        self.explication.configure(text=texte)

    def ajouter_lien(self):
        choix = self.suggestions.get(self.renfort.get())
        if choix:
            self.graphe.add_edge(*choix[1])
            self.actualiser()

    def afficher_top(self):
        criteres = ["centralite_intermediarite", "degre"]
        if self.critere.get() == "Degré":
            criteres.reverse()
        self.top5 = self.centralites.sort_values(criteres + ["node"], ascending=[False, False, True]).head(5)
        self.top.delete(*self.top.get_children())
        for ligne in self.top5.itertuples():
            self.top.insert("", "end", iid=ligne.node, values=(ligne.node, ligne.degre, f"{ligne.centralite_intermediarite:.4f}"))

    def choisir_top(self, _event):
        selection = self.top.selection()
        if selection:
            self.compte.set(selection[0])
            self.choisir_compte()

    def choisir_compte(self):
        compte = self.compte.get()
        texte = "Choisissez un compte sur la carte ou dans la liste."
        if compte in self.graphe:
            score = self.centralites.set_index("node").at[compte, "centralite_intermediarite"]
            voisins = ", ".join(sorted(self.graphe[compte])) or "aucun"
            texte = f"Degré {self.graphe.degree(compte)} · Intermédiarité {score:.4f}\nVoisins · {voisins}"
            if compte in nx.articulation_points(self.graphe):
                texte += "\nPoint d’articulation"
        self.detail.configure(text=texte)
        self.afficher()

    def afficher(self):
        depart, arrivee = self.depart.get(), self.arrivee.get()
        self.mesures = [
            bilan(self.initial, "Avant", depart, arrivee),
            bilan(self.graphe, "Après", depart, arrivee),
        ]
        lignes = []
        for axe, graphe, mesures in zip((self.avant, self.apres), (self.initial, self.graphe), self.mesures):
            self.dessiner(axe, graphe, mesures["scenario"], chemin_temoin(graphe, depart, arrivee))
            sauts = "aucun chemin" if mesures["sauts"] is None else f'{mesures["sauts"]} saut(s) · {mesures["chemin"]}'
            isoles = mesures["comptes_isoles"] or "aucun"
            lignes.append(
                f'{mesures["scenario"]}  ·  Composantes {mesures["tailles_composantes"]}  '
                f'·  Plus grande {mesures["taille_plus_grande_comp"]}  ·  Ponts {mesures["nb_ponts"]}\n'
                f'    Trajet {sauts}  ·  Isolés {isoles}'
            )
        self.resume.configure(text="\n\n".join(lignes))
        self.figure.legends.clear()
        legende = [Line2D([0], [0], color=BLEU, lw=2.8, label="Plus court chemin")]
        if self.marquer.get():
            legende.extend((
                Line2D([0], [0], color=ROUGE, ls="--", label="Pont"),
                Line2D([0], [0], marker="o", color=ROUGE, markerfacecolor="white", ls="", label="Articulation"),
            ))
        self.figure.legend(handles=legende, loc="lower center", ncols=len(legende), frameon=False, fontsize=9)
        self.canvas.draw_idle()

    def dessiner(self, axe, graphe, titre, chemin):
        axe.clear()
        axe.set_title(titre, color=BLEU, fontweight="bold")
        axe.set_axis_off()
        positions = self.positions
        x, y = zip(*positions.values())
        marge = 0.14 * max(max(x) - min(x), max(y) - min(y))
        axe.set_xlim(min(x) - marge, max(x) + marge)
        axe.set_ylim(min(y) - marge, max(y) + marge)
        axe.set_aspect("equal")

        aretes = list(graphe.edges)
        fragiles = ponts(graphe) if self.marquer.get() else set()
        est_pont = [tuple(sorted(lien)) in fragiles for lien in aretes]
        if aretes:
            collection = nx.draw_networkx_edges(
                graphe, positions, ax=axe, edgelist=aretes,
                edge_color=[ROUGE if fragile else GRIS for fragile in est_pont],
                style=["dashed" if fragile else "solid" for fragile in est_pont],
                width=[2.5 if fragile else 1.3 for fragile in est_pont],
            )
            collection.set_pickradius(5)
        else:
            collection = None
        if chemin and len(chemin) > 1:
            nx.draw_networkx_edges(
                graphe, positions, ax=axe, edgelist=list(zip(chemin, chemin[1:])),
                edge_color=BLEU, width=5, alpha=0.55,
            ).set_zorder(0)
        selection = self.liens.get(self.lien.get())
        if axe is self.apres and selection:
            nx.draw_networkx_edges(
                graphe, positions, ax=axe, edgelist=[selection],
                edge_color=ORANGE, width=2.2, style="dotted",
            )
        if axe is self.apres:
            self.aretes_carte, self.collection_aretes = aretes, collection
        if not graphe:
            return
        composantes = sorted(nx.connected_components(graphe), key=lambda groupe: (-len(groupe), min(groupe)))
        couleurs = {n: COULEURS[i % len(COULEURS)] for i, groupe in enumerate(composantes) for n in groupe}
        articulations = set(nx.articulation_points(graphe)) if self.marquer.get() else set()
        bordures = [
            ROUGE if n in articulations else BLEU if n == self.compte.get() else "white" for n in graphe
        ]
        nx.draw_networkx_nodes(
            graphe, positions, ax=axe, node_size=365, node_color=[couleurs[n] for n in graphe],
            edgecolors=bordures,
            linewidths=[3 if n == self.compte.get() or n in articulations else 1.2 for n in graphe],
        )
        nx.draw_networkx_labels(graphe, positions, ax=axe, font_color="white", font_size=8)

    def selection_carte(self, event):
        if event.inaxes is not self.apres or not self.graphe or event.button != 1:
            return
        distances = {}
        for compte in self.graphe:
            x, y = self.apres.transData.transform(self.positions[compte])
            distances[compte] = (x - event.x) ** 2 + (y - event.y) ** 2
        compte = min(distances, key=distances.get)
        if distances[compte] <= 13 ** 2:
            self.compte.set(compte)
            self.choisir_compte()
        elif self.collection_aretes is not None:
            touche, info = self.collection_aretes.contains(event)
            if touche:
                lien = tuple(sorted(self.aretes_carte[info["ind"][0]]))
                self.lien.set(nom_lien(lien))
                self.afficher()

    def afficher_communautes(self):
        centralites = calculer_centralites(self.initial, self.noeuds)
        _, croise, _, modularite = detecter_communautes(self.initial, centralites)
        tableau = croise.set_index("communaute_detectee_louvain")
        lignes = [
            f"Louvain {groupe} · " + ", ".join(f"groupe simulé {colonne} : {valeur}" for colonne, valeur in ligne.items())
            for groupe, ligne in tableau.iterrows()
        ]
        messagebox.showinfo(
            "Communautés du réseau initial",
            f"Modularité Louvain · {modularite:.4f}\n\n" + "\n".join(lignes),
            parent=self.fenetre,
        )

    def exporter(self):
        choix = filedialog.askdirectory(parent=self.fenetre, title="Dossier de destination des exports")
        if not choix:
            return
        try:
            dossier = Path(mkdtemp(prefix="simulation_sociale_", dir=choix))
            self.figure.savefig(dossier / "graphe_avant_apres.png", dpi=180)
            mesures = pd.DataFrame(self.mesures).astype({"sauts": "Int64"})
            mesures.insert(0, "reseau", self.reseau.get())
            mesures.to_csv(dossier / "bilan_avant_apres.csv", index=False, encoding="utf-8-sig")
            self.top5.to_csv(dossier / "top5.csv", index=False, encoding="utf-8-sig")
        except OSError as erreur:
            messagebox.showerror("Export impossible", str(erreur), parent=self.fenetre)
        else:
            messagebox.showinfo("Export terminé", str(dossier), parent=self.fenetre)


def main():
    fenetre = tk.Tk()
    Simulateur(fenetre)
    fenetre.mainloop()


if __name__ == "__main__":
    main()
