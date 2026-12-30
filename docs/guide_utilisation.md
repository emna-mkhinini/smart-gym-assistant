# Guide d'utilisation

## 1. Comment lancer l'application ?
Il faut d'abord faire l'installation expliquée dans le `README.md` (une seule fois).
Ensuite, on ouvre un terminal dans le dossier du projet et on tape :

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

L'application s'ouvre dans le navigateur. Pour l'arrêter, on fait `Ctrl + C` dans le terminal.

## 2. Comment bien se filmer ?
On pose le téléphone ou la caméra de profil, avec le corps entier dans l'image et une bonne
lumière. Il faut être seul devant la caméra. On reste une seconde sans bouger avant et après
l'exercice, sinon la première ou la dernière répétition peut ne pas être comptée.

## 3. Comment analyser une vidéo ?
Dans le menu de gauche, on garde la source « Vidéo » et on choisit l'exercice, ou « Automatique »
pour que l'application le reconnaisse. On ajoute ensuite sa vidéo (mp4, mov, avi ou mkv) et on
clique sur « Analyser ». À la fin, la vidéo s'affiche avec le squelette, le compteur et les
conseils, puis le bilan apparaît en dessous.

## 4. Comment utiliser la webcam ?
On choisit la source « Webcam », puis on active « Démarrer la webcam ». Le compteur et les
conseils s'affichent en direct pendant l'exercice. Quand on a fini, on désactive le bouton pour
voir le bilan. Si la webcam est introuvable, il faut fermer les autres applications qui l'utilisent.

## 5. Comment choisir un objectif et lire le bilan ?
Dans le menu de gauche, on règle « Objectif de répétitions » entre 1 et 100 (10 au départ).
Le bilan affiche « Objectif atteint ! » ou le nombre de répétitions qui manquent. Il donne aussi
le nombre de répétitions, celles qui sont bien exécutées, la durée moyenne et un conseil pour
chaque répétition. On peut télécharger ce tableau en CSV.
