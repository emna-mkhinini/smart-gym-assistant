# 🏋️ Smart Gym Assistant

Coach sportif virtuel (Projet semestriel 4, Sujet 5 : Landmark Tracking).
L'application suit les points du corps dans une vidéo ou à la webcam, reconnaît
l'exercice (**squat, push-up, biceps curl**), compte les répétitions et donne des conseils.

**Réalisé par :** Emna Mkhinini et Ines Hmila. **Encadrante :** Dr. Ing. Rihab Laajili.

**Vidéo de démonstration :** [voir la vidéo (1 min 26)](https://drive.google.com/file/d/1GYaMTDmK4eIx3ZUImj8DuO5TsQkVoe1R/view?usp=sharing)

## Installation (Python 3.12, Windows)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Lancement

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Filmez **de profil**, une seule personne, corps entier visible. Restez debout une seconde avant
et après l'exercice.

## Fonctionnement

`image → points du corps → angles → phase (tendu / plié) → compteur + conseils`

| Fichier | Rôle |
|---|---|
| `pose.py` | Détection et suivi des points (MediaPipe) + lissage |
| `angles.py` | Calcul des angles du coude, du genou, du dos... |
| `exercises.py` | Reconnaissance, compteur, conseils. **Les seuils sont ici** |
| `video.py` | Applique les étapes à toute une vidéo |
| `rythme.py` | Conseil si la répétition est trop rapide ou trop lente |
| `objectif.py` | Compare les répétitions à l'objectif choisi |
| `app.py` | Interface Streamlit |
| `evaluate.py` | Mesure des performances |
| `tests/` | Tests du comptage (angles simulés), de l'objectif et du rythme |

## Évaluation

1. Mettre les vidéos dans `data/videos/`.
2. Ajouter une ligne par vidéo dans `data/annotations.csv` :

```csv
fichier,exercice,repetitions,personne,split
squat_p1_01.mp4,Squat,10,p1,validation
squat_p3_01.mp4,Squat,8,p3,test
```

`exercice` : `Squat`, `Push-up` ou `Biceps curl`. `split` : `validation`, `test` ou `binome`.
Une même personne ne doit pas être dans les deux splits.

3. Lancer :

```powershell
.\.venv\Scripts\python.exe evaluate.py --split validation
.\.venv\Scripts\python.exe evaluate.py --split test
```

Les résultats sont enregistrés dans `resultats/`.

Résultats de la version finale (avec lissage), sur des vidéos Mixkit :

| Jeu | MAE | Comptage exact | Exercice reconnu |
|---|---|---|---|
| Validation (16 vidéos, seuils réglés dessus) | 1,12 | 75 % | 81,2 % |
| Test (4 vidéos jamais utilisées, sans curl) | 4,00 | 75 % | 75 % |

Sur nos 2 vidéos de squat (`--split binome`) : 1 sur 3 et 3 sur 3, après correction d'un bug de rotation.

Les vidéos ne sont pas dans le dépôt : voir `data/SOURCES.md` pour les télécharger.
Analyse des erreurs et limites : `docs/documentation.md`.
Mode d'emploi de l'application : `docs/guide_utilisation.md`.

## Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover tests
```

## Confidentialité

Le traitement est fait en local. Les vidéos ne sont pas publiées sur GitHub (`.gitignore`).
