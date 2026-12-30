"""Étape 1 : trouver les points du corps avec MediaPipe Pose et les suivre."""
import cv2
import mediapipe as mp
import numpy as np

mp_pose = mp.solutions.pose
mp_dessin = mp.solutions.drawing_utils

# Numéros MediaPipe des points utiles : (côté gauche, côté droit)
NUMEROS = {
    "epaule": (11, 12),
    "coude": (13, 14),
    "poignet": (15, 16),
    "hanche": (23, 24),
    "genou": (25, 26),
    "cheville": (27, 28),
}
VISIBILITE_MIN = 0.5


class SuiviPose:
    """Détecte les points dans chaque image et lisse leur position dans le temps."""

    def __init__(self, lissage=0.8):
        # lissage = poids de la nouvelle position (1 = aucun lissage)
        self.lissage = lissage
        self.modele = mp_pose.Pose(model_complexity=1, min_detection_confidence=0.5,
                                   min_tracking_confidence=0.5)
        self.precedents = {}   # dernières positions lissées
        self.cote = 0          # 0 = gauche, 1 = droite

    def traiter(self, image):
        """Dessine le squelette sur l'image (BGR) et renvoie deux dictionnaires :
        les points en pixels {nom: (x, y)} et en 3D, en mètres {nom: (x, y, z)}.

        Seuls les points visibles du côté le mieux filmé sont renvoyés.
        """
        resultat = self.modele.process(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
        if not resultat.pose_landmarks:
            self.precedents = {}
            return {}, {}

        landmarks = resultat.pose_landmarks.landmark
        monde = resultat.pose_world_landmarks.landmark
        self._choisir_cote(landmarks)
        hauteur, largeur = image.shape[:2]

        points, points_3d = {}, {}
        for nom, numeros in NUMEROS.items():
            p = landmarks[numeros[self.cote]]
            if p.visibility < VISIBILITE_MIN:
                continue
            m = monde[numeros[self.cote]]
            nouveau = np.array([p.x * largeur, p.y * hauteur, m.x, m.y, m.z])
            ancien = self.precedents.get(nom, nouveau)
            lisse = self.lissage * nouveau + (1 - self.lissage) * ancien
            self.precedents[nom] = lisse
            points[nom], points_3d[nom] = lisse[:2], lisse[2:]
        # Oublier les points qui ne sont plus visibles
        self.precedents = {nom: self.precedents[nom] for nom in points}

        mp_dessin.draw_landmarks(image, resultat.pose_landmarks, mp_pose.POSE_CONNECTIONS)
        return points, points_3d

    def _choisir_cote(self, landmarks):
        """Garde le côté le plus visible ; l'écart de 0.1 évite de changer sans arrêt."""
        visibilite = [sum(landmarks[n[c]].visibility for n in NUMEROS.values()) / len(NUMEROS)
                      for c in (0, 1)]
        autre = 1 - self.cote
        if visibilite[autre] > visibilite[self.cote] + 0.1:
            self.cote = autre
            self.precedents = {}   # ne pas mélanger les deux côtés

    def fermer(self):
        self.modele.close()
