"""Étape 2 : transformer les points du corps en angles (en degrés)."""
import numpy as np


def angle(a, b, c):
    """Angle au point b, formé par a-b-c (180 = membre tendu)."""
    a, b, c = np.array(a), np.array(b), np.array(c)
    v1, v2 = a - b, c - b
    cosinus = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2) + 1e-6)
    return float(np.degrees(np.arccos(np.clip(cosinus, -1, 1))))


def inclinaison(haut, bas):
    """Angle entre le segment bas->haut et la verticale (0 = debout, 90 = allongé)."""
    dx, dy = haut[0] - bas[0], bas[1] - haut[1]
    return float(np.degrees(np.arctan2(abs(dx), dy)))


def calculer_angles(p, p3d):
    """Calcule tous les angles possibles avec les points visibles.

    Le genou est mesuré en 3D : vu de face, un genou plié paraît droit en 2D.
    Les autres angles sont en 2D (pixels), plus précis de profil.
    """
    angles = {}
    if {"epaule", "coude", "poignet"} <= p.keys():
        angles["coude"] = angle(p["epaule"], p["coude"], p["poignet"])
    if {"hanche", "genou", "cheville"} <= p.keys():
        angles["genou"] = angle(p3d["hanche"], p3d["genou"], p3d["cheville"])
    if {"epaule", "hanche", "cheville"} <= p.keys():
        angles["corps"] = angle(p["epaule"], p["hanche"], p["cheville"])
    if {"hanche", "epaule", "coude"} <= p.keys():
        angles["bras_tronc"] = angle(p["hanche"], p["epaule"], p["coude"])
    if {"epaule", "hanche"} <= p.keys():
        angles["dos"] = inclinaison(p["epaule"], p["hanche"])
    if {"epaule", "coude"} <= p.keys():
        angles["bras"] = inclinaison(p["coude"], p["epaule"])   # 180 = coude sous l'épaule
    return angles
