# Documentation technique : Smart Gym Assistant

**Réalisé par :** Emna Mkhinini et Ines Hmila  

**Projet semestriel 4, Sujet 5 : Landmark Tracking**, 5ème année Génie Informatique DS, 2026-2027  
**Code :** https://github.com/emna-mkhinini/smart-gym-assistant

## 1. Problématique
Une personne qui s'entraîne seule n'a pas de retour sur ses mouvements. L'application
compte ses répétitions et signale les erreurs simples, avec une seule caméra.

Les points du corps ne sont donc pas seulement affichés : ils servent à reconnaître
l'exercice, à compter et à conseiller.

### Cadrage du projet
- **Utilisateurs** : les personnes qui s'entraînent seules, par exemple à la maison.
- **Scénarios** : l'utilisateur filme son exercice puis charge la vidéo, ou il utilise la webcam.
  Il choisit un objectif, puis il consulte son bilan.
- **Solutions existantes** : un coach corrige les mouvements, mais il n'est pas toujours
  disponible. Une vidéo d'exercices montre le mouvement, mais elle ne voit pas l'utilisateur.
  Notre application compte et donne un conseil simple.
- **Faisabilité** : un PC et une caméra suffisent. MediaPipe est déjà entraîné et fonctionne
  sans carte graphique.

## 2. Architecture
`Vidéo / webcam → MediaPipe Pose → lissage → angles → reconnaissance + compteur → interface`

| Étape | Fichier | Entrée → sortie |
|---|---|---|
| Points et lissage | `pose.py` | image → points du corps en 2D et en 3D |
| Angles | `angles.py` | points → angles du coude, du genou, du dos, du corps |
| Logique métier | `exercises.py` | angles → exercice, phase, répétitions, conseils |
| Rythme | `rythme.py` | durée d'une répétition → conseil |
| Vidéo | `video.py` | vidéo → vidéo annotée et liste des répétitions |
| Objectif | `objectif.py` | nombre de répétitions et objectif → message du bilan |
| Interface | `app.py` | vidéo ou webcam → affichage, bilan, export CSV |
| Évaluation | `evaluate.py` | vidéos annotées → tableaux dans `resultats/` |

Les vidéos sont analysées à 15 images par seconde, avec un plus grand côté de 720 pixels
au maximum, pour réduire le temps de calcul.

**Outils** : Python 3.12, MediaPipe 0.10.21, OpenCV 4.11, NumPy 1.26, Streamlit 1.60.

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
- **Lissage** : `position = 0.8 × nouvelle + 0.2 × ancienne`, pour réduire les tremblements.
- **Côté** : on utilise le côté du corps le plus visible.
- **Angle** : angle entre deux segments, par produit scalaire. Bras tendu = 180°.
  Le genou est mesuré en 3D (vu de face, un genou plié paraît droit en 2D) ; les autres angles
  sont en 2D, où le coude donne une amplitude plus nette.
- **Compteur** : tendu → plié → tendu = 1 répétition. Les deux seuils éloignés évitent
  de compter plusieurs fois le même mouvement.
- **Reconnaissance** : un compteur par exercice tourne en parallèle, et n'avance que si la
  position du corps correspond (allongé : push-up ; debout, genoux pliés : squat ; debout,
  jambes tendues et coude plié : curl).

| Exercice | Angle | Tendu | Plié | Objectif | Erreur de posture |
|---|---|---|---|---|---|
| Squat | genou (3D) | ≥ 145° | ≤ 110° | ≤ 90° | dos penché > 50° |
| Push-up | coude | ≥ 140° | ≤ 120° | ≤ 100° | corps plié < 155° |
| Biceps curl | coude | ≥ 140° | ≤ 75° | ≤ 55° | coude écarté > 40° |

Une répétition de moins d'une seconde donne le conseil « Ralentissez le mouvement » ; plus de
6 secondes, « Gardez un rythme régulier » (`rythme.py`). Ces deux limites sont choisies par bon
sens, elles ne sont pas mesurées sur les vidéos.
Un point caché pendant moins de 0,5 s ne remet pas le compteur à zéro.
Les seuils ont été réglés sur les vidéos de validation.

## 5. Données
- **Validation** : 16 vidéos Mixkit, environ 13 personnes, utilisées pour régler les seuils.
- **Test** : 4 autres vidéos Mixkit (3 push-up, 1 squat), 4 personnes, jamais utilisées pour
  régler. Aucune nouvelle vidéo de curl adaptée n'a été trouvée.
- Sources et licences : `data/SOURCES.md`. Répétitions comptées à la main avant de lancer
  l'application, sur une image toutes les 0,4 s.
- **Binôme** : 2 vidéos de 3 squats filmées par nous, à la maison : une de face, une de profil.


## 6. Expérimentations et résultats
Mesures : erreur moyenne de comptage (MAE), pourcentage de vidéos au comptage exact,
pourcentage d'exercices reconnus. Baseline : la même méthode **sans lissage**.

### Première version : échec de généralisation
Réglée sur 8 vidéos (comptage exact : 62,5 %), la première version n'a compté juste que
**1 vidéo sur 6** sur des vidéos nouvelles (`resultats/test_v1/`). Causes et corrections :

| Cause | Correction |
|---|---|
| Genou qui paraît droit quand la personne n'est pas de profil | Angle du genou en 3D |
| Hanche hors de l'image pendant un curl | Vérifier que le coude est sous l'épaule |
| Vidéo qui commence au milieu d'un mouvement | Accepter un départ à moitié tendu |
| Personne debout prise pour un push-up | Dos entre 55° et 125° seulement |

Ces 6 vidéos ont servi à corriger : elles font maintenant partie de la validation, et un
nouveau jeu de test a été constitué.

### Version finale

| Jeu | Version | MAE | Comptage exact | Exercice reconnu |
|---|---|---|---|---|
| Validation (16) | Sans lissage | 1,12 | 75 % | 81,2 % |
| Validation (16) | Avec lissage | 1,12 | 75 % | 81,2 % |
| **Test (4)** | Sans lissage | 4,25 | 50 % | 75 % |
| **Test (4)** | **Avec lissage** | **4,00** | **75 %** | **75 %** |

Avec 4 vidéos, le test donne une indication, pas une preuve. La MAE du test vient d'une seule
vidéo (0 au lieu de 16). L'écart entre les versions avec et sans lissage tient à une répétition.

Détail du test (avec lissage) :

| Vidéo | Réel | Compté | Résultat |
|---|---|---|---|
| `pushup_test1` | 16 | 0 | Raté |
| `pushup_test2` | 6 | 6 | Exact |
| `pushup_test3` | 4 | 4 | Exact |
| `squat_test1` | 5 | 5 | Exact |

Les 19 tests unitaires (`tests/`) vérifient la logique : 13 avec des angles simulés, 3 pour
le message de l'objectif et 3 pour le rythme.

### Nos propres vidéos

| Vidéo | Réel | Première analyse | Après correction |
|---|---|---|---|
| `squat_binome1` (de face) | 3 | 1 | 1 |
| `squat_binome2` (de profil, téléphone debout) | 3 | 0 | **3** |

Ces vidéos ont révélé un bug : un téléphone tenu debout enregistre une image couchée avec une
balise de rotation, que l'application ignorait. Elle est maintenant appliquée (`video.py`).
Aucun seuil n'a été modifié. Comme `squat_binome2` a servi à trouver ce bug, son résultat
corrigé n'est pas un test sur une vidéo inédite.

### Analyse des erreurs
- `squat_binome1` (1 au lieu de 3) : la vidéo commence pendant le premier squat et s'arrête avant
  la fin du dernier. Seul le squat du milieu est complet (tendu, plié, tendu).
- `pushup_test1` (0 au lieu de 16) et `pushup_web4` (0 au lieu de 5) : la caméra est en biais,
  le coude se plie vers elle ou à l'opposé, et l'angle mesuré reste presque droit.
- `pushup_web6` (0 au lieu de 11) : push-up filmé de face, le corps n'apparaît pas allongé.
- `curl_web2` (0 au lieu de 1) : le disque de la barre cache le bras.
- `pushup_web5` (10 au lieu de 9) : le dernier mouvement, pour se relever, est compté.

## 7. Limites
- Une répétition coupée au début ou à la fin de la vidéo peut ne pas être comptée : il faut rester
  debout une seconde avant et après.
- Push-up et curl : la caméra doit être de profil. Le squat est plus tolérant.
- Une seule personne à la fois.
- Un curl compte le bras le plus visible ; les bras alternés ne sont pas gérés.
- Les conseils sont simples et ne remplacent pas un coach.

## 8. Conclusion
L'application reconnaît trois exercices, compte les répétitions et donne un conseil après
chacune. Elle compte juste 3 vidéos de test sur 4 et fonctionne mieux quand la caméra est de
profil.

Pistes d'amélioration : tester plus de vidéos, surtout des curls, mesurer YOLO-Pose sur les
mêmes vidéos et prévenir l'utilisateur quand la caméra est mal placée.

## 9. Contributions

| Membre | Parties publiées | Fichiers principaux |
|---|---|---|
| **Emna Mkhinini** | Version initiale, correction de la rotation des vidéos, évaluation, conseil sur le rythme | `pose.py`, `angles.py`, `exercises.py`, `video.py`, `evaluate.py`, `rythme.py` |
| **Ines Hmila** | Objectif de répétitions et son test, affichage dans l'interface, guide d'utilisation | `objectif.py`, `app.py`, `docs/guide_utilisation.md` |

