# Réseau social · visuels pour la soutenance

Pour la présentation produit, commencez par le [pitch Maillage](Pitch_Maillage/Maillage_pitch_produit.pptx)
et suivez le [conducteur de 17 minutes](Conducteur_17_minutes.md), qui renvoie
au [scénario de démo](Pitch_Maillage/Scenario_demo.md). Les visuels ci-dessous
servent d’annexe technique.

Le PDF rassemble les 13 visuels dans l’ordre du dossier `PNG`. Chaque PNG fait
1 920 × 1 080 pixels, au format 16:9.

## Parcours conseillé

| Visuel | Point à expliquer |
|---|---|
| 01 · Question | Quels comptes et quels liens maintiennent la connexité entre groupes ? |
| 02 · Modèle | Un compte est un sommet. Un lien mutuel est une arête. Les trois couleurs indiquent les groupes simulés. |
| 03 · Centralités | S16 et S14 ont tous les deux trois voisins. S16 intervient dans bien davantage de plus courts chemins. |
| 05 · Points fragiles | Montrer les deux ponts et les quatre points d’articulation sur le graphe. |
| 06 · Rupture | Retirer S08–S09 sépare les 24 comptes en composantes de 16 et 8. Les 128 paires perdues correspondent à 16 × 8. |
| 09 · Détour | Deux liaisons entre groupes permettent un détour. Démontrer le passage de 1 à 3 sauts, puis l’absence de chemin après la deuxième rupture. |
| 10 · Renfort | Ajouter S07–S18 rend les deux ponts d’origine redondants. Retirer ensuite S08–S09 laisse les 24 comptes connectés. |
| 13 · Synthèse | Conclure sur les trois effets observés et rappeler que les comptes et les liens sont synthétiques. |

## Visuels de réserve

- **04** présente les deux Top 5. À utiliser pour détailler le choix de l’intermédiarité.
- **07** compare un pont à un lien interne. En retirant S09–S16, le réseau reste connecté et compte trois ponts au lieu de deux.
- **08** montre la différence entre le retrait d’un compte et celui d’un lien.
- **11** compare une détection Louvain aux groupes simulés. Les groupes coïncident sur ces données.
- **12** valide les ponts en essayant chacun des 34 retraits possibles.

## Régénérer les supports

Depuis la racine du dépôt, avec l’environnement Python du projet, lancer
`python Visuels_oral/generer_visuels.py` pour reconstruire les PNG et le PDF
de l’annexe. Pour régénérer aussi les PowerPoint et le pitch, installer
`python-pptx`, puis lancer les commandes suivantes.

```powershell
python -m pip install python-pptx
python Visuels_oral/generer_visuels.py --powerpoint
python Visuels_oral/generer_pitch_maillage.py
```

Le pitch utilise la capture de l’audit fournie dans
`Pitch_Maillage/Interface_audit.png`.
