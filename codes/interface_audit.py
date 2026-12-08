"""Fenêtre de comparaison des plans de renfort et de leurs pires cas."""

import csv
import tkinter as tk
from math import comb
from tkinter import filedialog, messagebox, ttk

from audit_resilience import auditer


def nom_plan(lien):
    return " – ".join(lien) if lien else "Aucun ajout"


class FenetreAudit:
    def __init__(self, parent, graphe, nom_reseau, appliquer):
        self.graphe = graphe.copy()
        self.nom_reseau = nom_reseau
        self.appliquer = appliquer
        self.total = comb(len(graphe), 2)
        self.resultats = {}

        fenetre = self.fenetre = tk.Toplevel(parent)
        fenetre.title("Maillage | Audit de résilience")
        fenetre.geometry("950x395")
        fenetre.minsize(890, 395)
        fenetre.transient(parent)
        cadre = ttk.Frame(fenetre, padding=16)
        cadre.pack(fill="both", expand=True)
        ttk.Label(cadre, text="Quel lien protège le plus de connexions ?", style="Titre.TLabel").pack(anchor="w")
        ttk.Label(cadre, text="Comparez l’état actuel à deux plans. Chaque plan dispose d’un budget d’un lien ajouté.").pack(
            anchor="w", pady=(4, 14)
        )

        filtres = ttk.Frame(cadre)
        filtres.pack(fill="x")
        ttk.Label(filtres, text="Ruptures simultanées").pack(side="left", padx=(0, 6))
        self.horizon = ttk.Combobox(filtres, values=(1, 2), state="readonly", width=4)
        self.horizon.current(0)
        self.horizon.pack(side="left", padx=(0, 18))
        self.horizon.bind("<<ComboboxSelected>>", lambda _evt: self.actualiser())
        ttk.Label(filtres, text="Lien à comparer").pack(side="left", padx=(0, 6))
        self.comparaison = ttk.Combobox(filtres, state="readonly", width=18)
        self.comparaison.pack(side="left")
        self.comparaison.bind("<<ComboboxSelected>>", lambda _evt: self.actualiser())

        self.bilan = ttk.Label(cadre, style="TLabelframe.Label")
        self.bilan.pack(anchor="w", pady=(14, 8))
        colonnes = ("plan", "lien", "score", "retraits", "essais")
        self.table = ttk.Treeview(cadre, columns=colonnes, show="headings", height=3, selectmode="browse")
        for col, titre, largeur in zip(
            colonnes,
            ("Plan", "Lien ajouté", "Paires joignables au pire", "Liens retirés dans ce cas", "Essais"),
            (155, 110, 178, 212, 70),
        ):
            self.table.heading(col, text=titre)
            self.table.column(col, width=largeur, anchor="w")
        self.table.pack(fill="x")
        self.table.bind("<<TreeviewSelect>>", lambda _evt: self.actualiser_bouton())
        ttk.Label(
            cadre, wraplength=825,
            text="Une paire est joignable si les deux comptes restent dans la même composante. "
                 "Le score est le minimum observé parmi les ruptures testées. La référence est le graphe affiché à droite au lancement de l’audit.",
        ).pack(anchor="w", pady=(10, 14))

        actions = ttk.Frame(cadre)
        actions.pack(fill="x", side="bottom")
        ttk.Button(actions, text="Exporter le comparatif CSV", command=self.exporter).pack(side="left")
        ttk.Button(actions, text="Voir le pire cas sur la carte", style="Accent.TButton",
                   command=lambda: self.ouvrir_plan(True)).pack(side="right")
        self.bouton_ajout = ttk.Button(actions, text="Appliquer le renfort", command=lambda: self.ouvrir_plan(False))
        self.bouton_ajout.pack(side="right", padx=8)
        self.actualiser()
        fenetre.grab_set()

    def actualiser(self):
        horizon = int(self.horizon.get())
        if horizon not in self.resultats:
            self.resultats[horizon] = auditer(self.graphe, horizon)
        reference, candidats = self.resultats[horizon]
        plans = {nom_plan(plan.lien_ajoute): plan for plan in candidats}
        self.comparaison.configure(values=sorted(plans))
        if self.comparaison.get() not in plans:
            self.comparaison.set("S01 – S03" if "S01 – S03" in plans else next(iter(sorted(plans)), ""))
        essai = plans.get(self.comparaison.get())
        optimum = candidats[0] if candidats else reference
        # Un lien coûte une unité. À gain nul, conserver le réseau actuel.
        if (optimum.paires_pire_cas, optimum.paires_avant_panne) <= (reference.paires_pire_cas, reference.paires_avant_panne):
            optimum = reference
        self.lignes = {"Sans ajout": reference, "Lien à comparer": essai, "Plan conseillé": optimum}
        gain = optimum.paires_pire_cas - reference.paires_pire_cas
        self.bilan.configure(text=f"+{gain} paires joignables garanties dans le pire cas" if gain else "La garantie reste identique avec le plan conseillé.")

        self.table.delete(*self.table.get_children())
        for titre, plan in self.lignes.items():
            if plan is not None:
                details = ", ".join(map(nom_plan, plan.liens_retires)) or "Aucune rupture possible"
                self.table.insert("", "end", iid=titre, values=(
                    titre, nom_plan(plan.lien_ajoute), f"{plan.paires_pire_cas} / {self.total}", details, plan.scenarios_testes,
                ))
        self.table.selection_set("Plan conseillé")
        self.actualiser_bouton()

    def plan_selectionne(self):
        selection = self.table.selection()
        return self.lignes[selection[0]] if selection else self.lignes["Plan conseillé"]

    def actualiser_bouton(self):
        plan = self.plan_selectionne()
        self.bouton_ajout.configure(state="normal" if plan.lien_ajoute else "disabled")

    def ouvrir_plan(self, avec_panne):
        plan = self.plan_selectionne()
        copie = self.graphe.copy()
        if plan.lien_ajoute:
            copie.add_edge(*plan.lien_ajoute)
        if avec_panne:
            copie.remove_edges_from(plan.liens_retires)
        self.fenetre.destroy()
        self.appliquer(copie)

    def exporter(self):
        destination = filedialog.asksaveasfilename(
            parent=self.fenetre, defaultextension=".csv", initialfile="maillage_audit.csv", filetypes=[("CSV", "*.csv")],
        )
        if not destination:
            return
        try:
            with open(destination, "w", encoding="utf-8-sig", newline="") as fichier:
                tableau = csv.writer(fichier)
                tableau.writerow(("reseau", "ruptures", "plan", "lien_ajoute", "paires_avant_panne",
                                  "paires_pire_cas", "paires_possibles", "liens_retires", "scenarios_testes"))
                for titre, plan in self.lignes.items():
                    if plan is not None:
                        tableau.writerow((self.nom_reseau, self.horizon.get(), titre, nom_plan(plan.lien_ajoute),
                                          plan.paires_avant_panne, plan.paires_pire_cas, self.total,
                                          ", ".join(map(nom_plan, plan.liens_retires)), plan.scenarios_testes))
        except OSError as erreur:
            messagebox.showerror("Export impossible", str(erreur), parent=self.fenetre)
