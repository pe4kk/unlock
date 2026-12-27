"""Ce que tous les modules partagent. Rien d'autre que Python : ces lignes tournent aussi dans un navigateur."""


class Erreur(Exception):
    """Problème à montrer tel quel à l'utilisateur."""


def horodatage(s):
    h, reste = divmod(int(s), 3600)
    return f"{h}:{reste // 60:02d}:{reste % 60:02d}" if h else f"{reste // 60}:{reste % 60:02d}"
