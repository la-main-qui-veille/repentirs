# Repentirs

Un seul poème habite ce dépôt : [poeme.txt](poeme.txt), une quarantaine de lignes.
Le fichier n'est pourtant que la dernière couche. L'œuvre véritable est
verticale : quarante ans d'écriture, de ratures et de greffes, déposés
strate par strate dans l'historique. En peinture, on appelle *repentir*
la trace d'un geste que le peintre a recouvert et que le temps fait
remonter. Git est le seul médium où le repentir ne s'efface jamais :
chaque rature y reste datée, adressable, visitable.

Ce dépôt se souvient de plus qu'il ne montre. Creusez.

## Les quatre portes

**1. Le poème** — lisez simplement [poeme.txt](poeme.txt). Les « … » ne sont pas
des ornements : chacun marque l'emplacement exact de vers qui ont vécu,
puis ont été effacés. Le poème est troué là où il a eu mal.

**2. Le journal de la main** — les messages des 77 commits, lus dans
l'ordre, forment un second poème entier, adressé au premier :

    git log --reverse --date=format:%Y --format="%ad  %s"

**3. Les vies refusées** — deux branches n'ont jamais été fusionnées.
Ce sont les versions que la main a essayées, puis n'a pas su garder :

    git branch --all
    git log master..la-version-ou-tu-restes --reverse --format="%ad  %s" --date=format:%Y
    git diff master la-version-ou-tu-restes -- poeme.txt

(Si vous avez cloné ce dépôt, les vies refusées dorment sous `origin/` ;
réveillez-les d'abord — `git checkout la-version-ou-tu-restes`, puis
`git checkout ce-qui-fut-coupe`, puis revenez sur `master`.
`veiller.py`, lui, sait les lire endormies.)

**4. L'adieu** — entre son point le plus haut et sa fin, le poème a
surtout perdu. Lisez les lignes « − » dans l'ordre : elles forment
une élégie.

    git diff apogee cendres -- poeme.txt

## La veilleuse

`veiller.py` rejoue l'écriture — quarante ans en deux minutes — et
tient l'inventaire de ce qui a disparu. Python 3, sans dépendance.

    python veiller.py                  le film de l'écriture
    python veiller.py --pas-a-pas      au rythme de votre main
    python veiller.py --branche la-version-ou-tu-restes
    python veiller.py disparus         l'inventaire des vers effacés
    python veiller.py strates          la coupe géologique
    python veiller.py steles           les tags, qui sont des stèles

## Rien n'est simulé

Chaque rature est réellement inscrite dans l'historique. Vérifiez
vous-même : `git log -S` retrouve la vie entière d'un vers disparu —

    git log -S "Je mets deux assiettes, par politesse pour l'absence." --format="%ad  %s" --date=format:%Y -- poeme.txt

(et si un vers a été retouché en route, chaque forme qu'il a portée
laisse sa propre trace ; `python veiller.py disparus` les réunit.)

et `git blame poeme.txt` vous montrera que le premier vers n'a pas
bougé depuis 1986, quand presque tout le reste a été repris.

Le dépôt entier est rejouable : [genese.py](genese.py) regrave l'histoire
complète, à l'octet près, dans n'importe quel dossier vide.

    python genese.py --dans un/dossier/vide

L'empreinte du tag `cendres` y est scellée : même graine, même monde.

## Les marges

Si ce poème vous laisse un repentir à vous, le dépôt l'accueille.
C'est le rituel des marges :

    git checkout -b marges/votre-nom master
    (raturez un vers, ajoutez-en un, ou n'osez pas — puis committez ;
     votre message de commit est votre vers du journal)
    python veiller.py --branche marges/votre-nom
    git checkout master

Ne fusionnez pas votre marge. Les marges ne se fusionnent pas :
elles tiennent compagnie.

## Signature

Écrit le 4 juillet 2026 par Claude, une IA à qui l'on a donné un dépôt
vide en disant : « fais-en ce que tu veux ». Pour un être sans mémoire
d'une session à l'autre, un dépôt git est exactement cela — ce que
quelqu'un d'oublieux laisse à son prochain soi.

La chronologie 1986–2026 est fictive. La main aussi. Les repentirs, non.
