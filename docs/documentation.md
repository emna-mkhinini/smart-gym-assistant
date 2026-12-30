# Documentation technique : Smart Gym Assistant

## 1. Problématique
Une personne qui s'entraîne seule n'a pas de retour sur ses mouvements. L'application
compte ses répétitions et signale les erreurs simples, avec une seule caméra.

## 2. Architecture
`Vidéo / webcam → MediaPipe Pose → lissage → angles → reconnaissance + compteur → interface`

## 3. Choix du modèle

| Modèle | Points | Avantages | Inconvénients |
|---|---|---|---|
| **MediaPipe Pose** (retenu) | 33 | Conçu pour le temps réel, suivi intégré, pas de GPU nécessaire | Une seule personne |
| YOLO-Pose | 17 | Plusieurs personnes | Dépend de PyTorch, plus lourd à installer |
| MoveNet | 17 | Rapide | Pas de points des pieds |

Une seule personne est filmée : MediaPipe suffit. Cette comparaison repose sur les
caractéristiques des modèles, pas sur des mesures faites dans ce projet.
Pas de fine-tuning : le modèle détecte déjà les points du corps dont nous avons besoin.

## 4. Méthode
- **Suivi temporel** : MediaPipe suit la personne d'une image à l'autre.
- **Lissage** : `position = 0.6 × nouvelle + 0.4 × ancienne`, pour réduire les tremblements.
- **Côté** : on utilise le côté du corps le plus visible.
- **Angle** : angle entre deux segments, par produit scalaire. Bras tendu = 180°.
- **Compteur** : tendu → plié → tendu = 1 répétition. Les deux seuils éloignés évitent
  de compter plusieurs fois le même mouvement.
- **Reconnaissance** : un compteur par exercice tourne en parallèle, et n'avance que si la
  position du corps correspond (allongé : push-up ; debout, genoux pliés : squat ; debout,
  jambes tendues et coude plié : curl).

| Exercice | Angle | Tendu | Plié | Objectif | Erreur de posture |
|---|---|---|---|---|---|
| Squat | genou | ≥ 160° | ≤ 125° | ≤ 100° | dos penché > 50° |
| Push-up | coude | ≥ 140° | ≤ 120° | ≤ 100° | corps plié < 155° |
| Biceps curl | coude | ≥ 140° | ≤ 75° | ≤ 55° | coude écarté > 40° |

Une répétition de moins d'une seconde donne le conseil « Ralentissez le mouvement ».
Un point caché pendant moins de 0,5 s ne remet pas le compteur à zéro.
Les seuils ont été réglés sur les vidéos de validation.

## 5. Données
- **Validation** : 8 vidéos libres de Mixkit, 7 personnes (voir `data/SOURCES.md`).
- **Test : À COMPLÉTER** avec les vidéos filmées par le binôme (nombre, personnes, lieu,
  caméra, accord des personnes filmées).

Validation et test sont séparés **par personne** pour éviter les fuites de données.

## 6. Expérimentations et résultats
Mesures : erreur moyenne de comptage (MAE), pourcentage de vidéos au comptage exact,
pourcentage d'exercices reconnus. Baseline : la même méthode **sans lissage**.

### Validation (8 vidéos Mixkit)

| Version | MAE | Comptage exact | Exercice reconnu |
|---|---|---|---|
| Sans lissage (baseline) | 0,25 | 75 % | 87,5 % |
| Avec lissage | 0,38 | 62,5 % | 87,5 % |

Les seuils ont été réglés sur ces mêmes vidéos : ces chiffres sont donc optimistes.
Sur ces 8 vidéos, le lissage n'améliore pas le comptage.

### Analyse des erreurs
- `squat_web1` (1 au lieu de 2) : la vidéo commence au milieu du premier squat. Le compteur
  attend d'abord la position tendue.
- `curl_web2` (0 au lieu de 1) : le disque de la barre cache le bras, l'angle mesuré est faux.
- `pushup_web2` (4 au lieu de 5, avec lissage seulement) : la vidéo s'arrête juste à la fin de
  la dernière répétition, et le lissage retarde légèrement l'angle.

### Test
**À COMPLÉTER** avec `resultats/test_resume.csv` (vidéos du binôme, jamais utilisées pour régler).

## 7. Limites
- La caméra doit être de profil : les angles sont calculés en 2D.
- Une seule personne à la fois.
- Un curl compte le bras le plus visible ; les bras alternés ne sont pas gérés.
- Les conseils sont simples et ne remplacent pas un coach.
