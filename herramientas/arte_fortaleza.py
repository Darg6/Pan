"""
Arte de la Ciudad 5: FORTALEZA DE HIERRO (Comandante Valera, La Ejecutora) y el camino para llegar
(el Cañón Helado). Lo llama herramientas/generar_pixel_art.py (no hace falta correrlo solo).

  - atlas nuevo "hierro" (nieve, hielo, roca del cañón, concreto del patio, muros de la prisión,
    alambre de púas, bancos de trabajo...)
  - construcciones (torres de francotiradores, el portón mecanizado, el taller, el pabellón de celdas,
    la enfermería, la comandancia de Valera, el ascensor de carga, perreras, altavoces...)
  - trabajadores, soldados, Valera (mapa y combate), bandidos y los presos que ayudan a Pan
  - criatura nueva: Oráculo de Hueso
  - iconos (bobina de cobre, Inhibidor de Señal, Pase de la Ejecutora) y fondos "canon" y "fortaleza"
"""
import math
import random

from PIL import Image, ImageDraw

from generar_pixel_art import *   # noqa: F401,F403
import generar_pixel_art as g
import arte_bastion as ab
from arte_sumidero import ilum, terminar, suelo_propio, W, H
from arte_neon import escribir, ancho, retrato_simple

NIEVE = [c("d8e0ea"), c("c4ceda"), c("e8eef4"), c("aab6c6"), c("f4f8fc")]
HIELO = [c("9cc4dc"), c("84b0cc"), c("c0e0f0"), c("6a94b0")]
ROCA = [c("4a5260"), c("3a4250"), c("5a6474"), c("2a303c"), c("6e7888")]
CONCRETO = [c("6a7078"), c("5a6068"), c("7a8088"), c("4a5058")]
MURO = [c("3e4650"), c("2e3640"), c("4e5866"), c("22282e")]
ACERO = [c("5a6470"), c("46505c"), c("7a8694"), c("2e3640"), c("9aa6b4")]
ROJO_ORG = c("8c1a1a"); DORADO = c("e6c34a")
FOCO = c("fff6c8")


# ---------------------------------------------------------------------------
# TILES (atlas propio: arte/tiles/hierro.png)
# ---------------------------------------------------------------------------
def t_nieve(rng, v):
    t = nuevo(T, T, NIEVE[0])
    ruido(t, (0, 0, T, T), [NIEVE[1], NIEVE[2]], 0.22, rng)
    d = ImageDraw.Draw(t)
    if v == 1:
        x, y = rng.randrange(2, 12), rng.randrange(2, 12)
        d.line((x, y, x + 3, y), NIEVE[3])                                   # surco de viento
        d.point((x + 1, y - 1), NIEVE[4])
    if v == 2:
        for _ in range(2):
            d.point((rng.randrange(T), rng.randrange(T)), ROCA[2])           # piedritas
    return t

def t_sendero(rng, v):
    """Nieve pisada: huellas de botas y de ruedas."""
    t = nuevo(T, T, c("b4bccb"))
    ruido(t, (0, 0, T, T), [c("a4aebe"), c("c4ccd8")], 0.25, rng)
    d = ImageDraw.Draw(t)
    for y in range(1, T, 5):
        x = rng.randrange(2, 12)
        d.rectangle((x, y, x + 1, y + 2), c("8e98aa"))
    if v == 1:
        d.line((3, 0, 3, 15), c("98a2b4")); d.line((12, 0, 12, 15), c("98a2b4"))   # marcas de ruedas
    return t

def t_hielo(rng):
    t = nuevo(T, T, HIELO[0])
    ruido(t, (0, 0, T, T), [HIELO[1], HIELO[2]], 0.15, rng)
    d = ImageDraw.Draw(t)
    d.line((2, 12, 9, 5), HIELO[2]); d.line((9, 5, 13, 3), c("e8f6ff"))          # brillo
    d.line((5, 14, 8, 11), HIELO[3])                                            # grieta
    return t

def t_nieve_alta(rng, v):
    """Nieve profunda con matas congeladas: aquí salen criaturas."""
    t = t_nieve(rng, 0)
    d = ImageDraw.Draw(t)
    for _ in range(9 + v * 3):
        x, y = rng.randrange(T), rng.randrange(5, T + 2)
        alto = rng.randint(3, 7)
        d.line((x, y, x + rng.choice((-1, 0, 1)), y - alto), rng.choice([c("7a8698"), c("5a6678"), c("9aa6b8")]))
        d.point((x, y - alto), NIEVE[4])
    return t

def t_roca(rng, top=False):
    t = nuevo(T, T, ROCA[1] if not top else ROCA[0])
    ruido(t, (0, 0, T, T), [ROCA[0], ROCA[3], ROCA[2]], 0.3, rng)
    d = ImageDraw.Draw(t)
    if top:
        d.rectangle((0, 0, 15, 4), NIEVE[1]); d.line((0, 5, 15, 5), NIEVE[3])     # nieve encima
        for x in range(0, T, 4):
            d.point((x + rng.randrange(3), 6), NIEVE[3])
    else:
        d.line((rng.randrange(2, 6), 0, rng.randrange(2, 6), 15), ROCA[3])
        d.line((rng.randrange(9, 14), 0, rng.randrange(9, 14), 15), ROCA[4])
    return t

def t_concreto(rng, v):
    t = nuevo(T, T, CONCRETO[0])
    ruido(t, (0, 0, T, T), [CONCRETO[1], CONCRETO[2]], 0.18, rng)
    d = ImageDraw.Draw(t)
    d.line((0, 15, 15, 15), CONCRETO[3]); d.line((15, 0, 15, 15), CONCRETO[3])  # juntas de las losas
    if v == 1:
        x, y = rng.randrange(1, 10), rng.randrange(1, 10)
        d.rectangle((x, y, x + 4, y + 2), NIEVE[1])
        for _ in range(4):
            d.point((rng.randrange(T), rng.randrange(T)), NIEVE[0])               # nieve sucia
    return t

def t_linea(rng):
    t = t_concreto(rng, 0)
    d = ImageDraw.Draw(t)
    d.rectangle((0, 6, 15, 9), c("d8b02a")); d.line((0, 6, 15, 6), c("f0d04a"))
    for x in range(0, T, 4):
        d.point((x + 1, 8), c("8a7020"))
    return t

def t_rejilla(rng):
    t = t_concreto(rng, 0)
    d = ImageDraw.Draw(t)
    d.rectangle((2, 2, 13, 13), ACERO[3])
    for x in range(3, 13, 2):
        d.line((x, 3, x, 12), ACERO[1])
    d.rectangle((2, 2, 13, 13), outline=ACERO[2])
    return t

def t_muro(rng, top=False, ventana=False):
    t = nuevo(T, T, MURO[0])
    d = ImageDraw.Draw(t)
    if top:
        d.rectangle((0, 0, 15, 15), MURO[1]); d.rectangle((0, 0, 15, 3), NIEVE[1])
        d.line((0, 4, 15, 4), NIEVE[3])
        for x in (2, 7, 12):
            d.point((x, 9), MURO[3])
        return t
    for y in range(0, T, 4):                                                    # bloques de concreto
        off = 0 if (y // 4) % 2 == 0 else 4
        d.line((0, y, 15, y), MURO[3])
        for x in range(off, T, 8):
            d.line((x, y, x, y + 3), MURO[3])
    ruido(t, (0, 0, T, T), [MURO[2]], 0.05, rng)
    if ventana:
        d.rectangle((4, 3, 11, 11), c("10141a"))
        for x in (5, 7, 9, 11):
            d.line((x, 3, x, 11), ACERO[2])                                      # barrotes
        d.point((6, 6), c("ffd27a"))
    d.line((0, 15, 15, 15), c("1a1e24"))
    return t

def t_objeto_h(rng, dibujar, fondo=None):
    base = fondo if fondo is not None else t_nieve(rng, 0)
    capa = nuevo(T, T)
    dibujar(ImageDraw.Draw(capa))
    sombrear(capa); contorno(capa)
    base.alpha_composite(capa)
    return base

def dib_alambre(d):
    d.line((0, 6, 15, 6), ACERO[2]); d.line((0, 10, 15, 10), ACERO[2])
    for x in range(1, T, 4):
        d.line((x, 4, x + 2, 8), ACERO[4]); d.line((x + 2, 4, x, 8), ACERO[4])
        d.line((x + 1, 8, x + 3, 12), ACERO[4]); d.line((x + 3, 8, x + 1, 12), ACERO[4])
    d.rectangle((7, 2, 8, 15), ACERO[3])                                       # poste

def dib_cajas(d):
    d.rectangle((1, 4, 14, 14), c("4e5a3a")); d.rectangle((1, 4, 14, 6), c("5e6a48"))
    d.line((1, 9, 14, 9), c("3a4428")); d.rectangle((5, 10, 10, 12), c("d8b02a"))
    d.rectangle((2, 1, 9, 4), NIEVE[1])

def dib_barril(d):
    d.rectangle((3, 2, 12, 14), ACERO[1]); d.line((3, 5, 12, 5), ACERO[3]); d.line((3, 11, 12, 11), ACERO[3])
    d.rectangle((3, 1, 12, 2), NIEVE[2]); d.rectangle((6, 7, 9, 9), ROJO_ORG)

def dib_pino(d):
    d.rectangle((7, 11, 8, 15), c("4a3a2a"))
    d.polygon([(8, 0), (14, 11), (1, 11)], c("2a4a3e"))
    d.polygon([(8, 0), (12, 7), (4, 7)], c("3a5a4c"))
    d.line((4, 7, 8, 4), NIEVE[2]); d.line((2, 11, 7, 8), NIEVE[2]); d.line((9, 9, 13, 11), NIEVE[1])

def dib_escombro(d):
    d.polygon([(1, 14), (4, 6), (9, 8), (14, 14)], CONCRETO[1]); d.line((4, 6, 9, 8), CONCRETO[2])
    d.line((6, 4, 10, 14), ACERO[2])                                            # varilla
    d.rectangle((3, 5, 8, 6), NIEVE[2])

def dib_banco(d):
    d.rectangle((0, 5, 15, 9), c("5a4a3a")); d.line((0, 5, 15, 5), c("7a6a54"))
    d.rectangle((1, 10, 2, 15), ACERO[3]); d.rectangle((13, 10, 14, 15), ACERO[3])
    d.rectangle((3, 2, 6, 5), ACERO[2]); d.point((4, 3), ROJO_ORG)             # piezas de collares
    d.rectangle((9, 3, 12, 5), ACERO[1]); d.point((10, 3), c("7aff9a"))

def dib_puerta(d):
    d.rectangle((0, 0, 15, 15), ACERO[1]); d.rectangle((1, 1, 14, 14), ACERO[0])
    for y in (4, 8, 12):
        d.line((1, y, 14, y), ACERO[3])
    d.rectangle((11, 7, 13, 9), c("d8b02a")); d.point((12, 8), ROJO_ORG)

def dib_hueso(d):
    d.line((3, 11, 12, 6), c("e8e0cc")); d.ellipse((1, 9, 4, 12), c("e8e0cc")); d.ellipse((11, 4, 14, 7), c("e8e0cc"))

def tiles_hierro(rng):
    perrera = t_concreto(rng, 1)
    dp = ImageDraw.Draw(perrera)
    for _ in range(6):
        dp.point((rng.randrange(T), rng.randrange(T)), c("8a7a60"))
    perrera2 = t_objeto_h(rng, dib_hueso, t_concreto(rng, 1))
    rieles = t_concreto(rng, 0)
    dr = ImageDraw.Draw(rieles)
    for x in (3, 12):
        dr.line((x, 0, x, 15), ACERO[2]); dr.line((x + 1, 0, x + 1, 15), ACERO[3])
    for y in (2, 7, 12):
        dr.rectangle((1, y, 14, y + 1), c("4a3a2a"))
    return [
        ("nieve_1", t_nieve(rng, 0), False), ("nieve_2", t_nieve(rng, 1), False), ("nieve_3", t_nieve(rng, 2), False),
        ("sendero_1", t_sendero(rng, 0), False), ("sendero_2", t_sendero(rng, 1), False), ("hielo", t_hielo(rng), False),
        ("nieve_alta_1", t_nieve_alta(rng, 0), False), ("nieve_alta_2", t_nieve_alta(rng, 1), False),
        ("roca", t_roca(rng), True), ("roca_top", t_roca(rng, True), True),
        ("concreto_1", t_concreto(rng, 0), False), ("concreto_2", t_concreto(rng, 1), False),
        ("linea", t_linea(rng), False), ("rejilla", t_rejilla(rng), False), ("rieles", rieles, False),
        ("muro_top", t_muro(rng, True), True), ("muro", t_muro(rng), True), ("muro_ventana", t_muro(rng, ventana=True), True),
        ("alambre", t_objeto_h(rng, dib_alambre), True), ("alambre_patio", t_objeto_h(rng, dib_alambre, t_concreto(rng, 0)), True),
        ("cajas", t_objeto_h(rng, dib_cajas, t_concreto(rng, 0)), True), ("barril", t_objeto_h(rng, dib_barril), True),
        ("pino", t_objeto_h(rng, dib_pino), True), ("escombro", t_objeto_h(rng, dib_escombro), True),
        ("banco", t_objeto_h(rng, dib_banco, t_concreto(rng, 0)), True), ("puerta", t_objeto_h(rng, dib_puerta, t_concreto(rng, 0)), True),
        ("perrera_1", perrera, False), ("perrera_2", perrera2, False),
    ]


# ---------------------------------------------------------------------------
# CONSTRUCCIONES (arte/decorados/*.png). La base es el suelo.
# ---------------------------------------------------------------------------
def bloques(d, x0, y0, x1, y1, rng, cols=MURO, alto=4, largo=8):
    d.rectangle((x0, y0, x1, y1), cols[0])
    for y in range(y0, y1 + 1, alto):
        off = 0 if ((y - y0) // alto) % 2 == 0 else largo // 2
        d.line((x0, y, x1, y), cols[3])
        for x in range(x0 + off, x1, largo):
            d.line((x, y, x, min(y + alto - 1, y1)), cols[3])
        if rng.random() < 0.4:
            d.point((rng.randrange(x0, x1), y + 2), cols[2])

def nieve_techo(d, x0, y, x1, rng):
    d.rectangle((x0, y, x1, y + 3), NIEVE[1]); d.line((x0, y, x1, y), NIEVE[4])
    for x in range(x0, x1, 3):
        if rng.random() < 0.5:
            d.line((x, y + 4, x, y + 4 + rng.randint(0, 2)), NIEVE[3])        # carámbanos

def torre_vigia(encendida=True):
    """Torre de francotirador: patas de acero, garita con un foco y el cañón de un rifle."""
    rng = random.Random(501)
    img = nuevo(40, 88); d = ImageDraw.Draw(img)
    for x0, x1 in ((6, 12), (28, 34)):
        d.polygon([(x0, 87), (x0 + 4, 30), (x0 + 6, 30), (x1, 87)], ACERO[1])
    for y in range(40, 86, 12):
        d.line((10, y, 30, y + 10), ACERO[3]); d.line((30, y, 10, y + 10), ACERO[3])
    d.rectangle((2, 14, 37, 32), MURO[1]); d.rectangle((4, 18, 35, 26), c("10141a"))
    d.line((4, 22, 35, 22), ACERO[2])
    d.polygon([(0, 14), (20, 2), (39, 14)], ACERO[3]); nieve_techo(d, 2, 10, 37, rng)
    d.line((30, 20, 39, 18), ACERO[3])                                                    # rifle
    d.point((12, 21), ROJO_ORG); d.point((13, 21), c("ff4a4a"))                           # mira láser
    d.ellipse((14, 26, 24, 34), ACERO[0]); d.ellipse((16, 28, 22, 32), FOCO if encendida else c("4a4a40"))   # foco
    return terminar(img, 1.12, 0.75)

def porton_hierro(abierto=False):
    """Portón mecanizado de la Fortaleza (96x64): dos hojas de acero con remaches y una luz roja."""
    rng = random.Random(502)
    img = nuevo(112, 64); d = ImageDraw.Draw(img)
    for x0 in (0, 96):                                                                    # pilares
        bloques(d, x0, 4, x0 + 15, 63, rng)
        nieve_techo(d, x0, 0, x0 + 15, rng)
        d.ellipse((x0 + 4, 10, x0 + 11, 17), ROJO_ORG if not abierto else c("2a8a3a"))
        d.point((x0 + 7, 12), c("ff8a8a") if not abierto else c("8aff9a"))
    d.rectangle((16, 4, 95, 10), ACERO[3]); d.rectangle((16, 4, 95, 5), NIEVE[1])         # dintel
    escribir(d, 34, 6, "FORTALEZA", DORADO)
    if abierto:
        d.rectangle((16, 11, 95, 63), c("161a20"))
        d.rectangle((16, 11, 22, 63), ACERO[1]); d.rectangle((89, 11, 95, 63), ACERO[1])
    else:
        for x0 in (16, 56):
            d.rectangle((x0, 11, x0 + 39, 63), ACERO[1])
            for y in range(16, 63, 10):
                d.line((x0, y, x0 + 39, y), ACERO[3])
                for x in range(x0 + 3, x0 + 39, 6):
                    d.point((x, y + 2), ACERO[4])
        d.line((55, 11, 55, 63), c("12161c")); d.line((56, 11, 56, 63), ACERO[2])
        d.rectangle((44, 32, 67, 40), d_amarillo := c("d8b02a"))
        for x in range(44, 68, 4):
            d.line((x, 32, x + 3, 40), c("22282e"))
        _ = d_amarillo
    return terminar(img, 1.1, 0.78)

def edificio(seed, ancho_, alto_, techo_alto=10, ventanas=(), puerta=None, letrero=None, chimenea=None, extra=None):
    rng = random.Random(seed)
    img = nuevo(ancho_, alto_); d = ImageDraw.Draw(img)
    bloques(d, 0, techo_alto, ancho_ - 1, alto_ - 1, rng)
    d.rectangle((0, 0, ancho_ - 1, techo_alto), MURO[1]); nieve_techo(d, 0, 0, ancho_ - 1, rng)
    d.line((0, techo_alto, ancho_ - 1, techo_alto), MURO[3])
    for (x, y) in ventanas:
        d.rectangle((x, y, x + 9, y + 8), c("10141a"))
        for k in (1, 4, 7, 9):
            d.line((x + k, y, x + k, y + 8), ACERO[2])
        d.point((x + 3, y + 4), c("ffd27a"))
    if puerta is not None:
        px, ancho_p = puerta
        d.rectangle((px, alto_ - 18, px + ancho_p, alto_ - 1), ACERO[1])
        d.rectangle((px + 1, alto_ - 17, px + ancho_p - 1, alto_ - 1), ACERO[0])
        d.line((px + ancho_p // 2, alto_ - 17, px + ancho_p // 2, alto_ - 1), ACERO[3])
        d.rectangle((px, alto_ - 20, px + ancho_p, alto_ - 19), c("d8b02a"))
    if letrero:
        x, y, texto, col = letrero
        d.rectangle((x - 2, y - 2, x + ancho(texto) + 1, y + 6), c("12161c"))
        escribir(d, x, y, texto, col)
    if chimenea:
        cx = chimenea
        d.rectangle((cx, -0, cx + 6, techo_alto + 2), ACERO[3]); d.line((cx, 0, cx + 6, 0), ACERO[2])
    if extra:
        extra(d, rng)
    return terminar(img, 1.1, 0.78)

def taller():
    def extra(d, rng):
        d.rectangle((70, 34, 104, 50), c("2a2018")); d.rectangle((72, 36, 102, 50), c("ff8a3a"))   # horno encendido
        for x in range(74, 102, 6):
            d.line((x, 36, x + 3, 50), c("ffb05a"))
        d.line((6, 54, 40, 54), ACERO[2])
    return edificio(511, 112, 64, 12, ventanas=((8, 26), (24, 26), (40, 26)), puerta=(48, 16),
                    letrero=(12, 16, "TALLER 3", c("d8b02a")), chimenea=92, extra=extra)

def pabellon():
    return edificio(512, 104, 60, 10, ventanas=((6, 22), (22, 22), (38, 22), (62, 22), (78, 22), (94 - 4, 36)), puerta=(46, 14),
                    letrero=(26, 14, "PABELLON C", c("c8c0b0")))

def enfermeria():
    def extra(d, rng):
        d.rectangle((50, 18, 58, 26), c("e8e4dc")); d.rectangle((53, 19, 55, 25), ROJO_ORG); d.rectangle((51, 21, 57, 23), ROJO_ORG)
    return edificio(513, 72, 48, 8, ventanas=((6, 18),), puerta=(28, 14), extra=extra)

def comandancia():
    """La torre de mando de Valera: concreto negro, franjas rojas, un balcón y antenas."""
    rng = random.Random(514)
    img = nuevo(104, 112); d = ImageDraw.Draw(img)
    bloques(d, 8, 30, 95, 111, rng, [c("2a3038"), c("1e242a"), c("3a424c"), c("12161a")])
    d.rectangle((20, 8, 83, 30), c("22282e")); nieve_techo(d, 20, 4, 83, rng)
    d.rectangle((26, 14, 77, 24), c("0c1014")); d.line((26, 19, 77, 19), c("8aa0b0"))   # ventanal de mando
    for x in range(30, 77, 8):
        d.point((x, 17), c("ff4a4a"))
    d.line((40, 0, 40, 8), ACERO[2]); d.line((64, 0, 62, 8), ACERO[2]); d.point((40, 0), c("ff4a4a"))
    for x in (8, 94):
        d.rectangle((x - 1, 30, x + 1, 111), ROJO_ORG)                               # franjas rojas
    d.rectangle((30, 44, 73, 48), ACERO[1]); d.line((30, 48, 73, 48), ACERO[3])        # balcón
    for x in range(30, 74, 4):
        d.line((x, 48, x, 54), ACERO[3])
    d.ellipse((44, 58, 60, 74), ROJO_ORG); d.ellipse((48, 62, 56, 70), DORADO)        # emblema del Benefactor
    for k in range(8):
        a = k * math.pi / 4
        d.line((52, 66, 52 + int(math.cos(a) * 9), 66 + int(math.sin(a) * 9)), DORADO)
    d.rectangle((40, 90, 63, 111), ACERO[1]); d.rectangle((42, 92, 61, 111), ACERO[0])
    d.line((51, 92, 51, 111), ACERO[3])
    d.rectangle((40, 86, 63, 88), c("d8b02a"))
    return terminar(img, 1.1, 0.78)

def ascensor(abierto=False):
    """Ascensor de carga hacia Cúspide: torre de acero con cables que se pierden en las nubes."""
    rng = random.Random(515)
    img = nuevo(64, 104); d = ImageDraw.Draw(img)
    for x in (4, 58):
        d.rectangle((x, 0, x + 3, 103), ACERO[1]); d.line((x, 0, x, 103), ACERO[2])
    for y in range(4, 70, 10):
        d.line((7, y, 58, y + 8), ACERO[3]); d.line((58, y, 7, y + 8), ACERO[3])
    d.line((30, 0, 30, 60), c("1a1e24")); d.line((34, 0, 34, 60), c("1a1e24"))        # cables
    d.rectangle((8, 62, 56, 103), ACERO[0]); d.rectangle((8, 62, 56, 66), ACERO[3])    # cabina
    nieve_techo(d, 8, 58, 56, rng)
    if abierto:
        d.rectangle((14, 70, 50, 103), c("e8f0ff")); d.rectangle((16, 72, 48, 103), c("b8d4f0"))   # luz del cielo limpio
    else:
        d.rectangle((14, 70, 50, 103), ACERO[1])
        for x in range(14, 51, 4):
            d.line((x, 70, x, 103), ACERO[3])                                           # reja cerrada
        d.rectangle((26, 82, 38, 90), c("d8b02a")); d.point((32, 86), ROJO_ORG)
    escribir(d, 18, 92 if abierto else 94, "", DORADO)
    return terminar(img, 1.1, 0.78)

def altavoz():
    img = nuevo(14, 44); d = ImageDraw.Draw(img)
    d.rectangle((6, 8, 7, 43), ACERO[3])
    d.polygon([(0, 2), (7, 6), (7, 10), (0, 14)], ACERO[1]); d.polygon([(13, 2), (7, 6), (7, 10), (13, 14)], ACERO[1])
    d.rectangle((5, 4, 8, 12), ACERO[2]); d.point((6, 3), c("ff4a4a"))
    d.line((0, 2, 13, 2), NIEVE[2])
    return terminar(img, 1.1, 0.78)

def garita():
    rng = random.Random(516)
    img = nuevo(40, 44); d = ImageDraw.Draw(img)
    bloques(d, 2, 14, 37, 43, rng)
    d.rectangle((0, 6, 39, 14), ACERO[3]); nieve_techo(d, 0, 4, 39, rng)
    d.rectangle((8, 20, 31, 30), c("10141a")); d.line((8, 25, 31, 25), ACERO[2])
    d.point((14, 23), c("ffd27a"))
    d.rectangle((16, 32, 23, 43), ACERO[1])
    return terminar(img, 1.1, 0.78)

def camion():
    """Camión de suministros de la Organización (con la lona y la nieve encima)."""
    img = nuevo(72, 40); d = ImageDraw.Draw(img)
    d.rectangle((2, 8, 50, 32), c("3e4a34")); d.rectangle((2, 8, 50, 11), c("4e5a42"))   # lona
    for x in range(8, 50, 10):
        d.line((x, 11, x, 32), c("2e3826"))
    d.rectangle((2, 5, 50, 8), NIEVE[1])
    d.rectangle((52, 16, 70, 32), c("2e3640")); d.rectangle((56, 18, 68, 25), c("8aa0b0"))   # cabina
    d.rectangle((52, 13, 70, 16), NIEVE[2])
    for x in (12, 40, 62):
        d.ellipse((x - 6, 28, x + 6, 39), c("1a1a1e")); d.ellipse((x - 2, 32, x + 2, 36), ACERO[2])
    d.ellipse((20, 16, 30, 26), ROJO_ORG); d.point((25, 21), DORADO)
    return terminar(img, 1.1, 0.78)

def perrera():
    """Jaulas donde Valera guarda sus bestias (Cazadores, Aves, Enjambres...)."""
    img = nuevo(72, 40); d = ImageDraw.Draw(img)
    d.rectangle((0, 6, 71, 39), c("12161c"))
    for x in range(0, 72, 4):
        d.line((x, 6, x, 39), ACERO[2])
    d.rectangle((0, 2, 71, 6), ACERO[3]); d.rectangle((0, 0, 71, 2), NIEVE[1])
    for (x, y) in ((10, 28), (36, 24), (58, 30)):
        d.point((x, y), c("ff4a4a")); d.point((x + 3, y), c("ff4a4a"))                   # ojos en la oscuridad
    d.line((24, 6, 24, 39), ACERO[1]); d.line((48, 6, 48, 39), ACERO[1])
    return terminar(img, 1.1, 0.78)

def ducto():
    """El ducto de la lavandería donde se esconde Remy, el contrabandista."""
    img = nuevo(36, 36); d = ImageDraw.Draw(img)
    d.rectangle((2, 4, 33, 35), ACERO[1]); d.rectangle((6, 10, 29, 31), c("0c0e12"))
    for y in range(12, 31, 4):
        d.line((6, y, 29, y), ACERO[3])
    d.rectangle((2, 4, 33, 7), ACERO[2]); d.rectangle((2, 0, 33, 4), NIEVE[1])
    d.point((14, 20), c("ffd27a")); d.point((20, 20), c("ffd27a"))                         # ojos de Remy
    return terminar(img, 1.1, 0.78)

def letrero_ley():
    img = nuevo(44, 30); d = ImageDraw.Draw(img)
    d.rectangle((20, 14, 23, 29), ACERO[3])
    d.rectangle((0, 0, 43, 16), c("d8b02a")); d.rectangle((2, 2, 41, 14), c("1e2228"))
    escribir(d, 4, 3, "LEY", c("ff4a4a")); escribir(d, 4, 9, "MARCIAL", c("e8e0cc"))
    return terminar(img, 1.1, 0.78)

def muro_nombres():
    """El muro donde Tomás raya los nombres de los que ya no están."""
    rng = random.Random(517)
    img = nuevo(56, 36); d = ImageDraw.Draw(img)
    bloques(d, 0, 2, 55, 35, rng)
    nieve_techo(d, 0, 0, 55, rng)
    for y in range(8, 32, 4):
        x = 3
        while x < 50:
            w = rng.randint(4, 10)
            d.line((x, y, x + w, y), c("b8b0a0"))
            x += w + 3
    d.rectangle((40, 26, 46, 30), c("4a6a3a"))                                             # una flor de papel
    d.point((43, 25), c("e07a8a"))
    return terminar(img, 1.1, 0.78)

def generar_decorados():
    guardar(torre_vigia(), "decorados/torre_vigia.png")
    guardar(torre_vigia(False), "decorados/torre_vigia_apagada.png")
    guardar(porton_hierro(), "decorados/porton_hierro.png")
    guardar(porton_hierro(True), "decorados/porton_hierro_abierto.png")
    guardar(taller(), "decorados/taller.png")
    guardar(pabellon(), "decorados/pabellon.png")
    guardar(enfermeria(), "decorados/enfermeria.png")
    guardar(comandancia(), "decorados/comandancia.png")
    guardar(ascensor(), "decorados/ascensor.png")
    guardar(ascensor(True), "decorados/ascensor_abierto.png")
    guardar(altavoz(), "decorados/altavoz_hierro.png")
    guardar(garita(), "decorados/garita.png")
    guardar(camion(), "decorados/camion_org.png")
    guardar(perrera(), "decorados/perrera.png")
    guardar(ducto(), "decorados/ducto.png")
    guardar(letrero_ley(), "decorados/letrero_ley.png")
    guardar(muro_nombres(), "decorados/muro_nombres.png")


# ---------------------------------------------------------------------------
# PERSONAS (16x24 en el mapa, 32x48 en combate)
# ---------------------------------------------------------------------------
pf = g.persona_frente
OVEROL = c("6a6e74"); OVEROL2 = c("4e5258")
UNIF = c("1e2228"); UNIF2 = c("12151a")

def trabajador_mapa():
    """Trabajador de la Fortaleza: overol gris con número, cabeza gacha, collar de control."""
    def extra(d, dy):
        d.point((5, 13 + dy), c("e8e0cc")); d.point((6, 13 + dy), c("e8e0cc"))              # número
        d.line((4, 10 + dy, 7, 10 + dy), ACERO[2]); d.point((5, 10 + dy), c("ff4a4a"))       # collar
    return pf(c("b88a68"), c("3a3430"), "corto", OVEROL, OVEROL2, c("4a4e54"), c("22262a"), extra=extra, encorvado=True)

def trabajadora_mapa():
    def extra(d, dy):
        d.rectangle((3, 1 + dy, 7, 2 + dy), c("5a5e64"))                                    # pañuelo gris
        d.line((4, 10 + dy, 7, 10 + dy), ACERO[2]); d.point((5, 10 + dy), c("ff4a4a"))
    return pf(c("c8966e"), c("2a2220"), "largo", OVEROL, OVEROL2, c("4a4e54"), c("22262a"), extra=extra, encorvado=True)

def soldado_mapa():
    """Soldado de Valera: casco, uniforme negro, brazalete rojo y rifle."""
    def extra(d, dy):
        d.rectangle((3, 1, 7, 4), ACERO[3]); d.line((3, 4, 7, 4), ACERO[1])                 # casco
        d.point((2, 13), ROJO_ORG)
    def despues(d, dy):
        d.line((12, 8, 13, 19), c("2a2a2e")); d.point((12, 7), ACERO[2])
    return pf(c("c09070"), c("1a1a1e"), "corto", UNIF, UNIF2, c("22262c"), c("101214"), extra=extra, despues=despues)

VAL_P = c("c89a7a"); VAL_PELO = c("d8d0c0")

def valera_mapa():
    """Valera: abrigo militar negro largo, gorra con visera, pelo platinado corto."""
    def extra(d, dy):
        d.rectangle((3, 1, 7, 3), UNIF); d.line((4, 3, 7, 3), UNIF2)                        # gorra
        d.point((5, 1), ROJO_ORG)
        d.rectangle((3, 11, 7, 20), UNIF); d.line((3, 15, 7, 15), ROJO_ORG)                 # abrigo largo
    return pf(VAL_P, VAL_PELO, "corto", UNIF, UNIF2, UNIF, c("101214"), ojo=c("8aa0b0"), extra=extra)

def valera_combate():
    def extra(d):
        d.polygon([(8, 16), (15, 15), (15, 40), (7, 40)], UNIF)                            # abrigo hasta las rodillas
        d.line((9, 24, 15, 24), ROJO_ORG)
        d.rectangle((9, 1, 15, 4), UNIF); d.polygon([(9, 4), (15, 4), (15, 6), (10, 6)], UNIF2)   # gorra y visera
        d.rectangle((9, 5, 9, 9), VAL_PELO)
    def despues(d):
        d.polygon([(14, 1), (18, 1), (18, 4), (14, 4)], ROJO_ORG); d.point((16, 2), DORADO)
        d.line((19, 7, 20, 11), c("e8c0a8"))                                                # cicatriz
        d.rectangle((20, 18, 22, 20), DORADO)                                               # insignia
        d.line((24, 22, 31, 14), c("2a2a2e")); d.line((24, 23, 31, 15), ACERO[2])           # bastón de mando
    return figura(VAL_P, VAL_PELO, "calvo", UNIF, UNIF2, UNIF, c("101214"), ojos=c("8aa0b0"), pose="cruzados", extra=extra, despues=despues)

def soldado_combate():
    def extra(d):
        d.rectangle((9, 1, 15, 6), ACERO[3]); d.line((9, 6, 15, 6), ACERO[1])              # casco
        d.rectangle((5, 20, 8, 22), ROJO_ORG)
    def despues(d):
        d.rectangle((18, 24, 31, 26), c("2a2a2e")); d.rectangle((28, 22, 31, 24), ACERO[2])   # rifle
    return figura(c("c09070"), c("1a1a1e"), "corto", UNIF, UNIF2, c("22262c"), c("101214"), ojos=c("8aa0b0"), extra=extra, despues=despues)

def bandido_mapa():
    """Bandido del cañón: abrigo de pieles, bufanda, gafas de nieve."""
    def extra(d, dy):
        d.rectangle((4, 6, 7, 7), c("2a2a2e")); d.point((5, 6), c("9ad0ff"))               # gafas de nieve
        d.rectangle((4, 9, 7, 10), c("8a3a2a"))                                             # bufanda
        d.rectangle((3, 11, 7, 12), c("c8b8a0"))                                            # cuello de piel
    return pf(c("a87a58"), c("3a2a1a"), "capucha", c("6a5444"), c("4a3a2e"), c("3a3430"), c("221c18"), extra=extra)

def bandido_combate():
    def extra(d):
        d.rectangle((10, 8, 15, 10), c("2a2a2e")); d.rectangle((11, 8, 12, 9), c("9ad0ff"))
        d.rectangle((10, 12, 15, 15), c("8a3a2a"))
        d.polygon([(8, 16), (15, 15), (15, 20), (8, 21)], c("c8b8a0"))
        d.rectangle((9, 1, 15, 5), c("4a3a2e")); d.rectangle((8, 4, 9, 14), c("4a3a2e"))   # capucha
    def despues(d):
        d.line((22, 30, 30, 22), ACERO[2]); d.line((29, 21, 31, 23), ACERO[4])             # cuchillo
    return figura(c("a87a58"), c("3a2a1a"), "corto", c("6a5444"), c("4a3a2e"), c("3a3430"), c("221c18"), extra=extra, despues=despues)

def remy_mapa():
    """Remy, el contrabandista: gorro de lana, chaleco con mil bolsillos, sonrisa torcida."""
    def extra(d, dy):
        d.rectangle((3, 0, 7, 3), c("8a5a2a")); d.point((5, 0), c("c8a060"))
        d.rectangle((3, 12, 7, 16), c("5a4a3a")); d.point((4, 13), c("c8a060")); d.point((6, 15), c("c8a060"))
    return pf(c("b88458"), c("2a1e14"), "corto", OVEROL, OVEROL2, c("3a3430"), c("221c18"), extra=extra)

def ilse_mapa():
    """La doctora Ilse: bata remendada sobre el overol, lentes, pelo canoso recogido."""
    def extra(d, dy):
        d.rectangle((3, 11, 7, 18), c("d8d4cc")); d.line((5, 11, 5, 18), c("b8b4ac"))
        d.line((4, 7, 7, 7), c("2a2a2e")); d.point((5, 7), c("9ad0ff"))
        d.rectangle((4, 0, 6, 1), c("b8b4ac"))
    return pf(c("c8a080"), c("9a968e"), "corto", c("d8d4cc"), c("b8b4ac"), c("4a4e54"), c("22262a"), extra=extra)

def tomas_mapa():
    """Tomás, el preso más viejo: barba blanca, manta sobre los hombros."""
    def extra(d, dy):
        d.rectangle((4, 8 + dy, 7, 10 + dy), c("e8e4dc"))
        d.rectangle((2, 11 + dy, 7, 14 + dy), c("6a4a3a"))
    return pf(c("b88a68"), c("e8e4dc"), "corto", OVEROL, OVEROL2, c("4a4e54"), c("22262a"), extra=extra, encorvado=True)

def ari_mapa():
    """Ari, el niño del taller: overol que le queda enorme y un gorro."""
    def extra(d):
        d.rectangle((3, 4, 7, 5), c("4a6a8a"))
    return ab.nino_frente(c("c8966e"), c("2a1a10"), OVEROL, OVEROL2, c("4a4e54"), c("22262a"), extra=extra)

def mateo_mapa():
    """Mateo, el camionero que escapó: chaqueta acolchada roja y gorro con orejeras."""
    def extra(d, dy):
        d.rectangle((3, 0, 7, 3), c("5a4a3a")); d.rectangle((2, 3, 3, 6), c("5a4a3a"))
    return pf(c("b07a50"), c("3a2a1a"), "corto", c("a83a3a"), c("7a2a2a"), c("3a3a4a"), c("221c18"), extra=extra)

# Retratos 48x48
def retrato_remy():
    def det(d):
        d.rectangle((11, 6, 36, 12), c("8a5a2a")); d.rectangle((22, 3, 26, 6), c("c8a060"))   # gorro
        d.line((27, 33, 31, 31), c("6a4030"))                                                  # sonrisa torcida
    return retrato_simple(c("b88458"), c("2a1e14"), c("5a4a3a"), c("3a3028"), c("1a1e24"), c("3a2a1a"), "fina", "sonrisa", det)

def retrato_ilse():
    def det(d):
        d.rectangle((13, 21, 22, 25), outline=c("2a2a2e")); d.rectangle((26, 21, 35, 25), outline=c("2a2a2e"))
        d.line((22, 23, 26, 23), c("2a2a2e"))
    return retrato_simple(c("c8a080"), c("9a968e"), c("d8d4cc"), c("b8b4ac"), c("1e2630"), c("4a6a8a"), "recta", "seria", det, True, True)

def retrato_tomas():
    def det(d):
        d.polygon([(14, 30), (34, 30), (32, 40), (24, 44), (16, 40)], c("e8e4dc"))
    return retrato_simple(c("b88a68"), c("e8e4dc"), c("6a4a3a"), c("4a3428"), c("1a1e24"), c("4a3a2a"), "triste", "seria", det, False, True)

def retrato_ari():
    def det(d):
        d.rectangle((12, 6, 36, 12), c("4a6a8a"))
    return retrato_simple(c("c8966e"), c("2a1a10"), OVEROL, OVEROL2, c("1a1e24"), c("3a2a1a"), "triste", "seria", det)

def retrato_mateo():
    def det(d):
        d.rectangle((11, 6, 36, 12), c("5a4a3a")); d.rectangle((9, 12, 13, 24), c("5a4a3a")); d.rectangle((35, 12, 39, 24), c("5a4a3a"))
    return retrato_simple(c("b07a50"), c("3a2a1a"), c("a83a3a"), c("7a2a2a"), c("1a2030"), c("3a2a1a"), "recta", "seria", det)

def retrato_bandido():
    def det(d):
        d.rectangle((12, 20, 36, 26), c("2a2a2e")); d.rectangle((15, 21, 21, 25), c("9ad0ff")); d.rectangle((27, 21, 33, 25), c("9ad0ff"))
        d.rectangle((14, 30, 34, 38), c("8a3a2a"))
    return retrato_simple(c("a87a58"), c("4a3a2e"), c("c8b8a0"), c("6a5444"), c("1a1e24"), c("3a2a1a"), "enojo", "seria", det, True)

def retrato_soldado():
    def det(d):
        d.rectangle((11, 6, 36, 16), ACERO[3]); d.line((11, 16, 36, 16), ACERO[1])
    return retrato_simple(c("c09070"), c("1a1a1e"), UNIF, UNIF2, c("1a1e24"), c("8aa0b0"), "recta", "seria", det)

def generar_personas():
    for nombre, f in (("trabajador_mapa", trabajador_mapa), ("trabajadora_mapa", trabajadora_mapa),
                      ("soldado_mapa", soldado_mapa), ("valera_mapa", valera_mapa), ("valera_combate", valera_combate),
                      ("soldado_combate", soldado_combate), ("bandido_mapa", bandido_mapa), ("bandido_combate", bandido_combate),
                      ("remy_mapa", remy_mapa), ("ilse_mapa", ilse_mapa), ("tomas_mapa", tomas_mapa), ("ari_mapa", ari_mapa),
                      ("mateo_mapa", mateo_mapa)):
        guardar(f(), f"personajes/{nombre}.png")
    for nombre, f in (("remy", retrato_remy), ("ilse", retrato_ilse), ("tomas", retrato_tomas), ("ari", retrato_ari),
                      ("mateo", retrato_mateo), ("bandido", retrato_bandido), ("soldado", retrato_soldado)):
        guardar(f(), f"retratos/{nombre}.png")


# ---------------------------------------------------------------------------
# CRIATURA: el Oráculo de Hueso (cráneo flotante con un ojo y un collar de vértebras)
# ---------------------------------------------------------------------------
OR = c("d8d0bc"); OR2 = c("b0a890"); OR3 = c("ece6d6"); OR_B = c("fff8e8")
def oraculo_base(d, img):
    P(d, [(20, 58), (44, 58), (40, 61), (24, 61)], c("3a2a4a"))                             # sombra mágica en el suelo
    P(d, [(26, 40), (38, 40), (36, 50), (28, 50)], OR2)                                     # vértebras
    P(d, [(28, 50), (36, 50), (34, 56), (30, 56)], OR2)
    P(d, [(14, 18), (22, 6), (42, 4), (52, 14), (54, 28), (48, 40), (16, 40), (10, 28)], OR)   # cráneo
    P(d, [(4, 30), (12, 24), (16, 34), (8, 40)], OR3)                                       # alas de hueso
    P(d, [(60, 30), (52, 24), (48, 34), (56, 40)], OR3)

def oraculo_det(d, img):
    d.ellipse((24, 16, 40, 30), c("1a1028"))                                                # cuenca
    d.ellipse((28, 19, 36, 27), c("a35ae0")); d.ellipse((30, 21, 34, 25), OR_B)             # el ojo que ve el destino
    d.line((22, 34, 42, 34), c("3a2a2a"))
    for x in range(24, 42, 3):
        d.line((x, 33, x, 36), OR3)                                                          # dientes
    for k in range(5):
        a = math.pi * (0.15 + k * 0.175)
        d.point((32 + int(math.cos(a) * 26), 22 - int(math.sin(a) * 22)), c("c88aff"))     # runas flotando
    d.line((18, 10, 24, 14), OR2); d.line((44, 8, 40, 14), OR2)                             # grietas
    for (x, y) in ((8, 32), (56, 32), (32, 46)):
        d.point((x, y), OR_B)

def generar_criaturas():
    g.criatura("oraculo_de_hueso", oraculo_base, oraculo_det, OR_B)


# ---------------------------------------------------------------------------
# ICONOS
# ---------------------------------------------------------------------------
def icono_bobina():
    img = nuevo(16, 16); d = ImageDraw.Draw(img)
    d.rectangle((3, 3, 12, 12), c("b8682a"))
    for y in range(4, 12, 2):
        d.line((3, y, 12, y), c("e08a3a"))
    d.rectangle((2, 2, 13, 3), ACERO[1]); d.rectangle((2, 12, 13, 13), ACERO[1])
    contorno(img)
    return img

def icono_inhibidor():
    img = nuevo(16, 16); d = ImageDraw.Draw(img)
    d.rectangle((2, 4, 13, 13), ACERO[1]); d.rectangle((3, 5, 12, 12), c("1a2228"))
    d.line((5, 3, 5, 0), ACERO[2]); d.point((5, 0), c("ff4a4a"))
    d.line((4, 9, 6, 7, 8, 10, 10, 6, 12, 9), c("7aff9a"))
    d.ellipse((9, 10, 11, 12), c("b8682a"))
    contorno(img)
    return img

def icono_pase():
    img = nuevo(16, 16); d = ImageDraw.Draw(img)
    d.rectangle((2, 3, 13, 12), c("1e2228")); d.rectangle((3, 4, 12, 11), c("2e3640"))
    d.ellipse((4, 5, 9, 10), ROJO_ORG); d.point((6, 7), DORADO); d.point((7, 7), DORADO)
    d.line((10, 6, 12, 6), c("d8d0c0")); d.line((10, 8, 12, 8), c("d8d0c0"))
    contorno(img)
    return img

def generar_iconos():
    guardar(icono_bobina(), "objetos/bobina.png")
    guardar(icono_inhibidor(), "objetos/inhibidor.png")
    guardar(icono_pase(), "objetos/pase_valera.png")


# ---------------------------------------------------------------------------
# FONDOS DE COMBATE
# ---------------------------------------------------------------------------
def fondo_canon():
    """Cañón Helado: paredes de roca con nieve, cielo gris azulado y copos que vuelan con el viento."""
    rng = random.Random(601)
    hz = 108
    cielo = nuevo(W, H)
    gradiente(cielo, (0, 0, W, hz + 12), [c("4a5468"), c("5e6a80"), c("7a8698"), c("98a4b4"), c("b8c2ce")])
    nubes = g.nubes_capa(rng, [(200, 210, 224, 150), (170, 182, 200, 130), (220, 228, 238, 110)], n=18)
    lejos = nuevo(W, H)
    d = ImageDraw.Draw(lejos)
    g.montanas(lejos, rng, hz + 2, (40, 80), c("5a6678"), cima=c("e0e8f0"), rugosidad=0.7)
    medio = nuevo(W, H)
    d = ImageDraw.Draw(medio)
    d.polygon([(0, 0), (70, 0), (90, 40), (80, hz + 6), (0, hz + 6)], ROCA[1])            # paredes del cañón
    d.polygon([(W, 0), (400, 0), (380, 50), (396, hz + 6), (W, hz + 6)], ROCA[1])
    for (x0, x1) in ((0, 80), (390, W)):
        for _ in range(30):
            x = rng.randrange(x0, x1); y = rng.randrange(0, hz)
            d.line((x, y, x + rng.randint(4, 12), y), NIEVE[1])
        for _ in range(20):
            x = rng.randrange(x0, x1); y = rng.randrange(0, hz)
            d.point((x, y), ROCA[3])
    for x in (110, 140, 350):                                                             # pinos nevados
        d.polygon([(x, hz - 40), (x + 12, hz + 2), (x - 12, hz + 2)], c("2a4a3e"))
        d.line((x - 8, hz - 8, x, hz - 30), NIEVE[2])
    for _ in range(90):
        x, y = rng.randrange(W), rng.randrange(0, hz + 40)
        d.line((x, y, x + 2, y), (240, 246, 252, 180))
    suelo = nuevo(W, H)
    def det(d):
        for _ in range(40):
            x, y = rng.randrange(W), rng.randrange(hz + 10, H)
            d.point((x, y), rng.choice([NIEVE[3], NIEVE[4], HIELO[1]]))
    def matas(d, x, y):
        d.line((x, y, x, y - 3), c("7a8698")); d.point((x, y - 3), NIEVE[4])
    suelo_propio(suelo, rng, hz, NIEVE[0], NIEVE[3], NIEVE[2], det,
                 (c("8a96a8"), (NIEVE[1], NIEVE[2]), [NIEVE[0], NIEVE[3], HIELO[0]], matas))
    return cielo, nubes, lejos, medio, suelo, []

def fondo_fortaleza():
    """El patio de formación: muros de concreto, torres con focos y alambre de púas."""
    rng = random.Random(602)
    hz = 108
    cielo = nuevo(W, H)
    gradiente(cielo, (0, 0, W, hz + 12), [c("1e2430"), c("2a3240"), c("3a4454"), c("4e5868"), c("6a7484")])
    haces = nuevo(W, H); d = ImageDraw.Draw(haces)
    for (x, ang) in ((90, -0.35), (380, 0.3)):                                            # haces de los focos
        d.polygon([(x, hz - 64), (x + int(math.tan(ang) * 160) - 26, 0), (x + int(math.tan(ang) * 160) + 26, 0)], (255, 246, 200, 34))
    cielo.alpha_composite(haces)
    nubes = g.nubes_capa(rng, [(150, 160, 176, 110), (120, 130, 150, 120)], n=14)
    lejos = nuevo(W, H)
    g.montanas(lejos, rng, hz - 20, (25, 55), c("3a4252"), cima=c("c8d0dc"), rugosidad=0.6)
    medio = nuevo(W, H)
    d = ImageDraw.Draw(medio)
    d.rectangle((0, hz - 36, W, hz + 6), MURO[1])                                         # muro del patio
    for x in range(0, W, 8):
        d.line((x, hz - 36, x, hz + 6), MURO[3])
    d.rectangle((0, hz - 40, W, hz - 36), NIEVE[1])
    for x in range(0, W, 6):                                                               # alambre de púas
        d.line((x, hz - 44, x + 3, hz - 40), ACERO[4]); d.line((x + 3, hz - 44, x, hz - 40), ACERO[4])
    for x in (90, 380):                                                                    # torres
        d.rectangle((x - 3, hz - 60, x + 3, hz - 36), ACERO[1])
        d.rectangle((x - 12, hz - 76, x + 12, hz - 60), MURO[2]); d.ellipse((x - 4, hz - 66, x + 4, hz - 60), FOCO)
    d.rectangle((220, hz - 30, 260, hz - 14), c("d8b02a")); escribir(d, 223, hz - 26, "LEY", c("8c1a1a"))
    suelo = nuevo(W, H)
    def det(d):
        for y in range(hz + 8, H, 22):
            d.line((0, y, W, y), CONCRETO[3])
        d.line((0, hz + 70, W, hz + 70), c("d8b02a"))
        for _ in range(30):
            d.point((rng.randrange(W), rng.randrange(hz + 10, H)), NIEVE[1])
    suelo_propio(suelo, rng, hz, CONCRETO[0], CONCRETO[3], CONCRETO[2], det,
                 (c("3a4048"), (CONCRETO[1], CONCRETO[2]), [CONCRETO[0], NIEVE[1], CONCRETO[3]], None))
    return cielo, nubes, lejos, medio, suelo, []


def generar_tiles_fortaleza():
    rng = random.Random(555)
    registro = {}
    g.armar_atlas(tiles_hierro(rng), "tiles/hierro.png", registro)
    return registro


def generar():
    generar_decorados()
    generar_personas()
    generar_criaturas()
    generar_iconos()
