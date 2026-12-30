"""Mesure les performances sur les vidéos listées dans data/annotations.csv.

Usage : python evaluate.py --split validation   (pour régler les seuils)
        python evaluate.py --split test         (une seule fois, à la fin)
        python evaluate.py --split binome       (vidéos filmées par le binôme)
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

from exercises import EXERCICES
from video import analyser_video


def evaluer_video(fichier, exercice, reel, lissage):
    coach = analyser_video(Path("data/videos") / fichier, lissage=lissage)
    # On compte les répétitions du bon exercice : une confusion compte comme une erreur
    compte = len(coach.compteurs[exercice].repetitions)
    return {"fichier": fichier, "exercice réel": exercice,
            "exercice prédit": coach.exercice_principal(),
            "réel": reel, "compté": compte, "erreur": abs(compte - reel)}


def evaluer(annotations, lissage):
    # 3 vidéos en parallèle pour aller plus vite
    with ProcessPoolExecutor(3) as executeur:
        return pd.DataFrame(executeur.map(
            evaluer_video, annotations["fichier"], annotations["exercice"],
            annotations["repetitions"], [lissage] * len(annotations)))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=["validation", "test", "binome"], default="validation")
    split = parser.parse_args().split

    annotations = pd.read_csv("data/annotations.csv")
    annotations = annotations[annotations["split"] == split]
    if annotations.empty:
        raise SystemExit(f"Aucune vidéo '{split}' dans data/annotations.csv")
    inconnus = set(annotations["exercice"]) - set(EXERCICES)
    if inconnus:
        raise SystemExit(f"Exercices inconnus : {inconnus}. Choix : {list(EXERCICES)}")

    Path("resultats").mkdir(exist_ok=True)
    resume = []
    # Baseline sans lissage, puis notre version avec lissage
    for nom, lissage in [("sans_lissage", 1.0), ("avec_lissage", 0.8)]:
        r = evaluer(annotations, lissage)
        r.to_csv(f"resultats/{split}_{nom}.csv", index=False, encoding="utf-8-sig")
        print(f"\n--- {nom} ---\n{r.to_string(index=False)}")
        resume.append({"version": nom, "vidéos": len(r),
                       "erreur moyenne (MAE)": round(r["erreur"].mean(), 2),
                       "comptage exact (%)": round(100 * (r["erreur"] == 0).mean(), 1),
                       "exercice reconnu (%)": round(
                           100 * (r["exercice réel"] == r["exercice prédit"]).mean(), 1)})
    resume = pd.DataFrame(resume)
    resume.to_csv(f"resultats/{split}_resume.csv", index=False, encoding="utf-8-sig")
    print(f"\n=== Résumé ({split}) ===\n{resume.to_string(index=False)}")


if __name__ == "__main__":
    main()
