# README — Sujet 2 : Réseau social et vulnérabilité structurelle

## 1. Environnement et dépendances
* **Python** : 3.11 / 3.12+
* **Bibliothèques requises** (listées dans `requirements.txt`) :
  * `networkx>=3.2,<4` (testé avec 3.7)
  * `pandas>=2.1,<3` (testé avec 2.3.3)
  * `matplotlib>=3.8,<4` (testé avec 3.11.2)

Installation dans un environnement virtuel :
```powershell
python -m pip install -r requirements.txt
```

## 2. Fichiers de données utilisés
* `donnees/g2_social_noeuds.csv` : 24 comptes fictifs (`S01` à `S24`) avec attribut descriptif `communaute_simulee`.
* `donnees/g2_social_liens.csv` : 34 liens mutuels non orientés (`source`, `target`).

## 3. Commande d'exécution
Depuis la racine du projet :
```powershell
python codes/sujet2_social_A_COMPLETER.py
```

## 4. Résultats attendus
Le script affiche dans le terminal :
* Les statistiques de base ($n = 24$, $m = 34$, densité $= 0{,}1232$, non orienté), le clustering moyen ($0{,}0000$), le diamètre ($9$) et la distance moyenne ($3{,}8297$).
* Les **2 ponts** (`S08–S09`, `S16–S17`) et les **4 points d'articulation** (`S08`, `S09`, `S16`, `S17`).
* Le Top-5 comparé (intermédiarité vs degré).
* Le bilan de simulation de rupture (1 composante `[24]` $\rightarrow$ 2 composantes `[16, 8]` après rupture de `S08–S09`).
* La détection de communautés (Louvain & Greedy Modularity, modularité $= 0{,}6068$) et la validation analytique.

Et génère automatiquement :
* **Figures (`figures/`)** :
  * `sujet2_graphe_initial.png`
  * `sujet2_reseau_annote.png`
  * `sujet2_comparaison_centralites.png`
  * `sujet2_rupture_lien.png`
* **Tableaux (`resultats/`)** :
  * `sujet2_centralites.csv`
  * `sujet2_top5_comparaison.csv`
  * `sujet2_comparaison_rupture.csv`
  * `sujet2_communautes_comparaison.csv`

## 5. Hypothèses et limites
* Les données sont **entièrement synthétiques** (comptes et liens fictifs).
* Le graphe est modélisé comme **non orienté et non pondéré** (liens mutuels sans intensité ni date).
* La colonne `communaute_simulee` décrit l'origine synthétique des données et ne constitue pas une vérité sociale ; elle n'est pas utilisée par les algorithmes.
