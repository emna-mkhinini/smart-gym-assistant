"""Étape 3 : reconnaître l'exercice, compter les répétitions, donner des conseils.

Chaque exercice a un angle principal. Une répétition = l'angle part de
"tendu", passe à "plié", puis revient à "tendu".
"""

EXERCICES = {
    "Squat": {
        "angle": "genou", "tendu": 145, "plie": 110, "objectif": 90,
        "conseil_objectif": "Descendez plus bas",
    },
    "Push-up": {
        "angle": "coude", "tendu": 140, "plie": 120, "objectif": 100,
        "conseil_objectif": "Descendez plus bas",
    },
    "Biceps curl": {
        "angle": "coude", "tendu": 140, "plie": 75, "objectif": 55,
        "conseil_objectif": "Montez la main plus haut",
    },
}
DUREE_MIN = 1.0  # secondes : en dessous, le mouvement est trop rapide
PAUSE_MAX = 0.5  # secondes : on tolère un point caché pendant quelques images


def bonne_position(exercice, a):
    """Vérifie que la position du corps correspond à l'exercice (reconnaissance)."""
    if EXERCICES[exercice]["angle"] not in a:
        return False
    if exercice == "Biceps curl":
        if "dos" not in a:                                     # hanche hors de l'image :
            return a["bras"] > 145                             # le coude reste sous l'épaule
        return a["dos"] < 35 and a.get("genou", 180) > 125     # debout, jambes tendues
    if "dos" not in a:
        return False
    if exercice == "Push-up":
        return 55 < a["dos"] < 125                             # corps allongé
    return a["dos"] < 65                                       # squat : corps debout


def erreur_posture(exercice, a):
    """Renvoie un conseil si la posture est mauvaise dans cette image, sinon None."""
    if exercice == "Squat" and a["dos"] > 50:
        return "Redressez le dos"
    if exercice == "Push-up" and a.get("corps", 180) < 155:
        return "Gardez le corps droit"
    if exercice == "Biceps curl" and a.get("bras_tronc", 0) > 40:
        return "Gardez le coude pres du corps"
    return None


class Compteur:
    """Compte les répétitions d'un seul exercice."""

    def __init__(self, exercice):
        self.exercice = exercice
        self.config = EXERCICES[exercice]
        self.repetitions = []      # une ligne par répétition terminée
        self.dernier_temps = 0     # dernière image où la position était bonne
        self.recommencer()

    def recommencer(self):
        self.phase = "attente"     # attente -> tendu -> plie -> tendu (+1)
        self.angle_min = 180
        self.debut = None
        self.erreurs = {}          # conseil -> nombre d'images concernées

    def mettre_a_jour(self, angles, temps):
        """Ajoute une image. Renvoie la répétition si elle vient de se terminer."""
        if not bonne_position(self.exercice, angles):
            if temps - self.dernier_temps > PAUSE_MAX:
                self.recommencer()
            return None
        self.dernier_temps = temps

        valeur = angles[self.config["angle"]]
        if valeur >= self.config["tendu"]:
            terminee = self._terminer(temps) if self.phase == "plie" else None
            self.recommencer()
            self.phase = "tendu"
            self.debut = temps
            return terminee

        if self.phase == "attente":    # la vidéo commence au milieu d'un mouvement
            if valeur < self.config["plie"] + 15:
                return None            # trop plié : on attend la position tendue
            self.phase = "tendu"
            self.debut = temps
        self.angle_min = min(self.angle_min, valeur)
        if valeur <= self.config["plie"]:
            self.phase = "plie"
        erreur = erreur_posture(self.exercice, angles)
        if erreur:
            self.erreurs[erreur] = self.erreurs.get(erreur, 0) + 1
        return None

    def _terminer(self, temps):
        duree = temps - self.debut
        # Une erreur doit durer au moins 3 images pour ne pas réagir au bruit
        conseils = [c for c, nb in self.erreurs.items() if nb >= 3]
        if self.angle_min > self.config["objectif"]:
            conseils.append(self.config["conseil_objectif"])
        if duree < DUREE_MIN:
            conseils.append("Ralentissez le mouvement")
        repetition = {
            "Exercice": self.exercice,
            "Fin (s)": round(temps, 1),
            "Durée (s)": round(duree, 1),
            "Angle min (°)": round(self.angle_min),
            "Conseil": ", ".join(conseils) or "Bien !",
        }
        self.repetitions.append(repetition)
        return repetition


class Coach:
    """Lance un compteur par exercice ; l'exercice reconnu est celui qui avance."""

    def __init__(self, exercice="Automatique"):
        noms = list(EXERCICES) if exercice == "Automatique" else [exercice]
        self.compteurs = {nom: Compteur(nom) for nom in noms}
        self.exercice = None if exercice == "Automatique" else exercice
        self.conseil = ""

    def mettre_a_jour(self, angles, temps):
        for nom, compteur in self.compteurs.items():
            repetition = compteur.mettre_a_jour(angles, temps)
            if repetition:
                self.exercice = nom
                self.conseil = repetition["Conseil"]

    @property
    def total(self):
        """Répétitions de l'exercice en cours."""
        return len(self.compteurs[self.exercice].repetitions) if self.exercice else 0

    @property
    def phase(self):
        return self.compteurs[self.exercice].phase if self.exercice else "attente"

    @property
    def repetitions(self):
        """Toutes les répétitions, dans l'ordre du temps."""
        toutes = [r for c in self.compteurs.values() for r in c.repetitions]
        return sorted(toutes, key=lambda r: r["Fin (s)"])

    def exercice_principal(self):
        """Exercice avec le plus de répétitions sur toute la vidéo."""
        nom = max(self.compteurs, key=lambda n: len(self.compteurs[n].repetitions))
        return nom if self.compteurs[nom].repetitions else "Aucun"
