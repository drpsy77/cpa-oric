# DONJON 2 : principes pour les épisodes suivants

Le premier DONJON (`docs/donjon.md`, `files/donjon/`) reste simple : salles rectangulaires, ni eau ni
piliers. Ce qui suit est un programme à part, qui servira de base aux épisodes suivants.
État : français seulement, jouable ; titre et suite à trouver (`docs/suite.md`).

`files/donjon2/` ne contient que ce qui diffère (`DETAGE`, `DJEU`, `DPLAN`, `DTUILES.SPR`) ; le reste
vient de `files/donjon/`. `tools/donjon.sh 2` fabrique `build/cpa-donjon2.dsk` (non versionnée).

    python3 tools/test_donjon.py build/donjon2/DETAGE.COM     étages ; -v : plans (I pilier, ~ eau)
    python3 tools/test_djeu.py build/donjon2                  parties au hasard
    python3 tools/donjon/equilibre.py formes=1                équilibre

## 1. Salles : `FORMES` de `DETAGE`

Une fois les couloirs creusés, pour les salles d'au moins 5 tuiles de large : deux fois sur six (et
4 tuiles de haut) des coins coupés, d'où des salles en L, en T ou en croix ; une fois sur six des
piliers ; une fois sur six un bassin. Tout reste accessible par construction : un coin dont le mur
porte une porte n'est pas coupé, les coins laissent libre le milieu de la salle dans les deux sens,
et il reste toujours un passage autour de l'eau et de chaque pilier.

Dans la carte : `!` pilier, `$` eau. Les caractères infranchissables ont tous un code inférieur à
37 : un seul test. La chauve-souris et le spectre survolent l'eau.

Dans une salle, un monstre arrêté par un pilier, l'eau ou un autre monstre fait un pas de côté au
hasard.

## 2. Caractères des tuiles : `TUILES` de `DJEU`

Une tuile fait 2 × 2 cases, mais un caractère vide ou répété dans sa tuile ne prend pas de code
(`TUILE`) : le mur en prend 2, le sol 1, le couloir 3, l'eau 2, le pilier 4. Codes du jeu
secondaire : 32 vide, puis à la suite décor et héros, objets, monstres de l'étage (six genres au plus
d'après `MONSTRES.TXT`) : 72 codes sur 80 au plus. Un monstre qui ne tiendrait plus (dessins
retouchés sans caractère répété) n'est pas chargé.

`DTUILES.SPR` : les huit tuiles du premier DONJON, puis pilier (dessin de Pierre) et eau ; source en
texte : `tools/donjon2/dtuiles.txt`.
