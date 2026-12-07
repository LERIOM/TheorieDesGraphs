# Explications détaillées & Base de rapport — Sujet 2 (Réseau social et vulnérabilité structurelle)

Ce document explique **tout le raisonnement méthodologique** appliqué pour compléter [codes/sujet2_social_A_COMPLETER.py](file:///c:/Users/Timot/ecole/TheorieDesGraphs/codes/sujet2_social_A_COMPLETER.py), puis fournit une **trame complète de rapport** alignée sur le *Modèle de rapport — Projet Graphes* et les limites scientifiques de l'énoncé.

---

## Partie A — Raisonnement et explications de l'implémentation (`TODO 1` à `TODO 7`)

### 1. Modélisation et construction (`construire_graphe`)
* **Fichiers utilisés** : `g2_social_liens.csv` (34 liens) et `g2_social_noeuds.csv` (24 nœuds `S01` à `S24`), chargés sans modifier leurs noms via `charger_csv`.
* **Choix du graphe** : Graphe **non orienté et non pondéré** $G = (V, E)$ (`nx.Graph()`), avec $|V| = 24$ et $|E| = 34$.
  * *Pourquoi non orienté ?* Les liens modélisent une relation mutuelle (symétrique) entre comptes fictifs.
  * *Pourquoi ajouter les sommets depuis `noeuds["node"]` avant les arêtes ?* Pour garantir l'inclusion d'éventuels sommets isolés (même si ici tous les nœuds ont degré $\ge 2$).
  * *Métadonnée `communaute_simulee`* : Attachée comme attribut descriptif de nœud, mais **jamais utilisée** pour calculer les centralités, les ponts ou les communautés.

### 2. Composantes connexes et indicateurs globaux (`TODO 1`)
* `nx.connected_components(G)` montre que le graphe initial forme **1 seule composante connexe** de taille **24**.
* **Indicateurs complémentaires pertinents** :
  * **Densité** : $0{,}1232$ (réseau peu dense : $34$ arêtes sur $\binom{24}{2} = 276$ possibles).
  * **Clustering moyen** : $0{,}0000$ (aucun triangle dans le graphe : chaque bloc est un cycle de longueur 8 muni de 2 ou 3 cordes ne formant pas de triangles).
  * **Diamètre** : $9$ sauts et **distance moyenne** : $3{,}8297$ sauts. Ce diamètre élevé pour seulement 24 sommets s'explique par l'enchaînement en « chaîne de 3 blocs » reliés par des goulets d'étranglement.

### 3. Centralités et comparaison Degré vs Intermédiarité (`TODO 2` & `TODO 4`)
* Nous avons calculé :
  * Le **degré** $d(v)$ et la **centralité de degré normalisée** $C_D(v) = \frac{d(v)}{n-1}$.
  * La **centralité d'intermédiarité normalisée** (*betweenness centrality*) $C_B(v) = \frac{1}{\binom{n-1}{2}} \sum_{s \neq v \neq t} \frac{\sigma_{st}(v)}{\sigma_{st}}$.
  * La **centralité de proximité** (*closeness centrality*) $C_C(v)$.
* **Pourquoi comparer Degré et Intermédiarité ?**
  * Dans ce réseau, **16 sommets sur 24** ont exactement un degré de $3$ ($C_D = 0{,}1304$), 6 sommets ont degré $2$ ($C_D = 0{,}0870$), et seuls `S09` et `S17` ont degré $4$ ($C_D = 0{,}1739$). Le degré seul ne permet donc presque pas de distinguer les nœuds internes des nœuds passerelles !
  * À l'inverse, la **centralité d'intermédiarité** explose pour les 4 sommets situés aux frontières inter-groupes :
    * `S09` : $0{,}5652$ (degré 4)
    * `S16` : $0{,}5099$ (degré 3)
    * `S17` : $0{,}4618$ (degré 4)
    * `S08` : $0{,}4480$ (degré 3)
    * Alors que le 5e sommet (`S01`, degré 3) chute à $0{,}1805$ (facteur $\approx 2{,}5\times$ à $3{,}1\times$ plus faible).
  * **Justification du Top-5** : Le classement par **intermédiarité** est nettement plus pertinent que le degré pour répondre à la question métier (« quels comptes contribuent à connecter les groupes ? »).

### 4. Ponts et points d'articulation (`TODO 3`)
* **`nx.bridges(G)`** identifie exactement **2 ponts** : `('S08', 'S09')` et `('S16', 'S17')`.
* **`nx.articulation_points(G)`** identifie exactement **4 points d'articulation** : `S08`, `S09`, `S16`, `S17`.
* Ce sont précisément les extrémités des deux ponts : la suppression d'un seul de ces liens ou de l'un de ces sommets déconnecte le réseau.

### 5. Simulation de rupture et comparaison (`TODO 5`)
Pour chiffrer l'impact d'une rupture, nous comparons **3 situations** (`sujet2_comparaison_rupture.csv` et `figures/sujet2_rupture_lien.png`) :
1. **Graphe intact** : $1$ composante `[24]`, diamètre $9$, distance moyenne $3{,}8297$, $2$ ponts, $4$ articulations.
2. **Rupture du pont critique `S08–S09`** (plus forte intermédiarité d'arête) : le graphe se fragmente en **2 composantes** de tailles **`[16, 8]`** (perte d'accessibilité entre le groupe 1 et les groupes 2–3).
3. **Rupture d'un lien interne de contrôle `S09–S16`** (non-pont, mais forte intermédiarité interne au groupe 2) : le graphe reste en **1 seule composante** `[24]`, mais son diamètre passe de $9$ à **$12$**, la distance moyenne de $3{,}8297$ à **$4{,}8080$**, et le nombre de ponts passe à **$3$** (fragilisation secondaire).

### 6. Détection de communautés et validation (`TODO 6` & Validation)
* **Détection algorithmique** (sans utiliser `communaute_simulee`) :
  * *Greedy Modularity* et *Louvain* (`seed=42`) identifient tous deux **3 communautés** de taille 8 avec une **modularité de $0{,}6068$** (structure communautaire très marquée).
  * Le tableau croisé (`sujet2_communautes_comparaison.csv`) montre que les 3 groupes détectés coïncident exactement avec `communaute_simulee` (8/8 dans chaque groupe). *Rappel* : cette concordance confirme la cohérence de la topologie synthétique, mais `communaute_simulee` n'est pas une vérité sociale réelle.
* **Validation analytique à la main (`validation_manuelle`)** :
  * Le pont `(S08, S09)` sépare un bloc de 8 sommets (`S01..S08`) d'un bloc de 16 sommets (`S09..S24`).
  * Pour `S08`, toutes les $7 \times 16 = 112$ paires reliant `{S01..S07}` à `{S09..S24}` passent obligatoirement par `S08`. Normalisé par $\binom{23}{2} = 253$, cela donne une borne inférieure exacte de $112 / 253 = 0{,}4427 \le 0{,}4480$ (observé).
  * Pour `S09`, les $8 \times 15 = 120$ paires reliant `{S01..S08}` à `{S10..S24}` donnent $120 / 253 = 0{,}4743 \le 0{,}5652$ (observé).

---

## Partie B — Trame prête à l'emploi selon le MODÈLE DE RAPPORT

> Vous pouvez copier/adapter les sections ci-dessous dans votre rapport PDF (4 à 6 pages).

### 1. Problématique et objectif
Ce projet étudie la vulnérabilité structurelle d'un réseau social synthétique composé de 24 comptes fictifs (`g2_social_noeuds.csv`) et de 34 liens mutuels (`g2_social_liens.csv`).  
**Question métier** : *Quels comptes ou liens contribuent à connecter les groupes du réseau, et quel est l'impact de leur suppression sur la cohésion globale ?*  
**Critère de réussite** : identifier sans ambiguïté les nœuds et arêtes critiques (centralités, ponts, articulations), quantifier l'effet d'une rupture sur la connexité, et valider analytiquement au moins un indicateur.

### 2. Modélisation du graphe
* **Sommets $V$** : les 24 comptes fictifs (`S01` à `S24`), $|V| = 24$.
* **Arêtes $E$** : les 34 liens mutuels non orientés et non pondérés, $|E| = 34$ (sans unité physique de coût ; chaque arête représente une connexion binaire symétrique).
* **Attribut descriptif** : `communaute_simulee` ($\in \{1, 2, 3\}$), conservé uniquement à titre descriptif et exclu des calculs structurels.
* *(Insérer ici la figure `figures/sujet2_graphe_initial.png`.)*

### 3. Méthodes et algorithmes
* **Connexité et métriques globales** : composantes connexes, densité, clustering moyen, diamètre et distance géodésique moyenne.
* **Centralités** : degré normalisé, centralité d'intermédiarité (tous plus courts chemins normalisés par $\binom{n-1}{2}$) et proximité.
* **Vulnérabilité** : détection des ponts (`nx.bridges`) et points d'articulation (`nx.articulation_points`), suivie d'une simulation de rupture ciblée sur une copie du graphe.
* **Communautés (option)** : algorithme de Louvain (`seed=42`) et modularité gloutonne, évalués par la modularité de Newman-Girvan.

### 4. Résultats et comparaison
* **Structure globale** : 1 composante connexe (24 sommets), densité $0{,}1232$, clustering moyen $0{,}0000$, diamètre $9$, distance moyenne $3{,}8297$.
* **Ponts et articulations** : 2 ponts (`S08–S09` et `S16–S17`) et 4 points d'articulation (`S08`, `S09`, `S16`, `S17`).
* **Comparaison Degré vs Intermédiarité** *(insérer `figures/sujet2_comparaison_centralites.png` et `figures/sujet2_reseau_annote.png`)* :

| Rang | Sommet (Top Intermédiarité) | Degré | Centralité degré | Intermédiarité | Articulation |
|---|---|---|---|---|---|
| 1 | `S09` | 4 | 0,1739 | **0,5652** | Oui |
| 2 | `S16` | 3 | 0,1304 | **0,5099** | Oui |
| 3 | `S17` | 4 | 0,1739 | **0,4618** | Oui |
| 4 | `S08` | 3 | 0,1304 | **0,4480** | Oui |
| 5 | `S01` | 3 | 0,1304 | 0,1805 | Non |

* **Simulation de rupture** *(insérer `figures/sujet2_rupture_lien.png`)* : la suppression du pont `S08–S09` fragmente le graphe en **2 composantes** `[16, 8]`, tandis que la suppression du lien interne `S09–S16` maintient 1 composante mais augmente le diamètre de **9 à 12** (+33,3 %) et la distance moyenne de **3,83 à 4,81** (+25,6 %).
* **Communautés** : Louvain et Greedy Modularity trouvent tous deux 3 communautés (modularité $= 0{,}6068$), identiques aux 3 blocs de `communaute_simulee`.

### 5. Discussion et limites
* **Données entièrement synthétiques** : les 24 comptes et 34 liens sont un jeu pédagogique simplifié ; les résultats ne doivent pas être généralisés à un réseau social réel.
* **Statut de `communaute_simulee`** : ce champ reflète le processus de génération des données, pas une vérité sociologique.
* **Modèle binaire et statique** : l'absence de pondération (fréquence d'interaction), de direction (qui suit qui) et de temporalité limite le réalisme.
* **Sensibilité structurelle** : l'architecture repose sur 2 ponts uniques ; la robustesse du réseau est donc très faible face à des pannes ou suppressions ciblées.

### 6. Conclusion et perspectives
Les comptes **`S08`, `S09`, `S16`, `S17`** et les liens **`S08–S09` et `S16–S17`** assurent à eux seuls l'interconnexion des trois groupes du réseau. La perte d'un seul pont isole immédiatement 8 comptes du reste du réseau.  
**Amélioration proposée** : ajouter au moins un lien redondant entre le groupe 1 et le groupe 3 (ou doubler les liaisons inter-groupes) afin d'éliminer les ponts et de rendre le graphe 2-arête-connexe.

### 7. Références et instructions de reproduction
* **Outils** : Python 3.12, NetworkX 3.7, Pandas 2.3.3, Matplotlib 3.11.2.
* **Installation et génération des figures/tableaux** (depuis la racine du dépôt) :
  ```powershell
  python -m venv .venv
  .venv\Scripts\Activate.ps1
  python -m pip install -r requirements.txt
  python codes/sujet2_social_A_COMPLETER.py
  ```
* Cette commande crée automatiquement :
  * les 4 figures dans `figures/` (`sujet2_graphe_initial.png`, `sujet2_reseau_annote.png`, `sujet2_comparaison_centralites.png`, `sujet2_rupture_lien.png`) ;
  * les 4 tableaux dans `resultats/` (`sujet2_centralites.csv`, `sujet2_top5_comparaison.csv`, `sujet2_comparaison_rupture.csv`, `sujet2_communautes_comparaison.csv`).
* Voir aussi [README_SUJET2.md](file:///c:/Users/Timot/ecole/TheorieDesGraphs/README_SUJET2.md).
