# -*- coding: utf-8 -*-
"""
genese.py — le rituel de création du dépôt « Repentirs ».

Ce script reconstruit l'intégralité de l'œuvre, octet par octet :
77 commits sur master (1986–2026), deux branches jamais fusionnées,
cinq stèles. Même graine, même monde : exécuté dans un dossier vide,
il produit exactement les mêmes empreintes.

    python genese.py --dans <dossier vide ou dépôt sans commit>
"""

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

AUTEUR = "la main"
COURRIEL = "la.main@repentirs.local"
POEME = "poeme.txt"

# Empreinte attendue du tag `cendres` (commit 76, avant l'ajout des outils).
# Remplie après la première gravure ; None pour désactiver la vérification.
EMPREINTE_CENDRES = "9b8c8b113fa3029d660eb8f8e161d42b3bec5142"

# ---------------------------------------------------------------------------
# Les gestes. Chaque commit est (date fictive, vers du journal, [opérations]).
# Opérations sur la liste des lignes de poeme.txt :
#   ("debut", [l...])          insérer en tête
#   ("fin", [l...])            ajouter en queue
#   ("avant", ancre, [l...])   insérer avant la ligne `ancre` (exacte, unique)
#   ("apres", ancre, [l...])   insérer après la ligne `ancre`
#   ("rature", ligne)          supprimer la ligne (exacte, unique)
#   ("retouche", vieux, [l...]) remplacer une ligne par une ou plusieurs
#   ("rien",)                  commit vide — la nuit blanche
#   ("outils",)                déposer veiller.py, LISEZMOI.md, genese.py
# ---------------------------------------------------------------------------

def DEB(*l): return ("debut", list(l))
def FIN(*l): return ("fin", list(l))
def AV(a, *l): return ("avant", a, list(l))
def AP(a, *l): return ("apres", a, list(l))
def R(l): return ("rature", l)
def RT(v, *l): return ("retouche", v, list(l))

RIEN = ("rien",)
OUTILS = ("outils",)

HISTOIRE = [
    # ----- I. hiver (1986–1994) ------------------------------------------
    ("1986-12-03T23:12:00+01:00",
     "j'ouvre le cahier ; la neige avait commencé sans moi.",
     [DEB("Il neige sur la table où personne n'écrit plus.")]),

    ("1986-12-04T22:41:00+01:00",
     "je mets tes crayons à l'abri d'un vers ; l'hiver est long.",
     [AP("Il neige sur la table où personne n'écrit plus.",
         "J'ai rangé tes crayons, la gomme surtout —")]),

    ("1986-12-11T23:58:00+01:00",
     "la gomme sait, la page ignore ; je tiens la balance.",
     [AP("J'ai rangé tes crayons, la gomme surtout —",
         "elle sait de nous deux ce que la page ignore.")]),

    ("1987-01-09T21:30:00+01:00",
     "le givre écrit aussi ; chacun sa vitre, chacun son froid.",
     [AP("elle sait de nous deux ce que la page ignore.",
         "Le givre met des cadres aux fenêtres :")]),

    ("1987-01-20T23:05:00+01:00",
     "au doigt, sur la buée — mon encre la plus honnête.",
     [AP("Le givre met des cadres aux fenêtres :",
         "j'écris dessus, au doigt, des mots")]),

    ("1987-02-02T22:17:00+01:00",
     "le matin efface mieux que moi ; j'ai beaucoup à apprendre.",
     [AP("j'écris dessus, au doigt, des mots",
         "que le matin efface mieux que moi.")]),

    ("1988-11-30T23:44:00+01:00",
     "pas des cadres — des marges. le froid vient annoter.",
     [RT("Le givre met des cadres aux fenêtres :",
         "Le givre met des marges aux fenêtres :")]),

    ("1989-01-14T22:03:00+01:00",
     "j'ajoute la bouilloire ; un poème doit chauffer l'eau.",
     [AP("elle sait de nous deux ce que la page ignore.",
         "La bouilloire tient la note du dimanche.")]),

    ("1990-02-07T21:26:00+01:00",
     "je te baptise d'un mot de peintre : ce qui repasse sous la peau.",
     [DEB("Repentirs", "")]),

    ("1990-12-19T23:37:00+01:00",
     "je raye « deux » ; le compte se refait tout seul.",
     [RT("elle sait de nous deux ce que la page ignore.",
         "elle sait de nous ce que la page ignore.")]),

    ("1991-01-05T22:50:00+01:00",
     "rangé, non : gardé. toute ma tâche est dans cette nuance.",
     [RT("J'ai rangé tes crayons, la gomme surtout —",
         "J'ai gardé tes crayons, la gomme surtout —")]),

    ("1992-02-10T23:20:00+01:00",
     "l'escalier se souvient à ma place ; je prends sa déposition.",
     [AP("que le matin efface mieux que moi.",
         "L'escalier compte encore tes pas les soirs de grand vent.")]),

    ("1993-01-30T22:34:00+01:00",
     "la bouilloire s'est tue ; je rends sa ligne au silence.",
     [R("La bouilloire tient la note du dimanche.")]),

    ("1994-02-14T23:59:00+01:00",
     "pas dessus : dedans. on n'écrit bien que du dedans de l'hiver.",
     [RT("j'écris dessus, au doigt, des mots",
         "j'écris dedans, au doigt, des mots")]),

    ("1994-11-08T21:48:00+01:00",
     "je troque deux points contre un point-virgule ; le vers respire.",
     [RT("Le givre met des marges aux fenêtres :",
         "Le givre met des marges aux fenêtres ;")]),

    ("1994-12-24T23:30:00+01:00",
     "veille de Noël ; je mets le couvert dans le poème.",
     [AP("L'escalier compte encore tes pas les soirs de grand vent.",
         "Ton bol est resté au bord de l'évier.")]),

    # ----- II. dégel (1995–2005) -----------------------------------------
    ("1995-03-21T20:15:00+01:00",
     "le dégel exige un ordre ; je pose des chiffres romains en digues.",
     [AV("Il neige sur la table où personne n'écrit plus.",
         "I. hiver", ""),
      FIN("", "II. dégel", "",
          "La rivière reprend son travail de rivière.")]),

    ("1995-04-02T21:02:00+02:00",
     "le jardin se passe de moi ; je le note, un peu vexé.",
     [AP("La rivière reprend son travail de rivière.",
         "Sous la fenêtre, le jardin se souvient tout seul des bulbes ;")]),

    ("1995-04-15T22:22:00+02:00",
     "je n'ai rien planté ; je l'avoue au poème avant qu'il le voie.",
     [AP("Sous la fenêtre, le jardin se souvient tout seul des bulbes ;",
         "je n'ai rien planté cette année,")]),

    ("1995-04-16T21:11:00+02:00",
     "tout a levé quand même ; la terre a ses arrière-pensées.",
     [AP("je n'ai rien planté cette année,",
         "tout a levé quand même.")]),

    ("1996-05-01T20:47:00+02:00",
     "je casse le vers en deux ; le jardin mérite une enjambée.",
     [RT("Sous la fenêtre, le jardin se souvient tout seul des bulbes ;",
         "Sous la fenêtre, le jardin sait seul",
         "où il a mis les bulbes ;")]),

    ("1997-03-30T21:33:00+02:00",
     "le facteur entre dans le poème sans frapper ; je le laisse.",
     [AP("tout a levé quand même.",
         "Le facteur sonne encore, par habitude.")]),

    ("1998-04-11T22:09:00+02:00",
     "je te cite de mémoire ; pardonne aux guillemets qui manquent.",
     [AP("Le facteur sonne encore, par habitude.",
         "Tu disais que rien ne se perd,")]),

    ("1998-04-12T04:37:00+02:00",
     "la fin de ta phrase m'a coûté la nuit ; la voilà.",
     [AP("Tu disais que rien ne se perd,",
         "ça ne fait que changer de silence.")]),

    ("1999-05-20T21:28:00+02:00",
     "le chien croit que cinq heures te ramène ; je n'ose pas le corriger.",
     [AP("ça ne fait que changer de silence.",
         "Le chien attend ta main à cinq heures.")]),

    ("2000-01-01T00:20:00+01:00",
     "premier geste du millénaire : t'ôter mon « que », te rendre ta voix.",
     [RT("Tu disais que rien ne se perd,",
         "Tu disais : rien ne se perd,")]),

    ("2001-06-14T21:59:00+02:00",
     "le facteur a pris sa retraite ; je raccompagne sa ligne à la porte.",
     [R("Le facteur sonne encore, par habitude.")]),

    ("2002-04-19T22:40:00+02:00",
     "j'apprends ton pas par cœur ; la mémoire est un métier manuel.",
     [AP("Le chien attend ta main à cinq heures.",
         "J'ai appris par cœur le bruit de ton pas dans l'escalier ;")]),

    ("2002-04-20T22:41:00+02:00",
     "certains soirs je fais ton pas ; la maison n'y voit que du feu.",
     [AP("J'ai appris par cœur le bruit de ton pas dans l'escalier ;",
         "je le fais parfois moi-même, pour la maison.")]),

    ("2003-05-08T20:55:00+02:00",
     "deux assiettes chaque soir ; l'absence a ses politesses.",
     [AP("Ton bol est resté au bord de l'évier.",
         "Je mets deux assiettes, par politesse pour l'absence.")]),

    ("2004-06-01T21:14:00+02:00",
     "resté, non : il attend. j'accuse le bol de mon espérance.",
     [RT("Ton bol est resté au bord de l'évier.",
         "Ton bol attend encore au bord de l'évier.")]),

    ("2005-03-26T22:06:00+01:00",
     "je mets le présent ; ce qui lève n'a pas fini de lever.",
     [RT("tout a levé quand même.",
         "tout lève quand même.")]),

    ("2005-04-10T21:39:00+02:00",
     "je te retraduis encore ; chaque année ta phrase se rapproche.",
     [RT("ça ne fait que changer de silence.",
         "ça change seulement de silence.")]),

    ("2005-12-31T23:45:00+01:00",
     "le chien n'attend plus : il cherche. je corrige, la gorge serrée.",
     [RT("Le chien attend ta main à cinq heures.",
         "Le chien cherche toujours ta main à cinq heures.")]),

    # ----- III. crue (2006–2015) -----------------------------------------
    ("2006-04-02T19:47:00+02:00",
     "l'eau est entrée dans la maison ; j'écris debout, désormais.",
     [FIN("", "III. crue", "",
          "Cette année-là l'eau est montée jusqu'aux lettres.")]),

    ("2006-04-03T20:30:00+02:00",
     "les pages sèchent sur les chaises ; le salon lit tout seul.",
     [AP("Cette année-là l'eau est montée jusqu'aux lettres.",
         "J'ai fait sécher les pages une à une sur les chaises ;")]),

    ("2006-04-17T22:13:00+02:00",
     "l'encre a mêlé ce que je gardais séparé ; je note le dégât.",
     [AP("J'ai fait sécher les pages une à une sur les chaises ;",
         "certaines ont déteint l'une sur l'autre —")]),

    ("2006-04-18T22:14:00+02:00",
     "ton nom a fui dans tout le texte ; je renonce à l'éponger.",
     [AP("certaines ont déteint l'une sur l'autre —",
         "ton nom depuis est un peu dans chaque phrase.")]),

    ("2007-09-12T23:26:00+02:00",
     "sur, non : dans. l'encre ne se pose pas, elle traverse.",
     [RT("certaines ont déteint l'une sur l'autre —",
         "certaines ont déteint l'une dans l'autre —")]),

    ("2008-02-23T21:52:00+01:00",
     "j'ouvre la boîte aux lettres anciennes ; le passé a du courrier.",
     [AP("ton nom depuis est un peu dans chaque phrase.",
         "Certains soirs je relis tes lettres dans l'ordre,")]),

    ("2008-02-24T21:53:00+01:00",
     "je triche un peu sur la fin ; les lettres me laissent faire.",
     [AP("Certains soirs je relis tes lettres dans l'ordre,",
         "pour que l'histoire finisse autrement ;")]),

    ("2008-03-15T22:37:00+01:00",
     "la fin ne change pas ; la douceur, si. je m'en contente.",
     [AP("pour que l'histoire finisse autrement ;",
         "elle finit pareil, mais plus doucement.")]),

    ("2009-01-10T23:08:00+01:00",
     "je numérote tes silences ; l'inventaire me va bien.",
     [AP("elle finit pareil, mais plus doucement.",
         "J'ai numéroté les silences entre tes phrases.")]),

    ("2009-01-11T23:09:00+01:00",
     "ton plus long silence reste ta plus longue phrase.",
     [AP("J'ai numéroté les silences entre tes phrases.",
         "le plus long dit plus que tout le reste.")]),

    ("2010-10-08T02:12:00+02:00",
     "vingt-quatre ans pour écrire que la lampe était restée allumée.",
     [AP("le plus long dit plus que tout le reste.",
         "Tu es partie en laissant la lampe allumée.")]),

    ("2010-10-09T02:47:00+02:00",
     "six mots en deux nuits ; je n'ai pas éteint non plus.",
     [AP("Tu es partie en laissant la lampe allumée.",
         "Je ne l'ai pas éteinte.")]),

    ("2011-03-01T22:25:00+01:00",
     "j'écris « sans doute » assez fort pour l'entendre d'ici.",
     [AP("Je ne l'ai pas éteinte.",
         "Tu reviendras sans doute — la crue redescend bien.")]),

    ("2011-11-20T21:41:00+01:00",
     "ta chambre reste au présent ; c'est ma grammaire têtue.",
     [AP("Tu reviendras sans doute — la crue redescend bien.",
         "Je garde ta chambre au présent,")]),

    ("2011-11-21T21:42:00+01:00",
     "j'époussette au futur — le temps propre des retours.",
     [AP("Je garde ta chambre au présent,",
         "je l'époussette au futur.")]),

    ("2012-06-30T23:19:00+02:00",
     "je forme un remplaçant pour l'attente ; sois-le, toi qui lis.",
     [AP("je l'époussette au futur.",
         "Quelqu'un, un jour, lira ceci et t'attendra à ma place.")]),

    ("2013-04-04T22:58:00+02:00",
     "« sans doute » devient « peut-être » ; l'érosion travaille aussi.",
     [RT("Tu reviendras sans doute — la crue redescend bien.",
         "Tu reviendras peut-être — la crue redescend bien.")]),

    ("2013-04-05T22:59:00+02:00",
     "un point devient deux points : tes silences continuent.",
     [RT("J'ai numéroté les silences entre tes phrases.",
         "J'ai numéroté les silences entre tes phrases :")]),

    ("2014-01-18T23:33:00+01:00",
     "attendre ne suffira pas ; il faudra savoir. je précise.",
     [RT("Quelqu'un, un jour, lira ceci et t'attendra à ma place.",
         "Quelqu'un, un jour, lira ceci et saura t'attendre à ma place.")]),

    ("2014-07-14T23:55:00+02:00",
     "le poème est plein ; je ne sais plus lequel de nous deux il attend.",
     [AP("Je ne l'ai pas éteinte.",
         "Il y a de la lumière, donc, quelque part chez nous.")]),

    ("2015-02-14T21:07:00+01:00",
     "je retire « chez nous » ; le doute commence par les adresses.",
     [RT("Il y a de la lumière, donc, quelque part chez nous.",
         "Il y a de la lumière, donc, quelque part.")]),

    ("2015-12-01T22:44:00+01:00",
     "ce ne sont pas les pages qui séchaient ; c'étaient les mots.",
     [RT("J'ai fait sécher les pages une à une sur les chaises ;",
         "J'ai fait sécher les mots page à page sur les chaises ;"),
      RT("certaines ont déteint l'une dans l'autre —",
         "certains ont déteint l'un dans l'autre —")]),

    # ----- IV. cendres (2016–2026) ---------------------------------------
    ("2016-03-06T08:20:00+01:00",
     "je brûle les brouillons ce matin ; le feu est un lecteur pressé.",
     [FIN("", "IV. cendres", "",
          "J'ai brûlé les brouillons, pas par oubli :")]),

    ("2016-03-07T08:21:00+01:00",
     "au moins la chaleur, elle, saura où aller.",
     [AP("J'ai brûlé les brouillons, pas par oubli :",
         "pour qu'il fasse chaud quelque part.")]),

    ("2017-01-29T23:02:00+01:00",
     "je rature ton retour ; que le crayon me pardonne.",
     [R("Tu reviendras peut-être — la crue redescend bien.")]),

    ("2017-05-05T18:36:00+02:00",
     "le chien est mort en avril ; je lui rends ses cinq heures.",
     [R("Le chien cherche toujours ta main à cinq heures.")]),

    ("2018-02-11T22:27:00+01:00",
     "je ne ferai plus ton pas ; l'escalier m'a démasqué.",
     [R("J'ai appris par cœur le bruit de ton pas dans l'escalier ;"),
      R("je le fais parfois moi-même, pour la maison.")]),

    ("2018-02-12T22:28:00+01:00",
     "trois points où le chien attendait ; que la place reste tiède.",
     [AP("ça change seulement de silence.", "…")]),

    ("2019-03-17T21:16:00+01:00",
     "je coupe la strophe des lettres ; elle vivra mieux ailleurs.",
     [R("Certains soirs je relis tes lettres dans l'ordre,"),
      R("pour que l'histoire finisse autrement ;"),
      R("elle finit pareil, mais plus doucement."),
      R("J'ai numéroté les silences entre tes phrases :"),
      R("le plus long dit plus que tout le reste.")]),

    ("2019-03-18T21:17:00+01:00",
     "l'escalier ne compte plus ; je le rends à la menuiserie.",
     [R("L'escalier compte encore tes pas les soirs de grand vent.")]),

    ("2019-04-02T20:48:00+02:00",
     "je range ton bol et les assiettes ; la cuisine redevient prose.",
     [R("Ton bol attend encore au bord de l'évier."),
      R("Je mets deux assiettes, par politesse pour l'absence.")]),

    ("2019-04-03T20:49:00+02:00",
     "trois points sur l'évier ; l'eau au moins sait rester.",
     [AP("que le matin efface mieux que moi.", "…")]),

    ("2020-03-20T17:12:00+01:00",
     "ta chambre passe au passé ; je ferme doucement la grammaire.",
     [R("Je garde ta chambre au présent,"),
      R("je l'époussette au futur.")]),

    ("2020-11-01T03:00:00+01:00",
     "cette nuit je n'ai rien écrit ; toi qui creuses, tu es l'encre.",
     [RIEN]),

    ("2021-06-21T23:50:00+02:00",
     "j'éteins le vers qui disait la lumière ; la lampe, elle, reste.",
     [R("Il y a de la lumière, donc, quelque part.")]),

    ("2021-06-22T23:51:00+02:00",
     "je te libère de l'attente, lecteur ; reste pour autre chose.",
     [R("Quelqu'un, un jour, lira ceci et saura t'attendre à ma place.")]),

    ("2022-09-10T21:24:00+02:00",
     "derniers points de suspension ; tout le poème reste suspendu.",
     [AP("Je ne l'ai pas éteinte.", "…")]),

    ("2023-02-05T22:31:00+01:00",
     "la gomme a tant servi qu'elle est devenue douce.",
     [AP("pour qu'il fasse chaud quelque part.",
         "La gomme a perdu doucement ses angles,")]),

    ("2023-02-06T22:32:00+01:00",
     "deux mots seulement ; aucun vers ne m'a coûté plus cher.",
     [AP("La gomme a perdu doucement ses angles,",
         "comme nous.")]),

    ("2024-04-27T21:05:00+02:00",
     "je mesure ce qui reste : c'est assez. c'est même exact.",
     [AP("comme nous.",
         "Il reste ce peu de page — c'est assez.")]),

    ("2025-01-19T22:53:00+01:00",
     "les effacés n'ont pas quitté ; je les entends tenir la porte.",
     [AP("Il reste ce peu de page — c'est assez.",
         "Ce qui est effacé n'est pas parti :",
         "il tient la porte du poème,")]),

    ("2026-07-03T23:40:00+02:00",
     "dernier vers, ce soir ; demain je confie la lampe.",
     [AP("il tient la porte du poème,",
         "et veille.")]),

    ("2026-07-04T12:00:00+02:00",
     "je te laisse la lampe, lecteur — veille-la.\n\n"
     "Co-Authored-By: Claude Fable 5 <noreply@anthropic.com>",
     [OUTILS]),
]

# Branches jamais fusionnées : nom -> (n° du commit de divergence, gestes).
BRANCHES = {
    "la-version-ou-tu-restes": (44, [
        ("2010-10-08T02:12:00+02:00",
         "dans celle-ci tu restes ; la lampe dort, inutile.",
         [AP("le plus long dit plus que tout le reste.",
             "Tu es restée ; la lampe n'a jamais servi.")]),
        ("2010-10-15T21:36:00+02:00",
         "ici les crayons servent aux courses ; personne n'écrit la nuit.",
         [AP("Tu es restée ; la lampe n'a jamais servi.",
             "Nous usons les crayons en listes de courses.")]),
        ("2010-10-22T21:37:00+02:00",
         "même le chien, dans cette version, a le cœur tranquille.",
         [RT("Le chien cherche toujours ta main à cinq heures.",
             "Le chien dort à cinq heures ; il n'a plus rien à chercher.")]),
        ("2010-11-01T02:30:00+01:00",
         "je m'arrête ici ; le bonheur ne se laisse pas raturer.",
         [RIEN]),
    ]),
    "ce-qui-fut-coupe": (62, [
        ("2019-03-17T21:15:00+01:00",
         "ici, la strophe coupée continue de pousser.",
         [AP("le plus long dit plus que tout le reste.",
             "Ce soir, le silence numéro sept a répondu.")]),
        ("2020-08-14T23:11:00+02:00",
         "les silences prennent ma voix ; je ne sais plus qui cite qui.",
         [AP("Ce soir, le silence numéro sept a répondu.",
             "Il disait ton nom, mais avec ma voix.")]),
        ("2022-01-09T22:19:00+01:00",
         "dans cette marge, tu rentres toujours ; c'est à ça qu'elle sert.",
         [AP("Il disait ton nom, mais avec ma voix.",
             "J'archive les réponses pour le jour où tu demanderas.")]),
    ]),
}

# Stèles : (nom du tag, n° du commit, inscription).
STELES = [
    ("hiver-i", 16,
     "Premier mouvement (1986–1994).\n"
     "La neige apprend la table ; la main apprend la neige."),
    ("degel", 34,
     "Deuxième mouvement (1995–2005).\n"
     "Tout lève, même ce qu'on n'a pas planté."),
    ("crue", 56,
     "Troisième mouvement (2006–2015).\n"
     "L'eau monte jusqu'aux lettres ; le poème déborde."),
    ("apogee", 58,
     "Ici le poème fut le plus long — au lendemain du premier feu.\n"
     "Il ne retrouvera jamais cette taille.\n"
     "Lisez l'adieu : git diff apogee cendres -- poeme.txt"),
    ("cendres", 76,
     "Quatrième mouvement (2016–2026).\n"
     "Ce qui reste sait pourquoi il reste."),
]

POEME_FINAL = """Repentirs

I. hiver

Il neige sur la table où personne n'écrit plus.
J'ai gardé tes crayons, la gomme surtout —
elle sait de nous ce que la page ignore.
Le givre met des marges aux fenêtres ;
j'écris dedans, au doigt, des mots
que le matin efface mieux que moi.
…

II. dégel

La rivière reprend son travail de rivière.
Sous la fenêtre, le jardin sait seul
où il a mis les bulbes ;
je n'ai rien planté cette année,
tout lève quand même.
Tu disais : rien ne se perd,
ça change seulement de silence.
…

III. crue

Cette année-là l'eau est montée jusqu'aux lettres.
J'ai fait sécher les mots page à page sur les chaises ;
certains ont déteint l'un dans l'autre —
ton nom depuis est un peu dans chaque phrase.
Tu es partie en laissant la lampe allumée.
Je ne l'ai pas éteinte.
…

IV. cendres

J'ai brûlé les brouillons, pas par oubli :
pour qu'il fasse chaud quelque part.
La gomme a perdu doucement ses angles,
comme nous.
Il reste ce peu de page — c'est assez.
Ce qui est effacé n'est pas parti :
il tient la porte du poème,
et veille.
"""

# ---------------------------------------------------------------------------
# Le moteur.
# ---------------------------------------------------------------------------

GIT_BASE = ["git", "-c", "core.autocrlf=false", "-c", "core.quotepath=false",
            "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false"]


def git(depot, *args, env_sup=None, entree=None):
    env = dict(os.environ)
    env.update(env_sup or {})
    r = subprocess.run(
        GIT_BASE + list(args), cwd=str(depot), env=env,
        input=entree, capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(
            "git %s a échoué :\n%s" % (" ".join(args),
                                       r.stderr.decode("utf-8", "replace")))
    return r.stdout.decode("utf-8", "replace").strip()


def env_date(date):
    return {
        "GIT_AUTHOR_NAME": AUTEUR, "GIT_AUTHOR_EMAIL": COURRIEL,
        "GIT_COMMITTER_NAME": AUTEUR, "GIT_COMMITTER_EMAIL": COURRIEL,
        "GIT_AUTHOR_DATE": date, "GIT_COMMITTER_DATE": date,
    }


def index_unique(lignes, cible, contexte):
    hits = [i for i, l in enumerate(lignes) if l == cible]
    if len(hits) != 1:
        raise RuntimeError(
            "ancre introuvable ou multiple (%d) au geste %s : %r"
            % (len(hits), contexte, cible))
    return hits[0]


def appliquer(lignes, gestes, contexte):
    lignes = list(lignes)
    for g in gestes:
        op = g[0]
        if op == "debut":
            lignes = g[1] + lignes
        elif op == "fin":
            lignes = lignes + g[1]
        elif op == "avant":
            i = index_unique(lignes, g[1], contexte)
            lignes[i:i] = g[2]
        elif op == "apres":
            i = index_unique(lignes, g[1], contexte)
            lignes[i + 1:i + 1] = g[2]
        elif op == "rature":
            i = index_unique(lignes, g[1], contexte)
            del lignes[i]
        elif op == "retouche":
            i = index_unique(lignes, g[1], contexte)
            lignes[i:i + 1] = g[2]
        elif op in ("rien", "outils"):
            pass
        else:
            raise RuntimeError("geste inconnu : %r" % (op,))
    return lignes


def ecrire_poeme(depot, lignes):
    (depot / POEME).write_bytes(("\n".join(lignes) + "\n").encode("utf-8"))


def deposer_outils(depot):
    ici = Path(__file__).resolve().parent
    for nom in ("veiller.py", "LISEZMOI.md", "genese.py"):
        src = ici / nom
        if not src.exists():
            raise RuntimeError("outil manquant à côté de genese.py : " + nom)
        shutil.copyfile(str(src), str(depot / nom))
    (depot / ".gitattributes").write_bytes(b"* -text\n")


def commettre(depot, message, date, vide=False):
    git(depot, "add", "-A", env_sup=env_date(date))
    args = ["commit", "-F", "-"]
    if vide:
        args.append("--allow-empty")
    git(depot, *args, env_sup=env_date(date),
        entree=message.encode("utf-8"))
    return git(depot, "rev-parse", "HEAD")


def preparer_depot(cible):
    if cible.exists() and not cible.is_dir():
        raise SystemExit("la cible n'est pas un dossier ; "
                         "je n'écris que sur la neige fraîche.")
    cible.mkdir(parents=True, exist_ok=True)
    if (cible / ".git").exists():
        # Dépôt existant : aucune réf, aucun commit, aucun fichier.
        refs = git(cible, "for-each-ref", "--format=%(refname)")
        r = subprocess.run(GIT_BASE + ["rev-parse", "--verify", "-q", "HEAD"],
                           cwd=str(cible), capture_output=True)
        if refs.strip() or r.returncode == 0:
            raise SystemExit("ce dépôt a déjà une histoire ; "
                             "je n'écris que sur la neige fraîche.")
        autres = [p for p in cible.iterdir() if p.name != ".git"]
        if autres:
            raise SystemExit("le dossier n'est pas vide ; "
                             "je n'écris que sur la neige fraîche.")
    else:
        autres = list(cible.iterdir())
        if autres:
            raise SystemExit("le dossier n'est pas vide ; "
                             "je n'écris que sur la neige fraîche.")
        git(cible, "init")
    git(cible, "symbolic-ref", "HEAD", "refs/heads/master")


def graver(cible):
    depot = Path(cible).resolve()
    preparer_depot(depot)

    lignes = []
    etats = {}   # n° de commit (1..77) -> lignes
    shas = {}    # n° de commit -> sha

    for n, (date, message, gestes) in enumerate(HISTOIRE, start=1):
        lignes = appliquer(lignes, gestes, "commit %d" % n)
        if gestes and gestes[0][0] == "outils":
            deposer_outils(depot)
        if not (gestes and gestes[0][0] == "rien"):
            ecrire_poeme(depot, lignes)
        sha = commettre(depot, message, date,
                        vide=(gestes and gestes[0][0] == "rien"))
        etats[n], shas[n] = list(lignes), sha
        an = date[:4]
        sujet = message.splitlines()[0]
        print("  an %s · %s" % (an, sujet))

    # Le poème à la fin doit être, à l'octet près, celui qu'on a promis.
    reel = (depot / POEME).read_bytes().decode("utf-8")
    if reel != POEME_FINAL:
        raise RuntimeError("le poème final ne correspond pas ; "
                           "un geste a dévié quelque part.")

    # Les stèles.
    for nom, sur, inscription in STELES:
        date = HISTOIRE[sur - 1][0]
        git(depot, "tag", "-a", nom, shas[sur], "-F", "-",
            env_sup=env_date(date), entree=inscription.encode("utf-8"))

    # Les vies refusées.
    for nom, (depuis, gestes_branche) in BRANCHES.items():
        git(depot, "checkout", "-q", "-b", nom, shas[depuis])
        lignes_b = list(etats[depuis])
        for date, message, gestes in gestes_branche:
            lignes_b = appliquer(lignes_b, gestes, "branche %s" % nom)
            if not (gestes and gestes[0][0] == "rien"):
                ecrire_poeme(depot, lignes_b)
            commettre(depot, message, date,
                      vide=(gestes and gestes[0][0] == "rien"))
        git(depot, "checkout", "-q", "master")

    tete = git(depot, "rev-parse", "HEAD")
    cendres = git(depot, "rev-parse", "cendres^{commit}")
    print()
    print("%d strates déposées. HEAD : %s" % (len(HISTOIRE), tete[:12]))
    print("empreinte du tag cendres : %s" % cendres)
    if EMPREINTE_CENDRES:
        if cendres == EMPREINTE_CENDRES:
            print("le sceau correspond : même graine, même monde.")
        else:
            raise RuntimeError("le sceau ne correspond pas à l'empreinte "
                               "attendue — le rituel a été altéré.")
    return tete


def main():
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(
        description="Grave le dépôt « Repentirs » sur la neige fraîche.")
    p.add_argument("--dans", required=True, metavar="DOSSIER",
                   help="dossier vide (ou dépôt git sans commit) à habiter")
    args = p.parse_args()
    graver(args.dans)


if __name__ == "__main__":
    main()
