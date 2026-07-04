#!/usr/bin/env python3
"""veiller.py — lecteur du dépôt « Repentirs ».

Le poème n'habite pas seulement poeme.txt : il habite l'historique.
Ce script rejoue les gestes, compte les strates, veille les vers morts.
"""

import difflib
import os
import shutil
import subprocess
import sys
import time
from itertools import zip_longest
from pathlib import Path

POEME = "poeme.txt"
EN_TETES = ("I. ", "II. ", "III. ", "IV. ")

RESET, DIM, ITAL, GRAS = "\x1b[0m", "\x1b[2m", "\x1b[3m", "\x1b[1m"
ROUGE, VERT, BARRE = "\x1b[31m", "\x1b[32m", "\x1b[9m"
EFFACE, CACHE, MONTRE = "\x1b[2J\x1b[H", "\x1b[?25l", "\x1b[?25h"

AIDE = """\
veiller.py — lecteur du dépôt « Repentirs »

le poème n'est pas dans le fichier seul ; il est dans l'historique.
ce script le regarde s'écrire.

commandes :
  rejouer [--pas-a-pas] [--vite] [--branche NOM]
      rejoue l'écriture du poème, geste par geste (commande par défaut)
      --pas-a-pas   attend Entrée entre chaque geste
      --vite        accélère le film
      --branche     suit l'historique complet d'une autre branche
  strates [--branche NOM]
      la liste des couches : numéro, an fictif, geste, lignes (+a −r)
  disparus
      l'inventaire des vers effacés pour toujours, avec leur lignée
  steles
      les stèles : tags annotés, dans l'ordre du temps
  aide, --aide, -h
      cette page
"""


# ---------------------------------------------------------------- git

def git(repo, *args):
    proc = subprocess.run(
        ["git", "-c", "core.quotepath=false", "-C", str(repo), *args],
        capture_output=True)
    return proc.returncode, proc.stdout.decode("utf-8", errors="replace")


def trouver_repo():
    ici = Path(__file__).resolve().parent
    code, haut = git(ici, "rev-parse", "--show-toplevel")
    return Path(haut.strip()) if code == 0 and haut.strip() else ici


def historique(repo, ref):
    """Les commits de la réf, du plus ancien au plus récent : (sha, an, sujet)."""
    code, sortie = git(repo, "log", "--reverse",
                       "--format=%H%x1f%ad%x1f%s", "--date=format:%Y", ref, "--")
    if code != 0 and not ref.startswith("origin/"):
        # dans un clone, les vies refusées dorment sous origin/
        code, sortie = git(repo, "log", "--reverse",
                           "--format=%H%x1f%ad%x1f%s", "--date=format:%Y",
                           "origin/" + ref, "--")
    if code != 0:
        sys.stderr.write(f"référence introuvable : {ref}\n")
        sys.exit(1)
    commits = []
    for ligne in sortie.splitlines():
        champs = ligne.split("\x1f")
        if len(champs) == 3:
            commits.append(tuple(champs))
    return commits


def etat_poeme(repo, sha):
    code, sortie = git(repo, "show", f"{sha}:{POEME}")
    return sortie.splitlines() if code == 0 else []


# ---------------------------------------------------------------- rendu

def est_discrete(ligne):
    """En-tête de section ou « … » : à rendre en demi-teinte."""
    return ligne.startswith(EN_TETES) or ligne.strip() == "…"


def ligne_calme(ligne):
    return DIM + ligne + RESET if est_discrete(ligne) else ligne


def rendre_diff(avant, apres):
    lignes = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, avant, apres).get_opcodes():
        if tag == "equal":
            lignes.extend(ligne_calme(l) for l in apres[j1:j2])
        elif tag == "insert":
            lignes.extend(VERT + l + RESET for l in apres[j1:j2])
        elif tag == "delete":
            lignes.extend(ROUGE + BARRE + l + RESET for l in avant[i1:i2])
        else:  # replace : l'ancienne barrée, la nouvelle juste dessous
            for a, b in zip_longest(avant[i1:i2], apres[j1:j2]):
                if a is not None:
                    lignes.append(ROUGE + BARRE + a + RESET)
                if b is not None:
                    lignes.append(VERT + b + RESET)
    return lignes


def pause(secondes, pas_a_pas):
    if not sys.stdout.isatty():
        return  # sortie capturée : le film défile sans attendre
    if pas_a_pas:
        try:
            input()
        except EOFError:
            pass
    else:
        time.sleep(secondes)


def jouer(repo, ref, vite, pas_a_pas):
    commits = historique(repo, ref)
    if not commits:
        print("aucune strate ; rien à veiller.")
        return
    delai = 0.35 if vite else 1.1
    total, avant = len(commits), []
    sys.stdout.write(CACHE)
    try:
        for n, (sha, an, sujet) in enumerate(commits, 1):
            apres = etat_poeme(repo, sha)
            silence = apres == avant  # nuit blanche, ou geste hors du poème
            frame = [DIM + f"strate {n}/{total} — an {an}" + RESET]
            if silence:
                largeur = shutil.get_terminal_size((80, 24)).columns
                frame += ["", GRAS + sujet.center(largeur).rstrip() + RESET, ""]
                frame += [DIM + l + RESET for l in apres]
            else:
                frame += [ITAL + sujet + RESET, ""]
                frame += rendre_diff(avant, apres)
            sys.stdout.write(EFFACE + "\n".join(frame) + "\n")
            sys.stdout.flush()
            pause(4.0 if silence else delai, pas_a_pas)
            avant = apres
        print("\n— fin de la veille. le poème est à vous.")
    finally:
        sys.stdout.write(MONTRE)
        sys.stdout.flush()


# ---------------------------------------------------------------- strates

def strates(repo, ref):
    commits = historique(repo, ref)
    if not commits:
        print("aucune strate.")
        return
    largeur, avant = len(str(len(commits))), []
    for n, (sha, an, sujet) in enumerate(commits, 1):
        apres = etat_poeme(repo, sha)
        plus = moins = 0
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, avant, apres).get_opcodes():
            if tag in ("insert", "replace"):
                plus += j2 - j1
            if tag in ("delete", "replace"):
                moins += i2 - i1
        print(f"{n:>{largeur}}  {an}  {sujet}  (+{plus} −{moins})")
        avant = apres


# ---------------------------------------------------------------- disparus

class Lignee:
    __slots__ = ("origine", "forme", "naissance", "retouches", "mort")

    def __init__(self, forme, sha, an):
        self.origine = self.forme = forme
        self.naissance = (sha, an)
        self.retouches = []
        self.mort = None


def inventaire(repo):
    """Les lignées mortes de la branche courante, dans l'ordre de leur mort."""
    commits = historique(repo, "HEAD")
    etats = [etat_poeme(repo, sha) for sha, _, _ in commits]
    titres = set()  # première ligne non vide de chaque état : le(s) titre(s)
    for etat in etats:
        for l in etat:
            if l.strip():
                titres.add(l)
                break

    def ignoree(l):
        return not l.strip() or l in titres or est_discrete(l)

    vivantes, mortes, avant = [], [], []
    for (sha, an, sujet), apres in zip(commits, etats):
        retirees, ajoutees = [], []
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, avant, apres).get_opcodes():
            if tag in ("delete", "replace"):
                retirees += [l for l in avant[i1:i2] if not ignoree(l)]
            if tag in ("insert", "replace"):
                ajoutees += [l for l in apres[j1:j2] if not ignoree(l)]
        prises = set()
        for l in retirees:
            lignee = next((v for v in vivantes if v.forme == l), None)
            if lignee is None:
                continue
            meilleur, score = None, 0.6
            for k, a in enumerate(ajoutees):
                if k not in prises:
                    r = difflib.SequenceMatcher(None, l, a).ratio()
                    if r >= score:
                        meilleur, score = k, r
            if meilleur is not None:  # retouche : la lignée continue
                prises.add(meilleur)
                lignee.forme = ajoutees[meilleur]
                lignee.retouches.append((an, lignee.forme))
            else:  # rature définitive
                lignee.mort = (sha, an, sujet)
                vivantes.remove(lignee)
                mortes.append(lignee)
        for k, a in enumerate(ajoutees):
            if k not in prises:
                vivantes.append(Lignee(a, sha, an))
        avant = apres
    dernier = set(etats[-1]) if etats else set()
    return [m for m in mortes if m.forme not in dernier]


def voir_disparus(repo):
    mortes = inventaire(repo)
    if not mortes:
        print("aucun vers n'est mort ; tout ce qui fut écrit demeure.")
        print()
    for m in mortes:
        sha_n, an_n = m.naissance
        sha_m, an_m, geste = m.mort
        print(f"« {m.origine} »")
        print(f"   née en {an_n} ({sha_n[:7]}) · morte en {an_m} ({sha_m[:7]})")
        for an_r, forme in m.retouches:
            print(f"   retouchée en {an_r} : « {forme} »")
        print(f"   sous le geste : « {geste} »")
        print()
    print("rien n'est simulé — vérifiez vous-même :")
    print('   git log -S "un des vers ci-dessus" -- poeme.txt')


# ---------------------------------------------------------------- steles

def steles(repo):
    code, sortie = git(repo, "for-each-ref", "refs/tags",
                       "--format=%(refname:short)%1f%(objecttype)"
                       "%1f%(*objectname)%1f%(contents:subject)")
    entrees = []
    for ligne in sortie.splitlines():
        champs = ligne.split("\x1f")
        if len(champs) != 4 or champs[1] != "tag":
            continue  # tag léger : pas une stèle
        nom, _, cible, message = champs
        code, meta = git(repo, "log", "-1", "--format=%at%x1f%ad",
                         "--date=format:%Y", cible, "--")
        if code != 0 or "\x1f" not in meta:
            continue
        horodate, an = meta.strip().split("\x1f")
        entrees.append((int(horodate), an, nom, cible, message))
    if not entrees:
        print("aucune stèle.")
        return
    entrees.sort()
    largeur = max(len(e[2]) for e in entrees)
    for _, an, nom, cible, message in entrees:
        print(f"{nom:<{largeur}}  {an}  {cible[:7]}  {message}")


# ---------------------------------------------------------------- entrée

def main(argv):
    os.system("")  # réveille l'ANSI de la console Windows
    for flux in (sys.stdout, sys.stderr):
        try:
            flux.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    args = list(argv)
    if any(a in ("-h", "--aide", "--help", "aide") for a in args):
        print(AIDE, end="")
        return 0
    commande = "rejouer"
    if args and not args[0].startswith("-"):
        commande = args.pop(0)
    vite = "--vite" in args
    pas_a_pas = "--pas-a-pas" in args
    ref = "HEAD"
    if "--branche" in args:
        i = args.index("--branche")
        if i + 1 >= len(args):
            sys.stderr.write("--branche demande un nom.\n")
            return 1
        ref = args[i + 1]
    repo = trouver_repo()
    if commande == "rejouer":
        jouer(repo, ref, vite, pas_a_pas)
    elif commande == "strates":
        strates(repo, ref)
    elif commande == "disparus":
        voir_disparus(repo)
    elif commande == "steles":
        steles(repo)
    else:
        print(AIDE, end="")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except KeyboardInterrupt:
        sys.stdout.write(MONTRE)
        sys.stdout.flush()
        print("\n— la veille s'interrompt ; le poème reste.")
        sys.exit(0)
