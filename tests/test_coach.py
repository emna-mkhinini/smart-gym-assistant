"""Tests de la logique avec des angles simulés (sans vidéo).

Lancer avec : python -m unittest discover tests
"""
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from angles import angle, inclinaison
from exercises import Coach

FPS = 15


def simuler(principal, minimum, nb, duree=2.0, exercice="Automatique", **autres):
    """Fait bouger l'angle principal entre 172° et `minimum`, `nb` fois."""
    coach = Coach(exercice)
    for i in range(int(nb * duree * FPS) + 2):
        t = i / FPS
        milieu, amplitude = (172 + minimum) / 2, (172 - minimum) / 2
        valeur = milieu + amplitude * math.cos(2 * math.pi * t / duree)
        coach.mettre_a_jour({**autres, principal: valeur}, t)
    return coach


class TestAngles(unittest.TestCase):
    def test_angle(self):
        self.assertAlmostEqual(angle((0, 0), (1, 0), (2, 0)), 180, delta=0.1)
        self.assertAlmostEqual(angle((0, 0), (0, 1), (1, 1)), 90, delta=0.1)

    def test_inclinaison(self):
        self.assertAlmostEqual(inclinaison((0, 0), (0, 1)), 0)
        self.assertAlmostEqual(inclinaison((1, 0), (0, 0)), 90)


class TestCoach(unittest.TestCase):
    def verifier(self, coach, exercice, nb, conseil):
        self.assertEqual(coach.exercice_principal(), exercice)
        self.assertEqual(len(coach.repetitions), nb)
        for r in coach.repetitions:
            self.assertEqual(r["Conseil"], conseil)

    def test_squat(self):
        self.verifier(simuler("genou", 85, 5, dos=20, coude=170), "Squat", 5, "Bien !")

    def test_push_up(self):
        self.verifier(simuler("coude", 80, 4, dos=75, corps=175, genou=175),
                      "Push-up", 4, "Bien !")

    def test_curl(self):
        self.verifier(simuler("coude", 40, 6, dos=5, genou=175, bras_tronc=10),
                      "Biceps curl", 6, "Bien !")

    def test_squat_pas_assez_bas(self):
        self.verifier(simuler("genou", 100, 3, dos=20), "Squat", 3, "Descendez plus bas")

    def test_curl_hanche_cachee(self):
        self.verifier(simuler("coude", 40, 3, bras=170), "Biceps curl", 3, "Bien !")

    def test_corps_plie(self):
        self.verifier(simuler("coude", 80, 3, dos=75, corps=140), "Push-up", 3,
                      "Gardez le corps droit")

    def test_trop_rapide(self):
        self.verifier(simuler("genou", 85, 4, duree=0.8, dos=20), "Squat", 4,
                      "Ralentissez le mouvement")

    def test_petit_mouvement_ignore(self):
        self.assertEqual(simuler("genou", 140, 5, dos=10).repetitions, [])

    def test_point_cache_une_image(self):
        coach = Coach()
        for i in range(62):    # 2 squats, une image sur 7 sans détection
            genou = 128 + 44 * math.cos(2 * math.pi * i / 30)
            coach.mettre_a_jour({} if i % 7 == 3 else {"genou": genou, "dos": 20}, i / FPS)
        self.assertEqual(len(coach.repetitions), 2)

    def test_longue_absence_annule(self):
        coach = Coach("Squat")
        for i, genou in enumerate([170, 140, 100] + [None] * 15 + [170]):
            coach.mettre_a_jour({"genou": genou, "dos": 20} if genou else {}, i / FPS)
        self.assertEqual(coach.repetitions, [])

    def test_personne_absente(self):
        coach = Coach()
        for i in range(30):
            coach.mettre_a_jour({}, i / FPS)
        self.assertEqual(coach.repetitions, [])


if __name__ == "__main__":
    unittest.main()
