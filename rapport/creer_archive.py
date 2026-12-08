"""Assemble et vérifie l’archive de remise du groupe 02."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


RACINE = Path(__file__).resolve().parents[1]
SOURCES = (
    "README_SUJET2.md",
    "EXPLICATIONS_ET_RAPPORT_SUJET2.md",
    "requirements.txt",
    "rapport/Rapport_Groupe02.pdf",
    "figures/sujet2_graphe_initial.png",
    "figures/sujet2_reseau_annote.png",
    "figures/sujet2_comparaison_centralites.png",
    "figures/sujet2_rupture_lien.png",
    "resultats/sujet2_centralites.csv",
    "resultats/sujet2_top5_comparaison.csv",
    "resultats/sujet2_comparaison_rupture.csv",
    "resultats/sujet2_communautes_comparaison.csv",
)


def main():
    fichiers = {RACINE / nom for nom in SOURCES}
    manquants = sorted(str(f.relative_to(RACINE)) for f in fichiers if not f.is_file())
    if manquants:
        raise SystemExit("Générez d’abord le rapport et les résultats. Fichiers manquants : " + ", ".join(manquants))
    for motif in ("codes/*.py", "tests/test_*.py", "donnees/*.csv", "rapport/*.py"):
        fichiers.update(RACINE.glob(motif))
    extensions = {".md", ".py", ".pdf", ".png", ".pptx"}
    fichiers.update(f for f in (RACINE / "Visuels_oral").rglob("*") if f.is_file() and f.suffix in extensions)
    cible = RACINE / "Groupe02_Projet_Graphes.zip"
    temporaire = cible.with_suffix(".zip.tmp")
    try:
        with ZipFile(temporaire, "w", compression=ZIP_DEFLATED) as archive:
            for fichier in sorted(fichiers):
                archive.write(fichier, fichier.relative_to(RACINE).as_posix())
        with ZipFile(temporaire) as archive:
            erreur = archive.testzip()
            if erreur:
                raise OSError(f"Échec du contrôle d’intégrité pour {erreur}")
        temporaire.replace(cible)
    finally:
        temporaire.unlink(missing_ok=True)
    print(f"{cible} ({len(fichiers)} fichiers)")


if __name__ == "__main__":
    main()
