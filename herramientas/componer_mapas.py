"""
Dibuja los mapas como texto (una letra = un tile de 16x16) en herramientas/mapas/*.txt.
Después herramientas/construir_proyecto.gd los convierte en escenas de Godot con TileMapLayer.

Solo hace falta para regenerar los mapas desde cero. Si prefieres, edita los mapas
directamente en Godot con el editor de TileMap (escenas/mapas/*.tscn).

Leyenda exterior:
  .  tierra        :  tierra oscura   =  asfalto       -  asfalto con línea   c  concreto
  "  pasto seco (aquí aparecen criaturas)              s  arena naranja        T  charco tóxico
  V  abismo        N  borde norte del acantilado      #  muro (arriba)        W  muro (cara)
  o  barril        O  barril tóxico   k  chatarra      n  neumáticos          Y  árbol muerto
  P  cartel        F  fogata          z  cama de cartón v  viga oxidada       |  valla
  [ ]  auto oxidado (2 tiles)         R r  contenedor rojo (techo / cara)
  U u  contenedor azul                { }  portón de Bastión                  H  escotilla del búnker

Leyenda extra de Bastión de Óxido (ciudad 1):
  a  arena oxidada   p q  placas de metal (calles)   d  dunas de óxido (criaturas)   j  chatarral (criaturas)
  D E  puerta de contenedor rojo / azul    w e  ventana de contenedor rojo / azul    L  farol
  b  cinta transportadora    l  charco de aceite    g  fondo seco del puerto    x  reja con púas
"""
import math
import os
import random

AQUI = os.path.dirname(os.path.abspath(__file__))
rng = random.Random(2024)

W, H = 72, 42
m = [["." for _ in range(W)] for _ in range(H)]

def rect(x0, y0, x1, y1, ch):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if 0 <= x < W and 0 <= y < H:
                m[y][x] = ch

def manchas(x0, y0, x1, y1, ch, prob):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if rng.random() < prob and m[y][x] == ".":
                m[y][x] = ch

def blob(cx, cy, rx, ry, ch):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if 0 <= x < W and 0 <= y < H:
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0 + rng.uniform(-0.25, 0.1):
                    m[y][x] = ch

def poner(x, y, ch):
    m[y][x] = ch

# Tierra oscura salpicada
manchas(0, 0, W - 1, H - 1, ":", 0.08)

# Norte: el acantilado (abismo + borde)
rect(0, 0, 51, 1, "V")
rect(0, 2, 51, 2, "N")
# Oeste y sur: ruinas
rect(0, 0, 1, H - 1, "#")
rect(0, H - 3, W - 1, H - 3, "#")
rect(0, H - 2, W - 1, H - 1, "W")

# Bastión de Óxido (noreste): muralla de contenedores con el portón
for x in range(52, W):
    bloque = (x - 52) // 3
    top, cara = ("R", "r") if bloque % 2 == 0 else ("U", "u")
    poner(x, 0, top)
    for y in range(1, 6):
        poner(x, y, cara)
rect(61, 4, 61, 5, "{")
rect(62, 4, 62, 5, "}")
# Arena naranja del desierto alrededor de Bastión
for y in range(6, H - 3):
    for x in range(50, W):
        if x > 55 or rng.random() < (x - 49) / 7:
            if m[y][x] in ".:":
                m[y][x] = "s"
rect(W - 1, 0, W - 1, H - 1, "r")

# Plaza del búnker (oeste)
rect(2, 25, 12, 36, "c")
rect(12, 29, 12, 33, "c")
rect(2, 23, 12, 23, "#")
rect(2, 24, 12, 24, "W")
rect(5, 23, 7, 24, ".")          # hueco en el muro
poner(6, 30, "H")                 # escotilla del Refugio Cero
poner(3, 26, "o")
poner(11, 27, "k")
poner(3, 35, "n")
poner(10, 35, "O")
rect(2, 37, 9, 37, "|")

# Camino principal (oeste -> este) y subida al portón
rect(13, 30, 62, 32, "=")
for x in range(13, 60, 2):
    poner(x, 31, "-")
rect(60, 6, 62, 29, "=")
for y in range(6, 30):
    if rng.random() < 0.15:
        poner(rng.choice((60, 61, 62)), y, "=")

# El gato atrapado bajo la viga (prólogo)
poner(17, 28, "v")
poner(16, 28, "k")
poner(18, 27, "k")
poner(16, 27, "n")

# Cuello de botella: ruinas que bloquean el paso hasta terminar el prólogo
rect(22, 3, 23, 28, "#")
rect(22, 29, 23, 29, "W")
rect(22, 33, 23, 38, "#")
for y in range(4, 28, 3):
    poner(22, y, "W")

# Pastizales (zonas de encuentro)
blob(31, 9, 6, 4, '"')
blob(44, 22, 6, 4, '"')
blob(34, 36, 7, 2, '"')
blob(55, 16, 4, 4, '"')

# Decoración del páramo
for (x, y) in ((34, 30), (46, 32), (53, 30)):
    poner(x, y, "[")
    poner(x + 1, y, "]")
for (x, y) in ((27, 16), (39, 14), (48, 8), (26, 25), (40, 37), (14, 12), (8, 8), (17, 18)):
    poner(x, y, "Y")
for (x, y) in ((29, 20), (30, 20), (41, 28), (18, 6), (19, 6), (36, 18)):
    poner(x, y, rng.choice("oknO"))
blob(38, 26, 2, 1, "T")
blob(13, 20, 2, 1, "T")
for (x, y) in ((25, 4), (26, 4), (27, 4), (44, 4), (45, 4)):
    poner(x, y, "k")
# Ruinas sueltas al oeste del cuello de botella
rect(4, 6, 8, 6, "#")
rect(4, 7, 8, 7, "W")
rect(14, 14, 17, 14, "#")
rect(14, 15, 17, 15, "W")

# Campamento de los oprimidos frente a Bastión
poner(57, 11, "F")
poner(55, 11, "z")
poner(58, 13, "z")
poner(64, 8, "P")
poner(66, 12, "o")
poner(67, 12, "k")
poner(68, 18, "n")

def guardar(nombre, mapa):
    ruta = os.path.join(AQUI, "mapas", nombre)
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        f.write("\n".join("".join(fila) for fila in mapa) + "\n")

# --- Menos páramo vacío (dic 2026): el barrio en ruinas del oeste, un paso a desnivel caído
# y pilas de contenedores en las afueras de Bastión. Solo rect/poner (no gasta rng: los demás
# mapas salen iguales).
def ruina(x0, y0, x1, y1, ch_top="#", ch_cara="W"):
    rect(x0, y0, x1, y1 - 1, ch_top)
    rect(x0, y1, x1, y1, ch_cara)

ruina(2, 3, 21, 7)                 # edificios derrumbados al norte del barrio
ruina(15, 8, 21, 20)               # manzana caída junto al cuello de botella
ruina(2, 8, 6, 14)
for (x, y) in ((7, 9), (8, 9), (13, 10), (14, 16), (3, 18), (4, 18), (12, 20)):
    poner(x, y, "k")
for (x, y) in ((7, 15), (14, 21)):
    poner(x, y, "n")
poner(13, 13, "o")
poner(9, 18, "[")
poner(10, 18, "]")
# Paso a desnivel caído (centro-norte) y un bloque de oficinas
ruina(40, 3, 49, 8)
ruina(31, 14, 36, 18)
for (x, y) in ((37, 15), (38, 16), (30, 15), (41, 9), (47, 9), (39, 11)):
    poner(x, y, "k")
for (x, y) in ((26, 19), (42, 14)):
    poner(x, y, "[")
    poner(x + 1, y, "]")
rect(33, 24, 35, 25, "T")
for (x, y) in ((28, 11), (46, 15), (35, 27)):
    poner(x, y, "Y")
# Pilas de contenedores en las afueras de Bastión (los que no entraron en la muralla)
for (x0, y0, x1, ch) in ((64, 15, 69, "R"), (65, 26, 70, "U"), (52, 35, 57, "R")):
    cara = "r" if ch == "R" else "u"
    rect(x0, y0, x1, y0, ch)
    rect(x0, y0 + 1, x1, y0 + 2, cara)
for (x, y) in ((63, 33), (69, 36), (58, 24), (51, 26)):
    poner(x, y, "n")
for (x, y) in ((68, 30), (64, 20), (56, 38)):
    poner(x, y, "o")

guardar("superficie.txt", m)

# Refugio Cero (interior)
#  # techo   W pared   . , piso   b B cama   m M mesa   L casillero   G generador
#  E estante   H escalera   x caja   a alfombra
refugio = [
    "################",
    "#WWWWWWWWWWWWWW#",
    "#LLE.H....E.GG.#",
    "#..............#",
    "#b......aa....x#",
    "#B......aa.,...#",
    "#..,...........#",
    "#.....mM.....,.#",
    "#..............#",
    "################",
]
guardar("refugio_cero.txt", [list(f) for f in refugio])


# ---------------------------------------------------------------------------
# BASTIÓN DE ÓXIDO (Ciudad 1). Las construcciones grandes (trituradora, buque, grúa,
# tienda, posada...) no son tiles: las pone construir_proyecto.gd encima del mapa.
# ---------------------------------------------------------------------------
rng = random.Random(77)
BW, BH = 60, 46
b = [["a" for _ in range(BW)] for _ in range(BH)]

def brect(x0, y0, x1, y1, ch):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if 0 <= x < BW and 0 <= y < BH:
                b[y][x] = ch

def bset(x, y, ch):
    if 0 <= x < BW and 0 <= y < BH:
        b[y][x] = ch

def bmanchas(x0, y0, x1, y1, ch, prob, sobre="a"):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if b[y][x] == sobre and rng.random() < prob:
                b[y][x] = ch

def bblob(cx, cy, rx, ry, ch, sobre=None):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if 0 <= x < BW and 0 <= y < BH and (sobre is None or b[y][x] in sobre):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0 + rng.uniform(-0.25, 0.1):
                    b[y][x] = ch

def casa(x0, y0, ancho, color="R", puerta=None, ventanas=()):
    """Contenedor-casa visto desde arriba: 2 filas de techo y 1 fila de frente con puerta/ventanas."""
    top, cara, pu, ve = ("R", "r", "D", "w") if color == "R" else ("U", "u", "E", "e")
    brect(x0, y0, x0 + ancho - 1, y0 + 1, top)
    brect(x0, y0 + 2, x0 + ancho - 1, y0 + 2, cara)
    if puerta is not None:
        bset(x0 + puerta, y0 + 2, pu)
    for v in ventanas:
        bset(x0 + v, y0 + 2, ve)

# Muralla de contenedores alrededor de toda la ciudad
for x in range(BW):
    col = "R" if (x // 3) % 2 == 0 else "U"
    bset(x, 0, col); bset(x, 1, col.lower())
    bset(x, BH - 2, col); bset(x, BH - 1, col.lower())
for y in range(BH):
    bset(0, y, "R"); bset(BW - 1, y, "U")

# Puerta sur (de vuelta al páramo)
brect(28, BH - 2, 31, BH - 1, "p")
bset(27, BH - 2, "{"); bset(27, BH - 1, "{"); bset(32, BH - 2, "}"); bset(32, BH - 1, "}")

# --- Puerto seco (norte): el buque encallado y el trono de Rictus
brect(10, 2, 44, 10, "g")
bmanchas(10, 2, 44, 10, "G", 0.35, "g")
brect(29, 4, 37, 9, "p")                 # plataforma del trono
for x in range(29, 38, 2):
    bset(x, 4, "q")
bset(29, 9, "L"); bset(37, 9, "L")
brect(30, 10, 32, 23, "p")               # Avenida del Impuesto (puerto -> plaza)
for y in range(11, 23, 3):
    bset(31, y, "q")
bset(29, 12, "L"); bset(33, 18, "L")
# contenedores a los lados de la avenida
casa(24, 11, 5, "R", puerta=2)
casa(24, 15, 5, "U", ventanas=(1, 3))
casa(24, 19, 5, "R", puerta=1, ventanas=(3,))
casa(34, 11, 5, "U", ventanas=(2,))
casa(34, 15, 5, "R", puerta=3, ventanas=(1,))
casa(34, 19, 5, "U", puerta=2)
brect(10, 11, 23, 11, "x")               # reja del puerto (oeste)
brect(39, 11, 45, 11, "x")               # reja del puerto (este)

# --- Plaza central
brect(19, 24, 41, 33, "c")
for (x, y) in ((19, 24), (41, 24), (19, 33), (41, 33)):
    bset(x, y, "L")
bset(23, 30, "l"); bset(38, 32, "l")
# La trituradora (oeste de la plaza) y la cinta que la alimenta desde el vertedero
brect(11, 23, 18, 30, "p")
brect(14, 13, 15, 22, "b")
brect(13, 13, 13, 22, "p"); brect(16, 13, 16, 22, "p")
for y in range(13, 23, 2):
    bset(14, y, "B"); bset(15, y + 1, "B")
# Calle sur (plaza -> puerta)
brect(28, 34, 31, BH - 3, "p")
for y in range(35, BH - 3, 3):
    bset(29, y, "q")
bset(27, 38, "L"); bset(32, 41, "L")
# Calle este (plaza -> dunas) y oeste (plaza -> barrio oeste)
brect(42, 25, 46, 27, "p")
brect(11, 31, 18, 33, "p")

# --- Barrio oeste: casas de contenedores
casa(2, 14, 4, "U", puerta=1)
casa(2, 18, 6, "R", puerta=2, ventanas=(4,))
casa(2, 22, 5, "U", ventanas=(1, 3))
casa(2, 26, 6, "R", puerta=4, ventanas=(1,))
casa(2, 31, 6, "U", ventanas=(3,))          # aquí está el mural
casa(2, 36, 5, "R", puerta=2)
casa(2, 40, 6, "U", puerta=1, ventanas=(4,))
brect(8, 13, 10, 43, "p")
bset(9, 20, "L"); bset(9, 34, "L")
# --- Barrio este (al sur de la tienda)
casa(36, 35, 5, "R", puerta=2)
casa(36, 39, 5, "U", ventanas=(1, 3))
casa(42, 35, 4, "U", puerta=1)
casa(42, 39, 4, "R", ventanas=(2,))
brect(33, 34, 46, 34, "p")

# --- Vertedero (noroeste): chatarral donde salen criaturas
brect(1, 2, 9, 10, "a")
bblob(5, 6, 4, 4, "j")
bmanchas(1, 2, 9, 10, "J", 0.25, "j")
for (x, y) in ((2, 3), (8, 3), (3, 9), (7, 8)):
    bset(x, y, rng.choice("knok"))
brect(1, 11, 9, 11, "a")
brect(10, 12, 12, 12, "p")

# --- Dunas de óxido (este), separadas por una muralla con un paso
for y in range(2, BH - 2):
    if not (24 <= y <= 27):
        bset(47, y, "U" if y % 6 < 3 else "R")
brect(48, 2, 58, BH - 3, "s")
bblob(53, 8, 4, 4, "d", "s")             # alrededor de las torres del norte
bblob(52, 20, 5, 6, "d", "s")
bblob(54, 34, 4, 6, "d", "s")
bmanchas(48, 2, 58, BH - 3, "d", 0.12, "s")
bmanchas(48, 2, 58, BH - 3, "S", 0.3, "d")
for (x, y) in ((50, 14), (57, 28), (49, 40), (56, 4)):
    bset(x, y, rng.choice("kn"))

# --- Detalles
for (x, y) in ((20, 34), (12, 12), (44, 30), (25, 9), (40, 3), (18, 40), (46, 22)):
    if b[y][x] in "ap":
        bset(x, y, rng.choice("onk"))
bset(12, 40, "F")                        # fogata junto a la posada
bmanchas(1, 2, BW - 2, BH - 3, ":", 0.06, "a")

guardar("bastion_oxido.txt", b)
print("Mapas escritos en", os.path.join(AQUI, "mapas"))


# ---------------------------------------------------------------------------
# BASTIÓN: salida este (hacia la Autopista Quemada). La tapan contenedores caídos
# hasta que la ciudad es libre y Bruno los mueve con su grúa.
# ---------------------------------------------------------------------------
for y in (30, 31):
    b[y][BW - 1] = "s"
guardar("bastion_oxido.txt", b)


# ---------------------------------------------------------------------------
# LA AUTOPISTA QUEMADA (camino de Bastión al Sumidero). Atlas exterior.
#   %  &  pasto de ceniza (Lobos de Ceniza)   _  baranda   ~  asfalto roto
# ---------------------------------------------------------------------------
rng = random.Random(505)
AW, AH = 64, 26
a = [["." for _ in range(AW)] for _ in range(AH)]

def arect(x0, y0, x1, y1, ch):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if 0 <= x < AW and 0 <= y < AH:
                a[y][x] = ch

def ablob(cx, cy, rx, ry, ch, sobre=None):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if 0 <= x < AW and 0 <= y < AH and (sobre is None or a[y][x] in sobre):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0 + rng.uniform(-0.25, 0.1):
                    a[y][x] = ch

for y in range(AH):
    for x in range(AW):
        if rng.random() < 0.12:
            a[y][x] = ":"
arect(0, 0, AW - 1, 0, "#"); arect(0, 1, AW - 1, 1, "W")
arect(0, AH - 2, AW - 1, AH - 2, "#"); arect(0, AH - 1, AW - 1, AH - 1, "W")
arect(0, 0, 0, AH - 1, "#"); arect(AW - 1, 0, AW - 1, AH - 1, "#")
# la autopista (de oeste a este)
arect(0, 9, AW - 2, 15, "=")
for x in range(1, AW - 1, 2):
    a[12][x] = "-"
for _ in range(26):
    a[rng.randrange(9, 16)][rng.randrange(1, AW - 2)] = "~"
arect(1, 8, AW - 2, 8, "_"); arect(1, 16, AW - 2, 16, "_")
for x in (20, 21, 22, 44, 45, 46):      # huecos en la baranda para bajar al pasto de ceniza
    a[16][x] = "="
for x in (9, 10, 57, 58, 59, 60):       # huecos al norte (ruinas y la boca del metro)
    a[8][x] = "="
# el camión cruzado y una barricada de autos: hay que rodear por el pasto de ceniza
for y in range(9, 16):
    a[y][33] = "k" if y % 2 else "o"
for (x, y) in ((31, 10), (35, 13), (34, 9)):
    a[y][x] = "["; a[y][x + 1] = "]"
# sur: el pasto de ceniza
arect(1, 17, AW - 2, AH - 3, ".")
ablob(14, 20, 9, 3, "%"); ablob(32, 20, 10, 3, "%"); ablob(51, 20, 8, 3, "%")
for y in range(17, AH - 2):
    for x in range(1, AW - 1):
        if a[y][x] == "%" and rng.random() < 0.35:
            a[y][x] = "&"
for (x, y) in ((6, 18), (25, 22), (40, 19), (58, 22), (17, 23)):
    a[y][x] = rng.choice("Ykn")
# norte: ruinas de la ciudad vieja
for (x0, x1) in ((3, 7), (14, 19), (25, 30), (38, 43)):
    arect(x0, 2, x1, 2, "#"); arect(x0, 3, x1, 3, "W")
for (x, y) in ((11, 5), (23, 6), (36, 5), (48, 4), (52, 6)):
    a[y][x] = rng.choice("okYn")
for (x, y) in ((16, 6), (44, 5)):
    a[y][x] = "["; a[y][x + 1] = "]"
ablob(30, 5, 3, 1, "%")
# la boca del metro (este): paredes a los lados de la escalera
arect(56, 2, 62, 4, "#")
arect(57, 5, 57, 7, "W"); arect(61, 5, 61, 7, "W")
arect(58, 5, 60, 7, ".")
# Menos tierra vacía (dic 2026): otro edificio caído al norte y chatarra en las esquinas del sur
arect(45, 2, 51, 3, "#"); arect(45, 4, 51, 4, "W")
for (x, y) in ((44, 6), (52, 5), (9, 7), (21, 4)):
    a[y][x] = "k"
for (x, y) in ((58, 18), (2, 22)):
    a[y][x] = "["; a[y][x + 1] = "]"
for (x, y) in ((61, 20), (60, 23), (57, 21), (3, 18), (2, 20), (8, 23), (62, 17)):
    a[y][x] = "nko"[(x + y) % 3]
guardar("autopista.txt", a)


# ---------------------------------------------------------------------------
# EL SUMIDERO (Ciudad 2). Atlas propio "subterraneo":
#   #  roca   W w  pared de túnel (con tubo)   A M G  azulejos del andén (letrero / grafiti)
#   . ,  andén   _  borde amarillo   =  vía   ~  lodo tóxico   o  orilla
#   | -  pasarela de madera   x  pasarela rota   h  hongos (criaturas)   m  musgo   r  rejilla
#   c  charco tóxico (infecta)   t T  tubos   l L  piso del laboratorio   P  pared del laboratorio
#   K  cristal blindado   g q  gas (criaturas, hace falta máscara)   n N  túnel oscuro (criaturas)
#   E  escalera   k  cajas   b  barril tóxico   z  colchón   f  fogón   H  hongo grande   v  valla
# ---------------------------------------------------------------------------
rng = random.Random(909)
SW, SH = 64, 48
s = [["#" for _ in range(SW)] for _ in range(SH)]

def srect(x0, y0, x1, y1, ch):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if 0 <= x < SW and 0 <= y < SH:
                s[y][x] = ch

def sblob(cx, cy, rx, ry, ch, sobre=None):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if 0 <= x < SW and 0 <= y < SH and (sobre is None or s[y][x] in sobre):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0 + rng.uniform(-0.25, 0.1):
                    s[y][x] = ch

def smanchas(x0, y0, x1, y1, ch, prob, sobre):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if s[y][x] in sobre and rng.random() < prob:
                s[y][x] = ch

# --- Andén del Mercado (norte-oeste): la escalera, la tienda y el dormitorio en vagones
srect(1, 3, 31, 3, "A")
for x in (6, 15, 24):
    s[3][x] = "M"
s[3][28] = "G"; s[3][20] = "G"
srect(1, 4, 31, 8, ".")
smanchas(1, 4, 31, 8, ",", 0.12, ".")
srect(1, 9, 31, 9, "_")
srect(1, 10, 31, 11, "=")
s[3][3] = "E"; s[3][4] = "E"; s[2][3] = "E"; s[2][4] = "E"
for (x, y) in ((1, 5), (2, 8), (29, 4), (30, 5)):
    s[y][x] = rng.choice("kb")
s[7][27] = "f"; s[6][2] = "z"; s[7][2] = "z"
# --- Jardín de hongos (norte-este): aquí salen criaturas
srect(32, 3, 62, 3, "W"); s[3][40] = "w"; s[3][52] = "w"
srect(32, 4, 62, 11, "m")
sblob(46, 7, 11, 3, "h", "m")
smanchas(32, 4, 62, 11, "h", 0.08, "m")
for (x, y) in ((35, 5), (58, 5), (39, 10), (55, 10), (62, 8)):
    s[y][x] = "H"
s[8][33] = "c"; s[5][50] = "c"
# --- Río de lodo tóxico (lo cruzan pasarelas de madera podrida)
srect(1, 12, 62, 12, "o"); srect(1, 13, 62, 16, "~")
srect(10, 12, 11, 16, "|"); srect(42, 12, 43, 16, "|"); srect(26, 12, 26, 16, "x")
# --- La Plaza del Antídoto (centro): el laboratorio blanco de Vesper
srect(1, 17, 62, 33, ".")
smanchas(1, 17, 62, 33, ",", 0.1, ".")
srect(1, 17, 13, 33, "m")                         # barrio de los vagones (oeste)
smanchas(1, 17, 13, 33, ",", 0.2, "m")
srect(23, 17, 38, 26, "P")                        # detrás del laboratorio
srect(18, 27, 44, 33, "l")                        # piso limpio frente al laboratorio
srect(18, 30, 44, 30, "L")
srect(38, 31, 44, 31, "v")                        # valla de la fila del antídoto
for (x, y) in ((3, 19), (4, 19), (11, 21), (3, 27), (12, 31), (2, 32)):
    s[y][x] = rng.choice("zzk")
s[24][7] = "f"; s[30][7] = "f"
for (x, y) in ((50, 19), (56, 24), (48, 30), (60, 20)):
    s[y][x] = rng.choice("kb")
for (x, y) in ((15, 22), (52, 27), (47, 21), (58, 31), (20, 18)):
    s[y][x] = "c"
s[17][45] = "r"; s[25][14] = "r"; s[29][55] = "r"
# --- Segundo río de lodo
srect(1, 34, 62, 34, "o"); srect(1, 35, 62, 37, "~")
srect(8, 34, 9, 37, "|"); srect(30, 34, 31, 37, "|"); srect(19, 34, 19, 37, "x")
# --- Sur-oeste: el taller de Nilo y la familia de Iris
srect(1, 38, 24, 46, "m")
smanchas(1, 38, 24, 46, ",", 0.15, "m")
for (x, y) in ((2, 39), (3, 39), (22, 45), (14, 46)):
    s[y][x] = rng.choice("kbz")
s[44][4] = "f"
# --- Túneles oscuros (sur-centro): Tejedor de Sombras y Humanoides
srect(25, 38, 46, 46, "n")
for y in (40, 44):
    srect(25, y, 46, y, "n")
smanchas(25, 38, 46, 46, "N", 0.3, "n")
srect(25, 38, 25, 39, "W"); srect(25, 45, 25, 46, "W")
# --- Colector de Gas (sur-este): solo con Máscara de Filtro. Guardián de Flora.
srect(47, 38, 47, 46, "W")
s[41][47] = "r"; s[42][47] = "r"
srect(48, 38, 62, 46, "g")
smanchas(48, 38, 62, 46, "q", 0.35, "g")
for (x, y) in ((50, 39), (60, 45), (61, 39)):
    s[y][x] = "T"
# bordes
srect(0, 0, 0, SH - 1, "#"); srect(SW - 1, 0, SW - 1, SH - 1, "#")
srect(0, SH - 1, SW - 1, SH - 1, "#")
# Salida este de la plaza: el túnel que la Organización tenía cerrado (lleva al Paso del Smog)
s[24][SW - 1] = "."; s[25][SW - 1] = "."; s[24][SW - 2] = "."; s[25][SW - 2] = "."
guardar("sumidero.txt", s)
print("Mapas de la Ciudad 2 escritos")



# ---------------------------------------------------------------------------
# Ayudantes genéricos para los mapas nuevos (trabajan sobre cualquier grilla)
# ---------------------------------------------------------------------------
def grilla(ancho_, alto_, ch):
    return [[ch for _ in range(ancho_)] for _ in range(alto_)]

def g_rect(m_, x0, y0, x1, y1, ch):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if 0 <= y < len(m_) and 0 <= x < len(m_[0]):
                m_[y][x] = ch

def g_blob(m_, r_, cx, cy, rx, ry, ch, sobre=None):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if 0 <= y < len(m_) and 0 <= x < len(m_[0]) and (sobre is None or m_[y][x] in sobre):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0 + r_.uniform(-0.25, 0.1):
                    m_[y][x] = ch

def g_manchas(m_, r_, x0, y0, x1, y1, ch, prob, sobre):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if 0 <= y < len(m_) and 0 <= x < len(m_[0]) and m_[y][x] in sobre and r_.random() < prob:
                m_[y][x] = ch


# ---------------------------------------------------------------------------
# EL PASO DEL SMOG (camino del Sumidero a Ciudad Neón). Atlas "neon":
#   .  asfalto   -  línea pintada   s S  smog (criaturas)   g  guardarrail   V  vacío
#   #  techo     W w  pared / con ventana   o  barril   k  cajas   b  basura   n  cono   u  auto
# ---------------------------------------------------------------------------
r = random.Random(3101)
PW, PH = 60, 26
ps = grilla(PW, PH, ".")
g_rect(ps, 0, 0, PW - 1, 1, "V"); g_rect(ps, 0, PH - 2, PW - 1, PH - 1, "V")
g_rect(ps, 0, 0, 0, PH - 1, "V"); g_rect(ps, PW - 1, 0, PW - 1, PH - 1, "V")
# la carretera (oeste a este) con su línea pintada y guardarraíles
for x in range(1, PW - 1, 2):
    ps[12][x] = "-"
g_rect(ps, 0, 10, 0, 14, "."); g_rect(ps, PW - 1, 10, PW - 1, 14, ".")
g_rect(ps, 1, 9, PW - 2, 9, "g"); g_rect(ps, 1, 15, PW - 2, 15, "g")
for x in (14, 15, 16, 33, 34, 47, 48):
    ps[9][x] = "."
for x in (9, 10, 11, 27, 28, 29, 44, 45, 52, 53):
    ps[15][x] = "."
# norte: ruinas de edificios viejos tapados de smog
for (x0, x1, y1) in ((3, 9, 4), (19, 27, 5), (38, 44, 4), (50, 56, 3)):
    g_rect(ps, x0, 2, x1, y1 - 1, "#"); g_rect(ps, x0, y1, x1, y1, "W")
    for x in range(x0 + 1, x1, 3):
        ps[y1][x] = "w"
g_blob(ps, r, 14, 5, 4, 2, "s", "."); g_blob(ps, r, 33, 6, 5, 2, "s", "."); g_blob(ps, r, 48, 6, 3, 2, "s", ".")
# sur: el campo de smog (aquí cazan los Espectros Sónicos)
g_blob(ps, r, 10, 19, 8, 3, "s", "."); g_blob(ps, r, 29, 20, 10, 3, "s", "."); g_blob(ps, r, 50, 19, 7, 3, "s", ".")
g_manchas(ps, r, 1, 2, PW - 2, PH - 3, "S", 0.3, "s")
for (x, y) in ((5, 17), (21, 22), (38, 18), (57, 22), (17, 7), (46, 7)):
    ps[y][x] = r.choice("okb")
# autos abandonados y conos en la carretera
for (x, y) in ((18, 11), (24, 13), (37, 10), (41, 14), (55, 11)):
    ps[y][x] = "u"
for (x, y) in ((22, 10), (22, 14), (39, 12), (30, 13)):
    ps[y][x] = "n"
guardar("paso_smog.txt", ps)


# ---------------------------------------------------------------------------
# CIUDAD NEÓN (Ciudad 3). Atlas "neon":
#   : ;  acera   , =  calle (= con línea)   a A  alfombra de la sala de juegos (criaturas)
#   t  tarima del escenario   # W w C M  techo y paredes (con ventana / letrero cian / magenta)
#   c m  línea de neón en el suelo   r  rejilla   l  charco de luz   x  arcade   X  mesa de casino
#   o k b n  barril, cajas, basura, cono
# ---------------------------------------------------------------------------
r = random.Random(3303)
NW, NH = 56, 40
cn = grilla(NW, NH, ":")
g_manchas(cn, r, 0, 0, NW - 1, NH - 1, ";", 0.12, ":")
g_rect(cn, 0, 0, NW - 1, 0, "#")
for x in range(NW):
    cn[1][x] = r.choice("WWwWCM")
g_rect(cn, 0, 0, 0, NH - 1, "#"); g_rect(cn, NW - 1, 0, NW - 1, NH - 1, "#")
g_rect(cn, 0, NH - 1, NW - 1, NH - 1, "#")
# avenida norte-sur (de la puerta del sur a la del norte) y la calle este-oeste
g_rect(cn, 26, 0, 29, NH - 1, ",")
for y in range(0, NH, 2):
    cn[y][27] = "="; cn[y][28] = "="
g_rect(cn, 1, 18, NW - 2, 21, ",")
g_rect(cn, 25, 0, 25, 1, "#"); g_rect(cn, 30, 0, 30, 1, "#")
g_rect(cn, 25, NH - 1, 25, NH - 1, "#"); g_rect(cn, 30, NH - 1, 30, NH - 1, "#")
# líneas de neón que bordean la calle
for x in range(1, NW - 1):
    if cn[17][x] in ":;":
        cn[17][x] = "c" if (x // 4) % 2 else ":"
    if cn[22][x] in ":;":
        cn[22][x] = "m" if (x // 4) % 2 else ":"
# noreste: la tarima del escenario frente al Palacio Lumen
g_rect(cn, 35, 10, 49, 13, "t")
# suroeste: la sala de juegos sin techo (máquinas vacías y mesas de casino)
g_rect(cn, 2, 25, 22, 36, "a")
g_manchas(cn, r, 2, 25, 22, 36, "A", 0.35, "a")
for (x, y) in ((4, 27), (8, 27), (12, 27), (16, 27), (20, 27), (4, 34), (9, 31), (15, 33), (20, 31), (12, 35)):
    cn[y][x] = r.choice("xxX")
# charcos de luz, rejillas y basura por todas partes
for (x, y) in ((24, 12), (33, 18), (10, 20), (45, 21), (40, 30), (31, 35), (20, 8), (50, 26)):
    cn[y][x] = "l"
for (x, y) in ((3, 4), (52, 4), (33, 37), (53, 36), (3, 22), (52, 17)):
    cn[y][x] = r.choice("okb")
for (x, y) in ((31, 24), (52, 30), (2, 14)):
    cn[y][x] = "r"
guardar("ciudad_neon.txt", cn)


# ---------------------------------------------------------------------------
# EL BOSQUE CALCINADO (camino de Ciudad Neón a Valle Ceniza). Atlas "ceniza":
#   . ,  ceniza (, con brote)   _  sendero   h H  hierba quemada (criaturas)   b B  brasas (queman)
#   #  bosque cerrado   T  tronco   t  tocón   r  roca   y  arbusto seco   ~  arroyo   =  puente
#   p  pasto verde (rebrota)
# ---------------------------------------------------------------------------
r = random.Random(4404)
BW2, BH2 = 60, 30
bc = grilla(BW2, BH2, ".")
g_manchas(bc, r, 0, 0, BW2 - 1, BH2 - 1, ",", 0.04, ".")
g_rect(bc, 0, 0, BW2 - 1, 1, "#"); g_rect(bc, 0, BH2 - 2, BW2 - 1, BH2 - 1, "#")
g_rect(bc, 0, 0, 0, BH2 - 1, "#"); g_rect(bc, BW2 - 1, 0, BW2 - 1, BH2 - 1, "#")
# el arroyo (norte a sur) que solo se cruza por el puente
g_rect(bc, 30, 2, 31, BH2 - 3, "~")
# el sendero: entra por el oeste, baja, cruza el puente, sube y sale por el este
def sendero(m_, pts):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        g_rect(m_, min(x0, x1), min(y0, y1), max(x0, x1) + 1, max(y0, y1) + 1, "_")
sendero(bc, [(0, 13), (15, 13), (15, 20), (36, 20), (36, 9), (50, 9), (50, 13), (BW2 - 2, 13)])
g_rect(bc, 30, 20, 31, 21, "=")
# hierba quemada (criaturas) y brasas que todavía arden
for (cx, cy, rx, ry) in ((8, 6, 6, 3), (22, 9, 6, 3), (8, 22, 6, 3), (22, 25, 6, 2), (43, 4, 6, 2), (45, 24, 8, 3), (55, 20, 3, 4)):
    g_blob(bc, r, cx, cy, rx, ry, "h", ".,")
g_manchas(bc, r, 1, 2, BW2 - 2, BH2 - 3, "H", 0.35, "h")
for (cx, cy, rx, ry) in ((20, 16, 3, 1), (40, 15, 3, 2), (52, 4, 2, 1), (12, 17, 2, 1)):
    g_blob(bc, r, cx, cy, rx, ry, "b", ".,h")
g_manchas(bc, r, 1, 2, BW2 - 2, BH2 - 3, "B", 0.4, "b")
# rebrotes verdes alrededor de los brotes que busca Lucía
for (cx, cy) in ((6, 25), (41, 3), (56, 25)):
    g_blob(bc, r, cx, cy, 2, 1, "p", ".,hHbB")
# troncos, tocones, rocas y arbustos secos
for _ in range(70):
    x, y = r.randrange(1, BW2 - 1), r.randrange(2, BH2 - 2)
    if bc[y][x] in ".,":
        bc[y][x] = r.choice("TTttry")
guardar("bosque_calcinado.txt", bc)


# ---------------------------------------------------------------------------
# VALLE CENIZA (Ciudad 4). Atlas "ceniza" (misma leyenda que el bosque) y además:
#   u  huerto   m  piso de madera   f F  cerca (horizontal / vertical)   l  leña   w  barril de agua   k  canasto
# ---------------------------------------------------------------------------
r = random.Random(5505)
VW, VH = 56, 40
vc = grilla(VW, VH, ".")
g_manchas(vc, r, 0, 0, VW - 1, VH - 1, ",", 0.08, ".")
for (cx, cy, rx, ry) in ((14, 16, 6, 3), (40, 18, 6, 3), (12, 34, 6, 2), (44, 34, 6, 2), (33, 6, 4, 2)):
    g_blob(vc, r, cx, cy, rx, ry, "p", ".,")
g_rect(vc, 0, 0, VW - 1, 1, "#"); g_rect(vc, 0, VH - 2, VW - 1, VH - 1, "#")
g_rect(vc, 0, 0, 1, VH - 1, "#"); g_rect(vc, VW - 2, 0, VW - 1, VH - 1, "#")
# el camino principal (sur a norte) y los senderos a las cabañas
g_rect(vc, 26, 2, 27, VH - 1, "_")
g_rect(vc, 6, 20, 47, 21, "_")
g_rect(vc, 10, 28, 46, 28, "_")
g_rect(vc, 34, 10, 46, 11, "_"); g_rect(vc, 46, 8, 47, 11, "_")
g_rect(vc, 12, 11, 25, 11, "_")
g_rect(vc, 26, 0, 27, 1, "_")
# el arroyo cruza el valle (con su puente)
g_rect(vc, 2, 24, VW - 3, 25, "~")
g_rect(vc, 26, 24, 27, 25, "=")
g_rect(vc, 14, 24, 14, 25, "=")
# la plaza de la olla común (piso de tablas)
g_rect(vc, 20, 17, 25, 22, "m"); g_rect(vc, 28, 17, 31, 22, "m")
# el huerto de Lucía frente al invernadero
g_rect(vc, 5, 12, 18, 15, "u")
g_rect(vc, 4, 12, 4, 15, "F"); g_rect(vc, 19, 12, 19, 15, "F"); g_rect(vc, 4, 16, 19, 16, "f")
vc[16][11] = "_"; vc[16][12] = "_"
# el claro del monumento
g_blob(vc, r, 40, 13, 5, 3, "p", ".,")
# cosas de todos los días: leña, barriles de agua, canastos
for (x, y) in ((33, 31), (34, 31), (22, 35)):
    vc[y][x] = "l"
for (x, y) in ((19, 30), (8, 31), (43, 7), (24, 19)):
    vc[y][x] = "w"
for (x, y) in ((22, 22), (30, 17), (17, 31)):
    vc[y][x] = "k"
# borde este: la linde del bosque, con hierba alta (se oyen bestias)
g_blob(vc, r, 50, 17, 3, 4, "h", ".,p")
g_manchas(vc, r, 46, 12, 53, 22, "H", 0.35, "h")
for _ in range(34):
    x, y = r.randrange(2, VW - 2), r.randrange(2, VH - 2)
    if vc[y][x] in ".," and not (24 <= x <= 29):
        vc[y][x] = r.choice("Ttry")
guardar("valle_ceniza.txt", vc)
print("Mapas de las Ciudades 3 y 4 escritos")


# ---------------------------------------------------------------------------
# EL CAÑÓN HELADO (camino de Valle Ceniza a la Fortaleza de Hierro). Atlas "hierro":
#   . nieve   _ sendero pisado   i hielo   h nieve alta (criaturas)   # roca con nieve   R roca
#   P pino nevado   e escombro   k cajas   o barril   x alambre de púas
# Se entra por el sur (desde el valle) y se sube hacia el norte, hasta el portón de la Fortaleza.
# ---------------------------------------------------------------------------
r = random.Random(6606)
CW, CH = 44, 60
ch = grilla(CW, CH, ".")
# paredes del cañón: se angostan y se abren mientras sube
for y in range(CH):
    izq = 3 + int(3 * math.sin(y / 7.0)) + (2 if 20 < y < 34 else 0)
    der = CW - 4 - int(3 * math.cos(y / 6.0)) - (2 if 36 < y < 48 else 0)
    g_rect(ch, 0, y, izq, y, "#")
    g_rect(ch, der, y, CW - 1, y, "#")
    ch[y][izq] = "R" if y % 3 else "#"
g_rect(ch, 0, 0, CW - 1, 1, "#")
# el sendero: sube zigzagueando desde el sur (x 21-22) hasta el portón (x 21-22)
def sendero_c(pts):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        g_rect(ch, min(x0, x1), min(y0, y1), max(x0, x1) + 1, max(y0, y1) + 1, "_")
sendero_c([(21, CH - 1), (21, 50), (14, 50), (14, 38), (28, 38), (28, 26), (16, 26), (16, 16), (21, 16), (21, 2)])
# lagunas congeladas y nieve alta (aquí cazan los Lobos, las Aves y los Cazadores)
for (cx, cy, rx, ry) in ((29, 52, 5, 2), (8, 30, 3, 2), (33, 18, 4, 2)):
    g_blob(ch, r, cx, cy, rx, ry, "i", ".")
for (cx, cy, rx, ry) in ((10, 44, 5, 3), (33, 44, 5, 3), (22, 31, 5, 3), (10, 21, 4, 3), (31, 10, 5, 3), (10, 8, 4, 2)):
    g_blob(ch, r, cx, cy, rx, ry, "h", ".")
for _ in range(40):
    x, y = r.randrange(4, CW - 4), r.randrange(3, CH - 2)
    if ch[y][x] == ".":
        ch[y][x] = r.choice("PPPee")
# el puesto de control abandonado (campamento de Mateo) y cajas de la Organización
for (x, y) in ((25, 47), (26, 47), (5, 36), (36, 30)):
    ch[y][x] = r.choice("ko")
# frente al portón: patio de nieve pisada y alambre de púas
g_rect(ch, 12, 2, 31, 7, "_")
g_rect(ch, 6, 8, 18, 8, "x"); g_rect(ch, 25, 8, 37, 8, "x")
for y in range(2, 8):
    for x in range(4, 12):
        if ch[y][x] == ".":
            ch[y][x] = "x" if x == 11 else "."
    for x in range(32, CW - 4):
        if ch[y][x] == ".":
            ch[y][x] = "x" if x == 32 else "."
# Menos nieve vacía (dic 2026): bosquecitos de pinos y escombros donde no había nada.
# Usa su propio azar para no cambiar los otros mapas.
r_extra = random.Random(5150)
lejos_de = ((21.5, 57.5), (21.5, 6.5), (26.5, 4.4), (30, 48), (26.5, 49.4), (26.5, 33.4), (28.5, 32.5), (33.5, 15.4),
            (31, 52.4), (8, 40.4), (29.5, 44.5), (29.5, 39), (13, 8), (31, 8), (22, 3))
copia = [fila[:] for fila in ch]
for y in range(9, CH - 3):
    for x in range(4, CW - 4):
        if copia[y][x] != ".":
            continue
        if any(abs(x - ex) < 3.5 and abs(y - ey) < 3.5 for (ex, ey) in lejos_de):
            continue
        vacios = sum(1 for yy in range(y - 3, y + 4) for xx in range(x - 3, x + 4)
                     if 0 <= yy < CH and 0 <= xx < CW and copia[yy][xx] == ".")
        if vacios >= 46 and r_extra.random() < 0.22:
            ch[y][x] = r_extra.choice("PPPPe")
guardar("canon_helado.txt", ch)


# ---------------------------------------------------------------------------
# LA FORTALEZA DE HIERRO (Ciudad 5). Atlas "hierro" (misma leyenda) y además:
#   c , concreto (, con nieve)   - línea amarilla   r rejilla   = rieles   M muro (arriba)   W w muro (con ventana)
#   X alambre en el patio   b banco de trabajo   D puerta de acero   p q perreras (criaturas)
# Las construcciones grandes (taller, pabellón, comandancia, torres...) las pone construir_proyecto.gd.
# ---------------------------------------------------------------------------
r = random.Random(7707)
FW, FH = 60, 48
fo = grilla(FW, FH, "c")
g_manchas(fo, r, 0, 0, FW - 1, FH - 1, ",", 0.18, "c")
# muralla exterior
g_rect(fo, 0, 0, FW - 1, 0, "M"); g_rect(fo, 0, 1, FW - 1, 1, "W")
g_rect(fo, 0, 0, 1, FH - 1, "M"); g_rect(fo, FW - 2, 0, FW - 1, FH - 1, "M")
g_rect(fo, 0, FH - 2, FW - 1, FH - 2, "M"); g_rect(fo, 0, FH - 1, FW - 1, FH - 1, "W")
for x in range(3, FW - 3, 6):
    fo[1][x] = "w"
# entrada por el desagüe (sur)
g_rect(fo, 29, FH - 2, 30, FH - 1, "r")
# muro interior entre el patio de entrada y el patio de formación (con su portón abierto)
g_rect(fo, 2, 36, FW - 3, 36, "M"); g_rect(fo, 2, 37, FW - 3, 37, "W")
g_rect(fo, 27, 36, 32, 37, "-")
for x in range(4, FW - 4, 5):
    if fo[37][x] == "W":
        fo[37][x] = "w"
# patio de entrada (sur): rieles del camión de suministros y cajas
g_rect(fo, 26, 38, 26, FH - 3, "="); g_rect(fo, 33, 38, 33, FH - 3, "=")
for (x, y) in ((4, 40), (5, 40), (4, 41), (20, 44), (40, 39), (41, 39), (54, 41)):
    fo[y][x] = r.choice("koo")
g_rect(fo, 2, 38, 2, FH - 3, "c")
# patio de formación (centro): líneas amarillas donde forman los presos
g_rect(fo, 20, 14, 39, 34, "c")
for y in (18, 24, 30):
    g_rect(fo, 22, y, 37, y, "-")
fo[34][29] = "r"; fo[14][21] = "r"; fo[14][38] = "r"
# taller (oeste): bancos de trabajo
for y in (29, 32):
    for x in range(4, 18, 4):
        fo[y][x] = "b"; fo[y][x + 1] = "b"
g_rect(fo, 2, 17, 19, 17, "X")
# pabellón de celdas y enfermería (este)
g_rect(fo, 40, 17, FW - 3, 17, "X")
# perreras de Valera (noroeste): aquí sus bestias andan sueltas
g_rect(fo, 2, 2, 15, 12, "p")
g_manchas(fo, r, 2, 2, 15, 12, "q", 0.2, "p")
g_rect(fo, 16, 2, 16, 12, "X"); fo[7][16] = "p"; fo[8][16] = "p"
g_rect(fo, 2, 13, 16, 13, "X")
# frente a la comandancia (norte-centro) y el ascensor de carga (noreste)
g_rect(fo, 24, 2, 35, 13, "c")
g_rect(fo, 44, 2, 57, 13, "c")
g_rect(fo, 50, 3, 51, 12, "=")
for (x, y) in ((40, 4), (41, 4), (19, 6), (37, 9), (56, 14), (3, 15)):
    fo[y][x] = r.choice("ko")
guardar("fortaleza_hierro.txt", fo)
print("Mapas de la Ciudad 5 escritos")


# ---------------------------------------------------------------------------
# CÚSPIDE (Ciudad 6). Atlas "marmol":
#   . mármol   , mármol con oro   = camino de oro   g césped   f F flores   S seto   ~ agua   o borde de fuente
#   N nubes (el borde de la meseta)   | barandal de cristal   E escalinata   s plataforma de servicio
#   M W muro blanco   t tierra   v jardín salvaje de Eve (criaturas)   b banco   l farol   B arbusto en bola
# Las construcciones grandes (la Aguja, la fuente, las villas, el invernadero...) las pone construir_proyecto.gd.
# ---------------------------------------------------------------------------
r = random.Random(8808)
KW, KH = 56, 46
cu = grilla(KW, KH, "g")
# nubes alrededor y el barandal de cristal al borde
g_rect(cu, 0, 0, KW - 1, 1, "N"); g_rect(cu, 0, KH - 2, KW - 1, KH - 1, "N")
g_rect(cu, 0, 0, 1, KH - 1, "N"); g_rect(cu, KW - 2, 0, KW - 1, KH - 1, "N")
g_rect(cu, 2, 2, KW - 3, 2, "|"); g_rect(cu, 2, KH - 3, KW - 3, KH - 3, "|")
g_rect(cu, 2, 2, 2, KH - 3, "|"); g_rect(cu, KW - 3, 2, KW - 3, KH - 3, "|")
# la Aguja del Alba (norte): explanada de mármol y la escalinata
g_rect(cu, 3, 3, KW - 4, 11, "g")
g_rect(cu, 19, 3, 36, 11, ".")
g_rect(cu, 22, 12, 33, 13, "E")
g_rect(cu, 18, 14, 37, 15, ".")
# avenida de oro desde el ascensor (sur) hasta la Aguja, con la plaza de la fuente al medio
g_rect(cu, 26, 16, 29, 41, "."); g_rect(cu, 27, 16, 28, 41, "=")
g_rect(cu, 18, 19, 37, 31, ".")
for y in (19, 31):
    g_rect(cu, 18, y, 37, y, ",")
g_rect(cu, 18, 19, 18, 31, ","); g_rect(cu, 37, 19, 37, 31, ",")
g_rect(cu, 18, 25, 37, 25, "=")
# la fuente (se dibuja encima; aquí el agua que la rodea, que no se puede pisar)
g_rect(cu, 25, 23, 30, 27, "o"); g_rect(cu, 26, 24, 29, 26, "~")
# plataforma de servicio del ascensor de carga (sur)
g_rect(cu, 24, 38, 31, KH - 4, "s")
g_rect(cu, 26, 38, 29, 38, ".")
# calles hacia las villas (oeste) y hacia el jardín (este)
g_rect(cu, 4, 25, 17, 26, "."); g_rect(cu, 38, 25, 51, 26, ".")
g_rect(cu, 11, 8, 12, 37, ".")
g_rect(cu, 4, 36, 23, 37, ".")
# setos que encierran los jardines perfectos y canteros de flores
for (x0, y0, x1, y1) in ((4, 4, 17, 4), (4, 17, 9, 17), (14, 17, 17, 17), (38, 4, 51, 4), (38, 17, 51, 17)):
    g_rect(cu, x0, y0, x1, y1, "S")
for (x0, y0, x1, y1, ch) in ((14, 20, 16, 23, "f"), (14, 28, 16, 31, "F"), (39, 20, 41, 23, "F"), (32, 33, 35, 35, "f"),
                              (20, 33, 23, 35, "F"), (40, 8, 47, 10, "f")):
    g_rect(cu, x0, y0, x1, y1, ch)
for (x, y) in ((19, 20), (36, 20), (19, 30), (36, 30), (24, 16), (31, 16), (25, 37), (30, 37)):
    cu[y][x] = "l"
for (x, y) in ((21, 21), (34, 21), (21, 29), (34, 29)):
    cu[y][x] = "b"
for (x, y) in ((5, 19), (5, 31), (17, 34), (38, 14), (51, 14), (20, 14), (35, 14)):
    cu[y][x] = "B"
# el jardín de Eve (sureste): lo único que crece como quiere. Un seto lo separa, con una entrada.
g_rect(cu, 37, 27, 37, KH - 4, "S"); cu[33][37] = "."; cu[34][37] = "."
g_rect(cu, 38, 27, KW - 4, KH - 4, "v")
g_blob(cu, r, 45, 37, 5, 3, "t", sobre="v")
g_rect(cu, 38, 33, 41, 34, ".")
# el mirador del noreste: grietas viejas donde (más adelante) anidan bestias raras
g_rect(cu, 40, 5, 51, 7, "v")
# Menos césped vacío (dic 2026): la piscina privada de los Alba, canteros y arbustos podados
g_rect(cu, 42, 18, 51, 24, "."); g_rect(cu, 43, 19, 50, 23, "o"); g_rect(cu, 44, 20, 49, 22, "~")
for (x, y) in ((42, 18), (51, 18), (42, 24), (51, 24)):
    cu[y][x] = "l"
cu[24][46] = "b"; cu[24][47] = "b"
for (x0, y0, x1, y1, ch) in ((40, 12, 43, 13, "F"), (46, 12, 49, 13, "f"), (14, 6, 16, 8, "f"), (4, 14, 8, 15, "F"),
                              (4, 28, 8, 29, "f"), (6, 39, 9, 40, "F"), (33, 39, 35, 41, "F")):
    g_rect(cu, x0, y0, x1, y1, ch)
for (x, y) in ((40, 15), (43, 15), (46, 15), (49, 15), (14, 11), (16, 13), (14, 15), (11, 41), (21, 39), (39, 19)):
    cu[y][x] = "B"
# estanque de los nenúfares (suroeste)
g_rect(cu, 13, 39, 19, 42, "o"); g_rect(cu, 14, 40, 18, 41, "~")
guardar("cuspide.txt", cu)

# ---------------------------------------------------------------------------
# LA AGUJA DEL ALBA por dentro: la sala del trono. Atlas "marmol":
#   M W muro blanco   V vitral   _ mármol negro   a alfombra roja (A con borde de oro)   C columna
# ---------------------------------------------------------------------------
AW, AH = 30, 24
ag = grilla(AW, AH, "_")
g_rect(ag, 0, 0, AW - 1, 0, "M"); g_rect(ag, 0, 1, AW - 1, 2, "W")
g_rect(ag, 0, 0, 1, AH - 1, "M"); g_rect(ag, AW - 2, 0, AW - 1, AH - 1, "M")
g_rect(ag, 0, AH - 1, AW - 1, AH - 1, "M")
for x in range(4, AW - 4, 4):
    if not 10 <= x <= 19:
        ag[1][x] = "V"
g_rect(ag, 13, 6, 16, AH - 1, "a"); g_rect(ag, 13, 6, 13, AH - 1, "A"); g_rect(ag, 16, 6, 16, AH - 1, "A")
for x in (6, 10, 19, 23):
    for y in (6, 10, 14, 18):
        ag[y][x] = "C"
g_rect(ag, 14, AH - 1, 15, AH - 1, "a")
# Menos sala vacía (dic 2026): muros más cerca y faroles junto a la alfombra
g_rect(ag, 2, 3, 4, AH - 2, "M"); g_rect(ag, AW - 5, 3, AW - 3, AH - 2, "M")
for y in (8, 20):   # (en las filas 12-17 caen los escombros después de la pelea)
    ag[y][11] = "l"; ag[y][18] = "l"
guardar("aguja_del_alba.txt", ag)
print("Mapas de la Ciudad 6 escritos")
