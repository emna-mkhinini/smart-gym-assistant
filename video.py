"""Étape 4 : appliquer pose -> angles -> coach à chaque image d'une vidéo."""
import cv2
import imageio_ffmpeg

from angles import calculer_angles
from exercises import Coach
from pose import SuiviPose

FPS_ANALYSE = 15      # 15 images/s suffisent et c'est deux fois plus rapide
TAILLE_MAX = 720      # plus grand côté de l'image, en pixels


def redimensionner(image):
    h, l = image.shape[:2]
    facteur = min(1, TAILLE_MAX / max(h, l))
    # Dimensions paires : obligatoire pour la vidéo H.264
    return cv2.resize(image, (int(l * facteur) // 2 * 2, int(h * facteur) // 2 * 2))


def afficher_resultats(image, coach):
    """Écrit l'exercice, le compteur et le conseil sur l'image."""
    lignes = [
        (coach.exercice or "Exercice : ...", (255, 255, 255)),
        (f"Repetitions : {coach.total}   Phase : {coach.phase}", (255, 255, 255)),
        (coach.conseil, (0, 255, 0) if coach.conseil == "Bien !" else (0, 200, 255)),
    ]
    cv2.rectangle(image, (0, 0), (image.shape[1], 92), (40, 40, 40), -1)
    for i, (texte, couleur) in enumerate(lignes):
        cv2.putText(image, texte, (10, 26 + 28 * i), cv2.FONT_HERSHEY_SIMPLEX, 0.6, couleur, 2)


def analyser_image(image, suivi, coach, temps):
    """Traite une image ; utilisée pour les vidéos ET pour la webcam."""
    points, points_3d = suivi.traiter(image)
    coach.mettre_a_jour(calculer_angles(points, points_3d), temps)
    afficher_resultats(image, coach)


def analyser_video(chemin, exercice="Automatique", sortie=None, lissage=0.8, progression=None):
    """Analyse une vidéo entière et renvoie le coach avec ses résultats."""
    capture = cv2.VideoCapture(str(chemin))
    if not capture.isOpened():
        raise ValueError(f"Impossible d'ouvrir la vidéo : {chemin}")
    # Un téléphone tenu debout enregistre une image couchée + une balise de rotation
    capture.set(cv2.CAP_PROP_ORIENTATION_AUTO, 1)
    fps = capture.get(cv2.CAP_PROP_FPS) or 30
    nb_images = capture.get(cv2.CAP_PROP_FRAME_COUNT) or 1
    pas = max(1, round(fps / FPS_ANALYSE))

    suivi, coach, ecrivain = SuiviPose(lissage), Coach(exercice), None
    numero = 0
    try:
        while True:
            ok, image = capture.read()
            if not ok:
                break
            if numero % pas == 0:
                image = redimensionner(image)
                analyser_image(image, suivi, coach, numero / fps)
                if sortie:
                    if ecrivain is None:
                        ecrivain = imageio_ffmpeg.write_frames(
                            str(sortie), (image.shape[1], image.shape[0]), pix_fmt_in="bgr24",
                            fps=fps / pas, macro_block_size=2)
                        ecrivain.send(None)
                    ecrivain.send(image.tobytes())
                if progression:
                    progression(min(1.0, numero / nb_images))
            numero += 1
    finally:
        capture.release()
        suivi.fermer()
        if ecrivain:
            ecrivain.close()
    if numero == 0:
        raise ValueError(f"Aucune image lisible dans : {chemin}")
    return coach
