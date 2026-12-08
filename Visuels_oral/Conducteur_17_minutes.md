# Maillage · conducteur de soutenance

L’exposé dure **17 minutes**, suivi de **5 minutes de questions**. Le pitch
produit donne le fil conducteur et l’annexe fournit les figures techniques.
Répartissez les cinq temps entre les membres pour que chacun présente une
partie. La personne qui pilote l’interface peut préparer les deux réseaux
pendant la transition.

| Temps | Contenu et preuve à montrer | Supports |
|---|---|---|
| 0:00–2:00 | Présenter le réseau fictif et poser la question du budget d’un lien. | Pitch 01–02 |
| 2:00–5:00 | Justifier comptes, liens mutuels, absence de poids et rôle des groupes simulés. Présenter le second réseau. | Annexe 02 et 09 |
| 5:00–9:00 | Expliquer degré, intermédiarité, ponts et points d’articulation. Justifier le calcul du Top 5 et la validation manuelle de S08. | Annexe 03–05, rapport p. 2–3 |
| 9:00–14:00 | Comparer les ruptures et faire la démo produit en trois minutes. Montrer la garantie à deux ruptures et le trajet témoin sur le second réseau. | Pitch 03–06, annexe 06–07 et 09 |
| 14:00–17:00 | Conclure sur le lien recommandé, les limites du modèle et la portée précise de la garantie. | Pitch 07 et rapport p. 6 |

La [démo en trois minutes](Pitch_Maillage/Scenario_demo.md) détaille les
clics. Si l’interface devient indisponible, la diapositive 04 du pitch
reprend l’écran réel de l’audit et la diapositive 05 montre l’état après
renfort et rupture.

## Questions à préparer

- **D’où viennent les 128 paires perdues ?** La rupture sépare 8 comptes de 16
  autres. Il y a 8 × 16 paires entre ces deux composantes.
- **Le lien recommandé peut-il lui-même tomber ?** Oui. Le calcul inclut les
  scénarios qui suppriment le nouveau lien.
- **Pourquoi 148 paires au mieux à deux ruptures ?** L’audit évalue chaque
  liaison absente et toutes les pannes de deux liens. Aucun plan à un seul
  ajout n’obtient une meilleure valeur minimale pour ce réseau.
- **À quoi correspond cette garantie ?** À des chemins existants dans le
  graphe synthétique après les suppressions considérées.
