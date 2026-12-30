"""Donne un conseil selon la durée d'une répétition."""

DUREE_MIN = 1.0  # secondes : en dessous, le mouvement est trop rapide
DUREE_MAX = 6.0  # secondes : au-dessus, le mouvement est trop lent


def conseil_rythme(duree):
    """Renvoie un conseil si le rythme est mauvais, sinon None."""
    if duree < DUREE_MIN:
        return "Ralentissez le mouvement"
    if duree > DUREE_MAX:
        return "Gardez un rythme regulier"
    return None
