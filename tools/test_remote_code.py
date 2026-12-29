#!/usr/bin/env python3
"""Droits de la console à distance (docs/console-distance.md § 9.7) : un vrai
démon (tools/remote.py serve) sur des ports libres, sans Oric ; 127.0.0.2 joue
la passerelle d'Internet. Quelques secondes. Si chromium est là, la page est
essayée aussi (prendre la main, taper, code changé).

    python3 tools/test_remote_code.py
"""
import base64
import http.client
import json
import os
import re
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time
import urllib.request

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import remote_code as rc  # noqa: E402

ko = 0


def check(ok, quoi):
    global ko
    print(("ok    : " if ok else "ECHEC : ") + quoi, flush=True)
    ko += not ok


def port_libre():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


T = tempfile.mkdtemp()
CODE, JOURNAL = T + "/remote.code", T + "/remote.log"
PORT, HTTP = port_libre(), port_libre()


def req(methode, chemin, code=None, corps=None, vps=None, **entetes):
    """(statut, corps) ; vps : X-Forwarded-For, par la passerelle."""
    c = http.client.HTTPConnection("127.0.0.1", HTTP, timeout=10,
                                   source_address=("127.0.0.2", 0) if vps else None)
    h = {k.replace("_", "-"): v for k, v in entetes.items()}
    if code:
        h["X-Code"] = code
    if vps:
        h["X-Forwarded-For"] = vps
    c.request(methode, chemin, body=corps, headers=h)
    r = c.getresponse()
    out = r.status, r.read()
    c.close()
    return out


def ecran(code=None, vps=None):
    return json.loads(req("GET", "/ecran?depuis=0", code, vps=vps)[1])


def ligne(*args, code=CODE):
    return subprocess.run([sys.executable, ICI + "/remote.py", *args, "--code", code, "--demon",
                           "http://127.0.0.1:%d" % HTTP], capture_output=True, text=True)


# --- la garde seule, avec une horloge simulée ---------------------------------
def garde():
    f, t, dit = T + "/garde.code", [1000.0], []
    bon = rc.creer(f)
    g = rc.Garde(f, dit.append, lambda: t[0])
    faux = "A" * 12 if bon != "A" * 12 else "B" * 12
    check(len(bon) == 12 and os.stat(f).st_mode & 0o777 == 0o600, "code : 12 signes, fichier 0600")
    check(g.juger(rc.montrer(bon).lower(), "x") == "bon", "code tape en minuscules avec tirets")
    check(g.juger("", "x") == "" and g.juger("é" * 12, "z") == "faux", "code absent, code illisible")
    check([g.juger(faux, "x") for _ in range(5)] == ["faux"] * 5 and g.juger(bon, "x") == "attente",
          "5 erreurs : meme le bon code attend")
    check(g.juger(bon, "y") == "bon", "une autre adresse n'attend pas")
    t[0] += 30
    check(g.juger(faux, "x") == "faux" and g.reste("x") == 60, "6e erreur : attente doublee")
    t[0] += 60
    check(g.juger(bon, "x") == "bon" and g.reste("x") == 0, "bon code apres l'attente")
    for _ in range(40):
        t[0] += 3600
        g.juger(faux, "w")
    check(0 < g.reste("w") <= 3600, "attente plafonnee a une heure")
    g.ADRESSES = 50
    for i in range(200):
        g.juger(faux, "a%d" % i)
    check(len(g.fautes) <= 50, "adresses retenues plafonnees")
    check(not any(bon in d or faux in d for d in dit), "aucun code dans le journal")
    os.remove(f)
    check(g.juger(bon, "v") == "faux", "fichier du code absent : tout est refuse")


# --- le démon -------------------------------------------------------------------
def demon():
    code = rc.lire(CODE)
    check(bool(code), "code cree au premier lancement")
    envois = [("/touches", b"x"), ("/coller", b"x"), ("/reset", b""), ("/commentaire", b"x"), ("/code", b"")]
    check(all(req("POST", c, corps=b)[0] == 403 for c, b in envois), "sans code : tout envoi refuse")
    check(all(req("GET", c)[0] == 403 for c in ("/journal", "/version")), "sans code : journal, version refuses")
    e = ecran()
    check(e.get("lecture_seule") and "stats" not in e and "humain" not in e, "sans code : ecran en lecture seule")
    check(req("GET", "/")[0] == 200, "sans code : page servie")
    e = ecran(code)
    check("lecture_seule" not in e and "stats" in e and e["code"] == "bon", "avec code : ecran complet")
    check(all(req("POST", c, code, b)[0] == 204 for c, b in envois), "avec code : envois acceptes")
    check(all(req("GET", c, code)[0] == 200 for c in ("/journal", "/version")), "avec code : journal, version")
    check(req("POST", "/touches", code, b"x", X_Vitrine="30")[0] == 409, "vitrine refusee si quelqu'un tape")

    v = "203.0.113.5"
    check(req("POST", "/touches", corps=b"x", vps=v)[0] == 403, "Internet sans code : refuse")
    check([req("POST", c, code, b, vps=v)[0] for c, b in envois] == [204, 204, 204, 403, 204],
          "Internet avec code : taper oui, commentaire non")
    check(all(req("GET", c, code, vps=v)[0] == 403 for c in ("/journal", "/version")),
          "Internet avec code : journal et version refuses")
    e = ecran(code, v)
    check("lecture_seule" not in e and "stats" not in e, "Internet avec code : peut taper, sans stats")

    # adresse inventée par le client : seule la dernière, celle d'Apache, compte
    faux = "A" * 12 if code != "A" * 12 else "B" * 12
    r = [req("POST", "/code", faux, b"", vps="10.9.9.%d, 203.0.113.66" % i)[0] for i in range(7)]
    check(r == [403] * 5 + [429] * 2, "erreurs comptees malgre un X-Forwarded-For invente %s" % r)
    check(ecran(code, "203.0.113.66").get("code") == "attente", "ecran ne contourne pas l'attente")
    check(req("POST", "/code", code, b"", vps=v)[0] == 204, "les autres visiteurs ne sont pas bloques")
    r = [req("POST", "/code", faux, b"", X_Forwarded_For="10.8.8.%d" % i)[0] for i in range(4)]
    check(r == [403] * 4 and req("POST", "/code", code, b"")[0] == 204,
          "reseau local : X-Forwarded-For ignore")

    with socket.create_connection(("127.0.0.1", HTTP), timeout=5) as s:
        s.sendall(b"POST /touches HTTP/1.0\r\nContent-Length: 99999999\r\n\r\n")
        check(b" 413 " in s.recv(200), "envoi demesure refuse")
    check(req("OPTIONS", "/touches")[0] == 204, "OPTIONS (page d'un autre demon)")

    for i in range(5):
        req("GET", "/ecran", vps="198.51.100.%d" % i)
    r = req("GET", "/ecran", vps="198.51.100.77")[0], req("GET", "/ecran", code, vps="198.51.100.77")[0]
    check(r == (503, 200), "salle pleine : 503 sans code, ouverte avec %s" % (r,))

    check(ligne("touches", "x").returncode == 0, "remote.py touches")
    check("lecture" not in ligne("etat").stdout, "remote.py etat")
    r = ligne("touches", "x", code=T + "/rien")
    check(r.returncode == 1 and "refuse" in r.stderr and "Traceback" not in r.stderr,
          "remote.py sans code : refus explique")
    nouveau = ligne("code", "--nouveau").stdout.strip()
    check(rc.normaliser(nouveau) == rc.lire(CODE) != code, "remote.py code --nouveau")
    check(req("POST", "/touches", code, b"x")[0] == 403 and
          req("POST", "/touches", rc.lire(CODE), b"x")[0] == 204, "ancien code refuse sans relancer le demon")
    j = open(JOURNAL, encoding="utf-8").read()
    check(not any(c in j or rc.montrer(c) in j for c in (code, rc.lire(CODE), faux)), "aucun code dans le journal")


# --- la page, dans chromium piloté par son protocole (WebSocket) ----------------
class Page:
    def __init__(self, url):
        self.port = port_libre()
        self.p = subprocess.Popen([shutil.which("chromium"), "--headless=new", "--disable-gpu",
                                   "--no-first-run", "--user-data-dir=" + T + "/chromium",
                                   "--remote-debugging-port=%d" % self.port, "about:blank"],
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(100):
            try:
                l = json.load(urllib.request.urlopen("http://127.0.0.1:%d/json" % self.port, timeout=2))
                ws = [x for x in l if x["type"] == "page"][0]["webSocketDebuggerUrl"]
                break
            except (OSError, IndexError):
                time.sleep(0.2)
        else:
            raise OSError("chromium ne repond pas")
        self.s = socket.create_connection(("127.0.0.1", self.port), timeout=15)
        self.s.sendall(("GET %s HTTP/1.1\r\nHost: 127.0.0.1\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                        "Sec-WebSocket-Key: %s\r\nSec-WebSocket-Version: 13\r\n\r\n"
                        % (re.sub(r"^ws://[^/]*", "", ws), base64.b64encode(os.urandom(16)).decode())).encode())
        self.f = self.s.makefile("rb")
        while self.f.readline().strip():
            pass
        self.n = 0
        self.cmd("Page.navigate", url=url)

    def cmd(self, methode, **params):
        self.n += 1
        d = json.dumps({"id": self.n, "method": methode, "params": params}).encode()
        m = os.urandom(4)
        n = len(d)
        self.s.sendall(b"\x81" + (bytes([0x80 | n]) if n < 126 else b"\xfe" + struct.pack(">H", n)) + m
                       + bytes(b ^ m[i & 3] for i, b in enumerate(d)))
        while True:
            n = self.f.read(2)[1]
            n = struct.unpack(">H", self.f.read(2))[0] if n == 126 else \
                struct.unpack(">Q", self.f.read(8))[0] if n == 127 else n
            r = json.loads(self.f.read(n))
            if r.get("id") == self.n:
                return r["result"]

    def js(self, expr):
        return self.cmd("Runtime.evaluate", expression=expr, returnByValue=True)["result"].get("value")

    def attendre(self, expr, delai=8):
        fin = time.time() + delai
        while time.time() < fin:
            if self.js(expr):
                return True
            time.sleep(0.1)
        return False

    def touche(self, c):
        self.cmd("Input.dispatchKeyEvent", type="keyDown", key=c, text=c)
        self.cmd("Input.dispatchKeyEvent", type="keyUp", key=c)

    def fermer(self):
        self.p.terminate()
        self.p.wait(10)


def page():
    if not shutil.which("chromium") or os.environ.get("CI"):
        print("saute : page (chromium absent, ou intégration continue)")
        return
    def humain():
        return ecran(rc.lire(CODE))["humain"]
    p = Page("http://127.0.0.1:%d/" % HTTP)
    try:
        spect = "document.body.classList.contains('spectateur')"
        check(p.attendre("document.getElementById('main') && recu > 0") and p.js(spect), "page : lecture seule")
        h = humain()
        p.touche("a")
        time.sleep(0.5)
        check(humain() > h, "page sans code : frappe pas envoyee")
        entrer = "$('main').click(); $('code').value = '%s'; $('code-valider').click()"
        p.js(entrer % "AAAA-AAAA-AAAA")
        check(p.attendre("$('erreur-code').textContent === 'Code refuse'") and p.js(spect), "page : code faux refuse")
        p.js("fermerPrise()")
        p.js(entrer % rc.montrer(rc.lire(CODE)).lower())
        check(p.attendre("!" + spect), "page : code accepte, boutons montres")
        p.touche("a")
        time.sleep(0.5)
        check(humain() < 2, "page avec code : frappe recue")
        time.sleep(5.5)                 # une attente longue de /ecran : pas de retour en arrière
        check(not p.js(spect), "page : garde la main")
        p.cmd("Page.reload")
        check(p.attendre("window.$ === undefined && typeof recu !== 'undefined' && recu > 0 && !" + spect),
              "page rechargee : code garde")
        rc.creer(CODE)
        check(p.attendre(spect, 10) and p.js("localStorage.getItem('cpa.code')") is None,
              "code change : la page repasse en lecture seule et l'oublie")
    finally:
        p.fermer()


garde()
d = subprocess.Popen([sys.executable, ICI + "/remote.py", "serve", "--port", str(PORT), "--http", str(HTTP),
                      "--log", JOURNAL, "--code", CODE, "--spectateurs", "127.0.0.2",
                      "--max-spectateurs", "5"], stdout=subprocess.DEVNULL)
try:
    for _ in range(100):
        try:
            ecran()
            break
        except OSError:
            time.sleep(0.1)
    demon()
    page()
finally:
    d.terminate()
    d.wait()
    shutil.rmtree(T, ignore_errors=True)
print("test_remote_code : " + ("%d echec(s)" % ko if ko else "bon"))
sys.exit(1 if ko else 0)
