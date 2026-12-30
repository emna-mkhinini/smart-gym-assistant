"""Étape 1 : trouver les points du corps avec MediaPipe Pose et les suivre."""
import cv2
import mediapipe as mp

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

    def __init__(self, lissage=0.6):
        # lissage = poids de la nouvelle position (1 = aucun lissage)
        self.lissage = lissage
        self.modele = mp_pose.Pose(model_complexity=1, min_detection_confidence=0.5,
                                   min_tracking_confidence=0.5)
        self.precedents = {}   # dernières positions lissées
        self.cote = 0          # 0 = gauche, 1 = droite

    def traiter(self, image):
        """Dessine le squelette sur l'image (BGR) et renvoie {nom: (x, y)}.

        Seuls les points visibles du côté le mieux filmé sont renvoyés.
        """
        resultat = self.modele.process(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
        if not resultat.pose_landmarks:
            self.precedents = {}
            return {}

        landmarks = resultat.pose_landmarks.landmark
        self._choisir_cote(landmarks)
        hauteur, largeur = image.shape[:2]

        points = {}
        for nom, numeros in NUMEROS.items():
            p = landmarks[numeros[self.cote]]
            if p.visibility < VISIBILITE_MIN:
                continue
            x, y = p.x * largeur, p.y * hauteur
            if nom in self.precedents:
                ancien_x, ancien_y = self.precedents[nom]
                x = self.lissage * x + (1 - self.lissage) * ancien_x
                y = self.lissage * y + (1 - self.lissage) * ancien_y
            points[nom] = (x, y)
        self.precedents = points

        mp_dessin.draw_landmarks(image, resultat.pose_landmarks, mp_pose.POSE_CONNECTIONS)
        return points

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
