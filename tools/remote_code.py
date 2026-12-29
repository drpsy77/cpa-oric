"""Code de la console à distance : sans lui on regarde, avec lui on tape
(docs/console-distance.md § 9.7). Commun au démon (tools/remote.py) et à ses
clients (ligne de commande, tools/remote_tk.py, tools/vitrine.py).

Le code est dans logs/remote.code du dépôt (hors de git, lisible par son
propriétaire seul) ; le démon le crée s'il manque et relit le fichier dès
qu'il change. Il voyage dans l'en-tête X-Code, jamais dans une adresse.
Bibliothèque standard seulement.
"""
import hmac
import os
import secrets
import threading
import time

# ni I, L, O, 0 ni 1 : 12 signes parmi 31, 59 bits
SIGNES = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
LONG = 12
FICHIER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "logs", "remote.code")


def normaliser(texte):
    """Majuscules, sans tirets ni espaces ; "" si ce n'est pas un code."""
    t = "".join(c for c in (texte or "").upper() if c not in "- \t\r\n")
    return t if len(t) == LONG and all(c in SIGNES for c in t) else ""


def lire(fichier=None):
    """Le code du fichier, "" s'il manque ou ne vaut rien."""
    try:
        with open(fichier or FICHIER, encoding="ascii") as f:
            return normaliser(f.read(200))
    except (OSError, ValueError):
        return ""


def creer(fichier=None):
    """Écrit un nouveau code (remplace l'ancien d'un coup) et le rend."""
    fichier = os.path.abspath(fichier or FICHIER)
    os.makedirs(os.path.dirname(fichier), exist_ok=True)
    code = "".join(secrets.choice(SIGNES) for _ in range(LONG))
    tmp = "%s.%d.tmp" % (fichier, os.getpid())
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="ascii") as f:
        f.write(montrer(code) + "\n")
    os.replace(tmp, fichier)
    return code


def montrer(code):
    return "-".join(code[i:i + 4] for i in range(0, len(code), 4))


def entetes(fichier=None):
    """En-têtes d'une requête au démon : le code, s'il y en a un ici."""
    code = lire(fichier)
    return {"X-Code": code} if code else {}


class Garde:
    """Vérifie les codes reçus. Après ESSAIS erreurs, une adresse attend
    ATTENTE s, le double à chaque erreur suivante (MAXI au plus) ; pendant
    l'attente aucun code n'est regardé, même le bon."""
    ESSAIS, ATTENTE, MAXI, OUBLI = 5, 30, 3600, 7200
    ADRESSES = 10000                    # adresses retenues au plus

    def __init__(self, fichier=None, journal=lambda m: None, heure=time.time):
        self.fichier = fichier or FICHIER
        self.journal, self.heure = journal, heure
        self.fautes = {}                # adresse -> [erreurs, fin de l'attente, dernière]
        self.verrou = threading.Lock()

    def juger(self, recu, qui):
        """"" (pas de code), "bon", "faux" ou "attente"."""
        if not recu:
            return ""
        with self.verrou:
            t = self.heure()
            f = self.fautes.get(qui)
            if f and t < f[1]:
                return "attente"
            attendu = lire(self.fichier)
            if attendu and hmac.compare_digest(normaliser(recu), attendu):
                self.fautes.pop(qui, None)
                return "bon"
            if f is None or t - f[2] > self.OUBLI:
                self._purger(t)
                f = self.fautes[qui] = [0, 0, t]
            f[0] += 1
            f[2] = t
            pause = 0
            if f[0] >= self.ESSAIS:
                pause = min(self.ATTENTE << min(f[0] - self.ESSAIS, 10), self.MAXI)
                f[1] = t + pause
            self.journal("code faux de %s (erreur %d%s)"
                         % (qui, f[0], ", attente %d s" % pause if pause else ""))
            return "faux"

    def reste(self, qui):
        """Secondes avant le prochain essai permis à cette adresse."""
        with self.verrou:
            f = self.fautes.get(qui)
            return max(0, int(f[1] - self.heure() + 0.999)) if f else 0

    def _purger(self, t):
        for q in [q for q, f in self.fautes.items() if t - f[2] > self.OUBLI]:
            del self.fautes[q]
        while len(self.fautes) >= self.ADRESSES:        # la plus ancienne d'abord
            del self.fautes[min(self.fautes, key=lambda q: self.fautes[q][2])]
