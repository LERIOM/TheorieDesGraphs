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

## 6. Simulateur interactif

Lancer l'interface depuis la racine du dépôt. Elle utilise Tkinter, inclus avec
l'installateur Python standard sous Windows.

```powershell
python codes/interface_sociale.py
```

Choisissez le réseau du sujet ou le réseau **Deux liaisons**. La carte de gauche
montre l'état au départ et la carte de droite montre les modifications, avec
les mêmes positions. Cliquez sur un compte pour consulter ses voisins et ses
centralités, ou sur un lien pour le sélectionner, puis utilisez le bouton de
retrait. Les listes permettent les mêmes opérations. **Réinitialiser** rétablit
le graphe de départ.

Les listes **De** et **À** fixent les comptes témoins. Le bilan affiche le plus
court chemin, le nombre de sauts, les tailles des composantes et les comptes
isolés. Le Top 5 de l'état simulé se trie par degré ou par intermédiarité. Le
bouton **Communautés** compare les groupes simulés et les groupes détectés
par Louvain dans le réseau initial.

**Renforcer le réseau** évalue les liens absents. Les suggestions sont classées
par nombre de composantes restantes, puis par nombre de ponts restants. La
fiche de chaque suggestion indique quels ponts deviennent redondants. Le
bouton **Exporter PNG et CSV** enregistre la carte comparative annotée, le
bilan et le Top 5 dans un nouveau sous-dossier.

### Démo reproductible

| Réseau | Action depuis l'état initial | Composantes | Trajet témoin |
|---|---|---|---|
| Sujet | Retirer `S08–S09` | 16 et 8 comptes | `S08 → S09` devient impossible |
| Sujet | Tester le premier lien suggéré, puis retirer `S08–S09` | 24 comptes | Le trajet reste possible |
| Deux liaisons | Retirer `A1–B1` | 8 comptes | `A1 → B1` passe de 1 à 3 sauts, via `A2` et `B2` |
| Deux liaisons | Retirer `A1–B1` et `A2–B2` | 4 et 4 comptes | `A1 → B1` devient impossible |

Le deuxième réseau est défini dans `donnees/g2_social_demo_noeuds.csv` et
`donnees/g2_social_demo_liens.csv`. Il comporte deux groupes de quatre comptes
et 14 liens. Les deux liaisons entre groupes ont des extrémités distinctes.

## 7. Maillage · audit de résilience

Dans l'interface, ouvrez **Audit de résilience** sur le réseau intact ou après
une modification. Choisissez **une ou deux ruptures simultanées** et comparez
trois plans avec un budget d'un seul lien ajouté.

- **Sans ajout** mesure le pire cas du réseau courant.
- **Lien à comparer** évalue l'ajout que vous choisissez.
- **Plan conseillé** maximise le nombre de paires encore joignables dans le pire
  cas. À égalité sur deux ruptures, il favorise la meilleure garantie à une
  rupture, puis le nombre de paires joignables avant panne et les identifiants
  des comptes. L'interface conseille de conserver le réseau courant si le
  score à l'horizon choisi et la connexité actuelle restent identiques.

Une paire est joignable quand les deux comptes appartiennent à la même
composante. L'audit teste toutes les combinaisons de liens pour le nombre de
ruptures choisi, y compris les pannes où le nouveau lien est lui-même retiré.
Le pire cas est calculé sur les liens du graphe courant. Le score est une
garantie structurelle pour ces scénarios de retrait de liens.

| Réseau | Ruptures | Sans ajout | Meilleur score avec un lien |
|---|---:|---:|---:|
| Sujet | 1 | 148 / 276 | 276 / 276 |
| Sujet | 2 | 84 / 276 | 148 / 276 |
| Deux liaisons | 1 | 28 / 28 | 28 / 28 |
| Deux liaisons | 2 | 12 / 28 | 28 / 28 |

Sélectionnez une ligne pour appliquer le renfort ou reproduire le pire cas sur
la carte. Le comparatif s'exporte en CSV avec les liens retirés et le nombre
d'essais. Sur le réseau du sujet, comparez par exemple l'ajout interne
`S01–S03`, qui conserve la garantie de 148 paires à une rupture, avec
`S01–S17`, qui porte cette garantie à 276 paires.

Vérifier le calcul avec `python -m unittest discover -s tests`.

## 8. Supports de soutenance

- [Rapport final du groupe 02](rapport/Rapport_Groupe02.pdf). Depuis la racine
  du dépôt, `python rapport/generer_rapport.py` régénère le document.
- [Pitch Maillage en PowerPoint](Visuels_oral/Pitch_Maillage/Maillage_pitch_produit.pptx)
  et [en PDF](Visuels_oral/Pitch_Maillage/Maillage_pitch_produit.pdf).
- [Conducteur de l’exposé de 17 minutes](Visuels_oral/Conducteur_17_minutes.md).
- [Scénario de démonstration en trois minutes](Visuels_oral/Pitch_Maillage/Scenario_demo.md).
- [Annexe de 13 visuels](Visuels_oral/Visuels_oral_reseau_social.pdf) et
  [guide de présentation et de génération](Visuels_oral/Guide_oral.md).

## 9. Archive de remise

[Groupe02_Projet_Graphes.zip](Groupe02_Projet_Graphes.zip) rassemble le rapport,
le code, les CSV, les figures, les résultats et les supports de soutenance.
Pour reconstruire l’archive depuis le dépôt, exécuter les commandes suivantes
après l’installation des dépendances.

```powershell
python codes/sujet2_social_A_COMPLETER.py
python rapport/generer_rapport.py
python rapport/creer_archive.py
```
