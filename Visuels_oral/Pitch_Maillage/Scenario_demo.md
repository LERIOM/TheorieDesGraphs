# Maillage · démo produit en trois minutes

**Public fictif.** Une personne qui organise les échanges entre groupes et dispose d’un budget d’une seule nouvelle liaison.

**Ouverture, 20 secondes.** « Avec un seul lien à ajouter, où faut-il le placer pour que le plus de comptes possible puissent encore se joindre après une panne ? »

| Durée | Action à l’écran | Résultat à commenter |
|---|---|---|
| 35 s | Sur le réseau du sujet, retirer `S08–S09`, puis réinitialiser. | Les 24 comptes se séparent en groupes de 16 et 8. Cela fait 128 paires qui perdent tout chemin. |
| 45 s | Ouvrir **Audit de résilience**, choisir **1** rupture, comparer `S01–S03` au plan conseillé `S01–S17`. | Les deux ajouts ont le même coût. L’ajout local garantit 148 paires. Le lien conseillé garantit 276 paires. |
| 35 s | Appliquer le plan conseillé, puis retirer à nouveau `S08–S09`. | Les 24 comptes restent connectés. L’audit a aussi testé le cas où le nouveau lien lui-même tombe. |
| 30 s | Réinitialiser le réseau du sujet, rouvrir l’audit et choisir **2** ruptures. | Avec un seul renfort, le meilleur choix garantit 148 paires sur 276. La protection dépend du nombre de ruptures simultanées. |
| 15 s | Terminer sur le comparatif exportable. | L’utilisateur peut expliquer son choix, reproduire la panne et conserver le résultat dans un CSV. |

Si le jury demande une autre configuration, ouvrir **Deux liaisons** et choisir
**2** ruptures. Le pire cas passe de **12 à 28 paires joignables sur 28** avec
un lien supplémentaire. Avec une seule rupture, les 28 paires sont déjà
joignables et Maillage conseille de conserver le réseau tel quel.

Pour les questions de graphes, reprendre les visuels de l’annexe sur
l’intermédiarité, les points d’articulation et Louvain.
