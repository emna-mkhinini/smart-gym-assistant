"""Compare le nombre de répétitions à l'objectif choisi."""


def message_objectif(nombre, objectif):
    """Renvoie le message à afficher dans le bilan."""
    if nombre >= objectif:
        return "Objectif atteint !"
    return f"Encore {objectif - nombre} répétition(s)"
