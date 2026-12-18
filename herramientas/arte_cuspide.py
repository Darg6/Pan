"""
Arte de la Ciudad 6: CÚSPIDE (Marcus, El Benefactor), la utopía sobre las nubes, y los dos finales.
Lo llama herramientas/generar_pixel_art.py (no hace falta correrlo solo).

  - atlas nuevo "marmol" (mármol blanco con oro, césped perfecto, setos, fuentes de agua pura,
    nubes al borde de la meseta, el jardín salvaje de Eve, la sala del trono...)
  - construcciones (la Aguja del Alba, la gran fuente, la estatua de Marcus, villas, la boutique,
    el invernadero de Eve, el ascensor de cristal, el trono y el ventanal...)
  - ciudadanos de Cúspide, Olmo el jardinero, los Guardias del Alba y Marcus (mapa, combate, de rodillas)
  - criaturas nuevas: Eco Cristalino, Gárgola de Asfalto, Demonio de Vapor y Heraldo del Alba
  - fondos de combate "cuspide" y "trono", y las ilustraciones del clímax y de los dos finales
"""
import math
import os
import random

from PIL import Image, ImageDraw

from generar_pixel_art import *   # noqa: F401,F403
import generar_pixel_art as g
from arte_sumidero import terminar, suelo_propio, W, H
from arte_neon import escribir, ancho, retrato_simple

MARMOL = [c("eeeae2"), c("dcd6ca"), c("fbfaf6"), c("c4bcae"), c("d0c8ba")]
ORO = [c("e6c34a"), c("b88e26"), c("fff0a0"), c("8a6a1a")]
CESPED = [c("5ab04a"), c("4c9e40"), c("6cc45a"), c("3a8636")]
SETO = [c("2e7a3a"), c("22662c"), c("3e9a4a"), c("184e22")]
AGUA = [c("5ac8ec"), c("3eaedc"), c("b8f0ff"), c("2a8cbc")]
NUBE = [c("f6f9fc"), c("e2ebf4"), c("c8d6e6"), c("ffffff")]
CIELO = [c("3a86d8"), c("5aa2e6"), c("86c2f2"), c("b6dcf8"), c("e2f2fc")]
ROJO_A = c("9a1e24"); ROJO_A2 = c("6e1418")
SALA = [c("e8dccb"), c("f2e8da"), c("cbbba4"), c("d9c7ae")]   # mármol color crema de la sala del trono
TIERRA = [c("6a4a2e"), c("5a3e26"), c("7a5a3a")]
SALVAJE = [c("4a8a3a"), c("6aa84a"), c("3a6a2e"), c("e8c84a"), c("d85a7a")]


# ---------------------------------------------------------------------------
# TILES (atlas propio: arte/tiles/marmol.png)
# ---------------------------------------------------------------------------
def t_marmol(rng, v):
    """Baldosa de mármol blanco con vetas grises. v=1 trae una incrustación de oro en la esquina."""
    t = nuevo(T, T, MARMOL[0])
    ruido(t, (0, 0, T, T), [MARMOL[1], MARMOL[2]], 0.12, rng)
    d = ImageDraw.Draw(t)
    x = rng.randrange(0, 10)
    d.line((x, 0, x + 4, 7, x + 3, 15), MARMOL[4])                                     # veta
    d.line((0, 15, 15, 15), MARMOL[3]); d.line((15, 0, 15, 15), MARMOL[3])             # junta
    d.line((0, 0, 14, 0), MARMOL[2])
    if v == 1:
        d.polygon([(0, 0), (3, 0), (0, 3)], ORO[0]); d.point((0, 0), ORO[2])
    return t

def t_camino_oro(rng):
    t = t_marmol(rng, 0)
    d = ImageDraw.Draw(t)
    d.rectangle((6, 0, 9, 15), ORO[0]); d.line((6, 0, 6, 15), ORO[2]); d.line((9, 0, 9, 15), ORO[1])
    return t

def t_cesped(rng, v):
    """Césped cortado a la perfección: franjas claras y oscuras como un campo de golf."""
    t = nuevo(T, T, CESPED[0] if v == 0 else CESPED[2])
    ruido(t, (0, 0, T, T), [CESPED[1], CESPED[0] if v else CESPED[2]], 0.08, rng)
    return t

def t_flores(rng, v):
    t = t_cesped(rng, 0)
    d = ImageDraw.Draw(t)
    cols = [c("f04a5a"), c("fff4f0")] if v == 0 else [c("f8d84a"), c("c86ad8")]
    for y in range(2, T, 4):
        for x in range(1 + (y // 4) % 2 * 2, T, 4):
            d.point((x, y), CESPED[3]); d.point((x, y - 1), cols[(x + y) % 2])
    return t

def t_seto(rng, top=False):
    t = nuevo(T, T, SETO[0])
    ruido(t, (0, 0, T, T), [SETO[1], SETO[2]], 0.3, rng)
    d = ImageDraw.Draw(t)
    if top:
        d.line((0, 0, 15, 0), SETO[2]); d.line((0, 1, 15, 1), c("4eae5a"))
    else:
        d.line((0, 15, 15, 15), SETO[3]); d.line((0, 14, 15, 14), SETO[1])
    return t

def t_agua(rng, v):
    """Agua pura y cristalina (un lujo que no existe en las otras cinco ciudades)."""
    t = nuevo(T, T, AGUA[0])
    ruido(t, (0, 0, T, T), [AGUA[1], c("7ad8f4")], 0.15, rng)
    d = ImageDraw.Draw(t)
    d.line((2, 4 + v * 3, 7, 4 + v * 3), AGUA[2]); d.line((9, 11 - v * 2, 13, 11 - v * 2), AGUA[2])
    return t

def t_borde_fuente(rng):
    t = t_marmol(rng, 0)
    d = ImageDraw.Draw(t)
    d.rectangle((0, 4, 15, 11), MARMOL[2]); d.line((0, 4, 15, 4), c("ffffff")); d.line((0, 11, 15, 11), MARMOL[3])
    d.line((0, 7, 15, 7), ORO[0])
    return t

def t_nube(rng, v):
    """El borde de la meseta: más allá solo hay nubes (no se puede pasar)."""
    t = nuevo(T, T, NUBE[1])
    ruido(t, (0, 0, T, T), [NUBE[0], NUBE[2]], 0.25, rng)
    d = ImageDraw.Draw(t)
    if v:
        d.ellipse((2, 3, 10, 9), NUBE[3]); d.ellipse((6, 7, 14, 13), NUBE[0])
    return t

def t_barandal(rng):
    """Barandal de cristal y oro al borde de las nubes."""
    t = t_marmol(rng, 0)
    d = ImageDraw.Draw(t)
    d.rectangle((0, 3, 15, 12), (190, 230, 250, 255)); d.line((0, 5, 15, 5), (230, 248, 255, 255))
    d.line((0, 2, 15, 2), ORO[0]); d.line((0, 13, 15, 13), ORO[1])
    for x in (0, 8):
        d.line((x, 2, x, 13), ORO[0])
    return t

def t_escalinata(rng):
    t = nuevo(T, T, MARMOL[0])
    d = ImageDraw.Draw(t)
    for y in (0, 5, 10):
        d.rectangle((0, y, 15, y + 4), MARMOL[2]); d.line((0, y + 4, 15, y + 4), MARMOL[3])
    return t

def t_servicio(rng):
    """La plataforma de servicio del ascensor de carga: metal gris, lo único feo de Cúspide."""
    t = nuevo(T, T, c("7a8088"))
    ruido(t, (0, 0, T, T), [c("6a7078"), c("8a9098")], 0.2, rng)
    d = ImageDraw.Draw(t)
    d.rectangle((0, 0, 15, 15), outline=c("5a6068"))
    for (x, y) in ((2, 2), (13, 2), (2, 13), (13, 13)):
        d.point((x, y), c("aab0b8"))
    return t

def t_muro_blanco(rng, top=False):
    t = nuevo(T, T, MARMOL[1])
    d = ImageDraw.Draw(t)
    if top:
        d.rectangle((0, 0, 15, 15), MARMOL[2]); d.line((0, 12, 15, 12), ORO[0]); d.line((0, 15, 15, 15), MARMOL[3])
    else:
        for y in (0, 8):
            d.line((0, y, 15, y), MARMOL[3])
            d.line((((y // 8) % 2) * 8, y, ((y // 8) % 2) * 8, y + 7), MARMOL[3])
        d.line((0, 15, 15, 15), MARMOL[4])
    return t

def t_alfombra(rng, v):
    """La alfombra roja de la Aguja (v=1: borde de oro)."""
    t = nuevo(T, T, ROJO_A)
    ruido(t, (0, 0, T, T), [ROJO_A2, c("aa2a30")], 0.1, rng)
    d = ImageDraw.Draw(t)
    if v == 1:
        d.rectangle((0, 0, 2, 15), ORO[0]); d.rectangle((13, 0, 15, 15), ORO[0])
    return t

def t_suelo_sala(rng, v):
    """Mármol crema pulido de la sala del trono, con baldosas grandes y vetas; la variante 2 lleva
    un rombo de oro incrustado."""
    t = nuevo(T, T, SALA[0])
    ruido(t, (0, 0, T, T), [SALA[1], SALA[3]], 0.12, rng)
    d = ImageDraw.Draw(t)
    d.line((0, 15, 15, 15), SALA[2]); d.line((15, 0, 15, 15), SALA[2])
    d.line((0, 0, 14, 0), SALA[1]); d.line((0, 0, 0, 14), SALA[1])
    d.line((3, 11, 7, 7), SALA[3]); d.line((7, 7, 9, 8), SALA[3])
    if v:
        d.polygon([(7, 3), (11, 7), (7, 11), (3, 7)], fill=ORO[0], outline=ORO[1])
        d.point((7, 5), ORO[2])
    return t

def t_columna(rng):
    t = t_suelo_sala(rng, 0)
    d = ImageDraw.Draw(t)
    d.rectangle((4, 15, 13, 15), SALA[2])   # sombra en el piso
    d.rectangle((3, 0, 12, 14), MARMOL[0], outline=c("8a8070"))
    d.line((4, 1, 4, 13), MARMOL[2]); d.line((11, 1, 11, 13), MARMOL[3])
    for x in (6, 9):
        d.line((x, 1, x, 13), MARMOL[4])
    d.rectangle((2, 0, 13, 1), ORO[0]); d.rectangle((2, 13, 13, 14), ORO[1])
    return t

def t_vitral(rng):
    t = nuevo(T, T, c("1a3a6a"))
    d = ImageDraw.Draw(t)
    for (x0, y0, col) in ((1, 1, c("e6c34a")), (8, 1, c("5aa2e6")), (1, 8, c("5aa2e6")), (8, 8, c("e6c34a"))):
        d.rectangle((x0, y0, x0 + 5, y0 + 5), col)
    d.rectangle((0, 0, 15, 15), outline=ORO[3])
    return t

def t_tierra(rng):
    t = nuevo(T, T, TIERRA[0])
    ruido(t, (0, 0, T, T), [TIERRA[1], TIERRA[2]], 0.25, rng)
    d = ImageDraw.Draw(t)
    for y in (3, 9):
        d.line((1, y, 14, y), TIERRA[1])
    return t

def t_salvaje(rng, v):
    """El jardín de Eve: plantas que crecen como quieren, el único rincón vivo de verdad."""
    t = nuevo(T, T, SALVAJE[2])
    ruido(t, (0, 0, T, T), [SALVAJE[0], SALVAJE[1]], 0.35, rng)
    d = ImageDraw.Draw(t)
    for _ in range(3):
        x = rng.randrange(1, 15)
        d.line((x, 15, x + rng.choice((-1, 1)), 9), SALVAJE[1])
    if v:
        d.point((rng.randrange(2, 14), rng.randrange(2, 9)), SALVAJE[3 + rng.randrange(2)])
    return t

def t_objeto(rng, dibujar, fondo):
    capa = nuevo(T, T)
    dibujar(ImageDraw.Draw(capa))
    sombrear(capa); contorno(capa)
    fondo.alpha_composite(capa)
    return fondo

def dib_bola(d):
    """Arbusto podado en forma de bola."""
    d.ellipse((2, 1, 13, 12), SETO[0]); d.ellipse((4, 2, 9, 6), SETO[2])
    d.rectangle((5, 12, 10, 15), c("c8a070")); d.line((5, 12, 10, 12), ORO[0])            # maceta

def dib_banco(d):
    d.rectangle((1, 6, 14, 9), MARMOL[2]); d.rectangle((2, 10, 3, 14), MARMOL[3]); d.rectangle((12, 10, 13, 14), MARMOL[3])
    d.line((1, 6, 14, 6), ORO[0])

def dib_farol(d):
    d.rectangle((7, 4, 8, 15), ORO[1]); d.rectangle((5, 0, 10, 4), ORO[0]); d.rectangle((6, 1, 9, 3), c("fff8d0"))

def tiles_marmol(rng):
    return [
        ("marmol_1", t_marmol(rng, 0), False), ("marmol_2", t_marmol(rng, 0), False), ("marmol_oro", t_marmol(rng, 1), False),
        ("camino_oro", t_camino_oro(rng), False), ("cesped_1", t_cesped(rng, 0), False), ("cesped_2", t_cesped(rng, 1), False),
        ("flores_1", t_flores(rng, 0), False), ("flores_2", t_flores(rng, 1), False),
        ("seto", t_seto(rng), True), ("seto_top", t_seto(rng, True), True),
        ("agua_1", t_agua(rng, 0), True), ("agua_2", t_agua(rng, 1), True), ("borde_fuente", t_borde_fuente(rng), True),
        ("nube_1", t_nube(rng, 0), True), ("nube_2", t_nube(rng, 1), True), ("barandal", t_barandal(rng), True),
        ("escalinata", t_escalinata(rng), False), ("servicio", t_servicio(rng), False),
        ("muro_blanco_top", t_muro_blanco(rng, True), True), ("muro_blanco", t_muro_blanco(rng), True),
        ("alfombra", t_alfombra(rng, 0), False), ("alfombra_borde", t_alfombra(rng, 1), False),
        ("suelo_sala_1", t_suelo_sala(rng, 0), False), ("suelo_sala_2", t_suelo_sala(rng, 1), False),
        ("columna", t_columna(rng), True), ("vitral", t_vitral(rng), True),
        ("tierra", t_tierra(rng), False), ("salvaje_1", t_salvaje(rng, 0), False), ("salvaje_2", t_salvaje(rng, 1), False),
        ("bola", t_objeto(rng, dib_bola, t_cesped(rng, 0)), True), ("banco", t_objeto(rng, dib_banco, t_marmol(rng, 0)), True),
        ("farol", t_objeto(rng, dib_farol, t_marmol(rng, 0)), True),
    ]


# ---------------------------------------------------------------------------
# CONSTRUCCIONES (arte/decorados/*.png). La base es el suelo.
# ---------------------------------------------------------------------------
def columnas(d, x0, x1, y0, y1, paso=12):
    for x in range(x0, x1, paso):
        d.rectangle((x, y0, x + 5, y1), MARMOL[2]); d.line((x + 5, y0, x + 5, y1), MARMOL[3])
        d.rectangle((x - 1, y0 - 2, x + 6, y0), ORO[0]); d.rectangle((x - 1, y1, x + 6, y1 + 2), MARMOL[3])

def aguja():
    """La Aguja del Alba: el palacio de Marcus, una torre blanca y dorada que corta el cielo (160x200)."""
    img = nuevo(160, 200); d = ImageDraw.Draw(img)
    d.polygon([(66, 0), (94, 0), (104, 120), (56, 120)], MARMOL[0])                     # la aguja
    d.polygon([(80, 0), (94, 0), (104, 120), (80, 120)], MARMOL[1])
    for y in range(14, 120, 16):
        d.line((60 + y // 12, y, 100 - y // 12, y), ORO[0])
    d.ellipse((72, 20, 88, 36), ORO[0]); d.ellipse((75, 23, 85, 33), c("fff8c0"))          # el sol de la cima
    for k in range(8):
        a = k * math.pi / 4
        d.line((80 + math.cos(a) * 9, 28 + math.sin(a) * 9, 80 + math.cos(a) * 14, 28 + math.sin(a) * 14), ORO[2])
    for y in (50, 74, 98):
        d.rectangle((74, y, 86, y + 12), c("5aa2e6")); d.line((80, y, 80, y + 12), ORO[1])
    d.rectangle((10, 120, 150, 199), MARMOL[0]); d.rectangle((10, 120, 150, 126), ORO[0])   # el palacio
    d.polygon([(4, 126), (80, 100), (156, 126)], MARMOL[2]); d.line((4, 126, 80, 100, 156, 126), ORO[0])
    columnas(d, 18, 150, 132, 186)
    d.rectangle((60, 150, 100, 199), c("2a2630")); d.rectangle((60, 150, 100, 153), ORO[0])   # el gran portón
    d.rectangle((62, 154, 79, 199), ORO[1]); d.rectangle((81, 154, 98, 199), ORO[1])
    d.ellipse((72, 162, 88, 178), ORO[2]); d.line((80, 154, 80, 199), ORO[3])
    escribir(d, 46, 108, "AGUJA DEL ALBA", ORO[3])
    return terminar(img, 1.08, 0.8)

def aguja_abierta():
    img = aguja(); d = ImageDraw.Draw(img)
    d.rectangle((62, 154, 98, 199), c("120e16"))
    d.polygon([(62, 154), (68, 156), (68, 199), (62, 199)], ORO[1]); d.polygon([(98, 154), (92, 156), (92, 199), (98, 199)], ORO[1])
    return img

def fuente():
    """La gran fuente de la plaza: tres tazas de mármol y agua que cae brillando (64x56)."""
    img = nuevo(64, 56); d = ImageDraw.Draw(img)
    d.ellipse((0, 34, 63, 55), MARMOL[3]); d.ellipse((2, 34, 61, 52), MARMOL[2]); d.ellipse((6, 37, 57, 50), AGUA[0])
    d.ellipse((10, 39, 30, 45), AGUA[2])
    d.rectangle((28, 14, 35, 42), MARMOL[0]); d.line((28, 14, 28, 42), MARMOL[2])
    d.ellipse((14, 20, 49, 30), MARMOL[2]); d.ellipse((17, 21, 46, 27), AGUA[0])
    d.ellipse((22, 6, 41, 13), MARMOL[2]); d.ellipse((25, 7, 38, 11), AGUA[0])
    d.ellipse((29, 0, 34, 6), ORO[0])
    for x in (16, 47):
        d.line((x, 27, x - 2 if x < 30 else x + 2, 40), AGUA[2])
    for x in (24, 39):
        d.line((x, 12, x - 3 if x < 30 else x + 3, 22), AGUA[2])
    return terminar(img, 1.1, 0.82)

def estatua_marcus():
    """Estatua dorada de Marcus con los brazos abiertos (32x64)."""
    img = nuevo(32, 64); d = ImageDraw.Draw(img)
    d.rectangle((4, 48, 27, 63), MARMOL[0]); d.rectangle((2, 46, 29, 49), MARMOL[2]); d.line((4, 56, 27, 56), ORO[0])
    d.rectangle((12, 22, 19, 46), ORO[0]); d.rectangle((16, 22, 19, 46), ORO[1])
    d.polygon([(12, 24), (2, 16), (3, 14), (12, 21)], ORO[0]); d.polygon([(19, 24), (29, 16), (28, 14), (19, 21)], ORO[1])
    d.ellipse((12, 12, 19, 21), ORO[0]); d.point((14, 16), ORO[3]); d.point((17, 16), ORO[3])
    d.rectangle((11, 10, 20, 13), ORO[2])
    return terminar(img, 1.1, 0.8)

def placa_fundadores():
    """La placa de los fundadores: dice "Marcus", pero debajo se adivinan otros dos nombres raspados."""
    img = nuevo(32, 24); d = ImageDraw.Draw(img)
    d.rectangle((2, 2, 29, 17), ORO[1]); d.rectangle((3, 3, 28, 16), ORO[0])
    escribir(d, 5, 5, "MARCUS", ORO[3])
    d.line((5, 12, 13, 12), ORO[1]); d.line((16, 12, 26, 12), ORO[1])                     # rayones
    d.line((6, 13, 12, 11), ORO[3]); d.line((17, 13, 25, 11), ORO[3])
    d.rectangle((14, 17, 17, 23), MARMOL[3])
    return terminar(img, 1.1, 0.8)

def villa(seed, color_techo):
    rng = random.Random(seed)
    img = nuevo(96, 72); d = ImageDraw.Draw(img)
    d.rectangle((4, 24, 91, 71), MARMOL[0]); d.rectangle((48, 24, 91, 71), MARMOL[1])
    d.polygon([(0, 26), (48, 4), (95, 26)], color_techo); d.line((0, 26, 48, 4, 95, 26), ORO[0])
    for x in (12, 32, 60, 76):
        d.rectangle((x, 34, x + 9, 46), c("86c2f2")); d.line((x, 40, x + 9, 40), MARMOL[2]); d.rectangle((x - 1, 33, x + 10, 34), ORO[0])
    d.rectangle((42, 52, 54, 71), c("8a5a3a")); d.point((51, 62), ORO[0])
    for x in (8, 84):
        d.ellipse((x - 5, 58, x + 5, 70), SETO[0]); d.ellipse((x - 3, 59, x + 1, 63), SETO[2])
    _ = rng
    return terminar(img, 1.08, 0.8)

def boutique():
    img = villa(611, c("e6c34a")); d = ImageDraw.Draw(img)
    d.rectangle((14, 48, 82, 54), ROJO_A); escribir(d, 20, 49, "BOUTIQUE", ORO[2])
    for x in range(14, 82, 8):
        d.polygon([(x, 54), (x + 8, 54), (x + 4, 58)], ROJO_A2)
    return img

def invernadero_eve():
    """El invernadero viejo de Eve: vidrios rotos, enredaderas y plantas que se salen (80x56)."""
    img = nuevo(80, 56); d = ImageDraw.Draw(img)
    d.rectangle((4, 18, 75, 55), (200, 230, 220, 255)); d.polygon([(0, 20), (40, 2), (79, 20)], (210, 238, 230, 255))
    for x in range(4, 76, 12):
        d.line((x, 18, x, 55), c("6a7a72")); d.line((x, 18, 40, 2), c("6a7a72"))
    d.polygon([(52, 24), (60, 30), (54, 34)], c("3a4a44"))                                # vidrio roto
    for _ in range(40):
        x, y = random.Random(_).randrange(4, 76), random.Random(_ * 7).randrange(20, 56)
        d.point((x, y), SALVAJE[_ % 3])
    d.polygon([(0, 56), (6, 30), (12, 56)], SALVAJE[0]); d.polygon([(68, 56), (74, 26), (80, 56)], SALVAJE[1])   # enredaderas
    for (x, y) in ((8, 36), (72, 32), (20, 50)):
        d.point((x, y), SALVAJE[3]); d.point((x + 1, y + 1), SALVAJE[4])
    d.rectangle((34, 36, 46, 55), c("4a3a2a"))
    escribir(d, 26, 26, "D + E", c("4a6a5a"))
    return terminar(img, 1.08, 0.8)

def ascensor_cristal(abierto=True):
    """El ascensor de carga llega a Cúspide por un tubo de cristal (48x72)."""
    img = nuevo(48, 72); d = ImageDraw.Draw(img)
    d.rectangle((4, 0, 43, 71), (180, 220, 240, 200)); d.rectangle((4, 0, 6, 71), ORO[1]); d.rectangle((41, 0, 43, 71), ORO[1])
    d.rectangle((8, 30, 39, 71), c("6a7078")); d.rectangle((8, 30, 39, 33), c("4a5058"))
    if abierto:
        d.rectangle((12, 36, 35, 71), c("1a1e24"))
    else:
        d.line((24, 34, 24, 71), c("4a5058"))
    d.rectangle((18, 24, 29, 29), c("1a1e24")); escribir(d, 19, 24, "C", ORO[0])
    return terminar(img, 1.08, 0.82)

def altavoz_dorado():
    """Altavoz dorado en forma de flor: toca música clásica todo el día (12x32)."""
    img = nuevo(12, 32); d = ImageDraw.Draw(img)
    d.rectangle((5, 8, 6, 31), ORO[1])
    d.polygon([(0, 0), (11, 0), (8, 8), (3, 8)], ORO[0]); d.polygon([(2, 1), (9, 1), (7, 6), (4, 6)], c("2a2630"))
    return terminar(img, 1.1, 0.8)

def arco_jardin():
    img = nuevo(48, 48); d = ImageDraw.Draw(img)
    d.rectangle((2, 10, 9, 47), SETO[0]); d.rectangle((38, 10, 45, 47), SETO[0])
    d.arc((2, 0, 45, 30), 180, 360, SETO[0], 8)
    for (x, y) in ((6, 14), (41, 20), (12, 4), (30, 3), (40, 34)):
        d.point((x, y), c("f04a5a")); d.point((x + 1, y), c("fff4f0"))
    return terminar(img, 1.1, 0.78)

def trono():
    """El trono de Marcus: blanco y dorado, con un sol detrás (56x64)."""
    img = nuevo(56, 64); d = ImageDraw.Draw(img)
    d.ellipse((4, 0, 51, 40), ORO[0]); d.ellipse((10, 6, 45, 34), ORO[2])
    for k in range(12):
        a = k * math.pi / 6
        d.line((28 + math.cos(a) * 18, 20 + math.sin(a) * 18, 28 + math.cos(a) * 26, 20 + math.sin(a) * 26), ORO[1], 2)
    d.rectangle((14, 14, 41, 54), MARMOL[2]); d.rectangle((14, 14, 41, 17), ORO[0])
    d.rectangle((10, 36, 45, 44), MARMOL[0]); d.rectangle((10, 36, 45, 37), ORO[0])
    d.rectangle((18, 20, 37, 36), ROJO_A); d.rectangle((6, 54, 49, 63), MARMOL[3]); d.line((6, 54, 49, 54), ORO[0])
    return terminar(img, 1.1, 0.8)

def ventanal():
    """El gran ventanal de la sala del trono: se ve el cielo azul y, muy abajo, el páramo gris (112x72)."""
    img = nuevo(112, 72); d = ImageDraw.Draw(img)
    gradiente(img, (4, 4, 108, 52), [CIELO[0], CIELO[1], CIELO[2], CIELO[3]])
    d = ImageDraw.Draw(img)
    d.rectangle((4, 52, 108, 68), NUBE[1]); d.ellipse((20, 46, 60, 60), NUBE[0]); d.ellipse((60, 48, 100, 62), NUBE[0])
    d.rectangle((40, 62, 72, 68), c("6a6a6a"))                                              # el páramo, abajo
    d.rectangle((0, 0, 111, 3), ORO[0]); d.rectangle((0, 68, 111, 71), ORO[0])
    for x in (0, 36, 74, 108):
        d.rectangle((x, 0, x + 3, 71), ORO[1])
    d.line((4, 36, 108, 36), ORO[1])
    return terminar(img, 1.05, 0.85)

def escombros_marmol():
    img = nuevo(64, 24); d = ImageDraw.Draw(img)
    rng = random.Random(631)
    for _ in range(9):
        x, y = rng.randrange(0, 54), rng.randrange(4, 18)
        d.polygon([(x, y + 6), (x + rng.randint(4, 10), y), (x + rng.randint(8, 14), y + 6)], rng.choice(MARMOL[:4]))
    d.line((6, 20, 24, 18), ORO[1]); d.line((36, 21, 58, 19), c("4a4456"))
    return terminar(img, 1.05, 0.8)

def mesa_cafe():
    img = nuevo(32, 24); d = ImageDraw.Draw(img)
    d.ellipse((4, 6, 27, 13), MARMOL[2]); d.line((15, 13, 15, 22), ORO[1]); d.line((10, 23, 20, 23), ORO[1])
    d.rectangle((0, 12, 4, 22), MARMOL[3]); d.rectangle((27, 12, 31, 22), MARMOL[3])
    d.rectangle((9, 4, 12, 7), c("fff4f0")); d.point((10, 3), c("e8d8b0"))                  # tacita
    d.ellipse((18, 5, 23, 8), c("f04a5a"))                                                   # fruta fresca
    return terminar(img, 1.1, 0.8)

def caja_semillas():
    img = nuevo(16, 16); d = ImageDraw.Draw(img)
    d.rectangle((2, 6, 13, 14), c("8a5a3a")); d.rectangle((2, 4, 13, 6), c("a87a4a"))
    d.point((7, 9), SALVAJE[3]); d.point((9, 10), SALVAJE[1])
    escribir(d, 4, 8, "E", c("f0e0c0"))
    contorno(img)
    return img

def generar_decorados():
    guardar(aguja(), "decorados/aguja.png")
    guardar(aguja_abierta(), "decorados/aguja_abierta.png")
    guardar(fuente(), "decorados/fuente.png")
    guardar(estatua_marcus(), "decorados/estatua_marcus.png")
    guardar(placa_fundadores(), "decorados/placa_fundadores.png")
    guardar(villa(612, c("5aa2e6")), "decorados/villa_azul.png")
    guardar(villa(613, c("e8a0a0")), "decorados/villa_rosa.png")
    guardar(boutique(), "decorados/boutique.png")
    guardar(invernadero_eve(), "decorados/invernadero_eve.png")
    guardar(ascensor_cristal(), "decorados/ascensor_cristal.png")
    guardar(altavoz_dorado(), "decorados/altavoz_dorado.png")
    guardar(arco_jardin(), "decorados/arco_jardin.png")
    guardar(trono(), "decorados/trono_marcus.png")
    guardar(ventanal(), "decorados/ventanal.png")
    guardar(escombros_marmol(), "decorados/escombros_marmol.png")
    guardar(mesa_cafe(), "decorados/mesa_cafe.png")
    guardar(caja_semillas(), "objetos/semillas_eve.png")


# ---------------------------------------------------------------------------
# PERSONAS (16x24 en el mapa, 32x48 en combate)
# ---------------------------------------------------------------------------
pf = g.persona_frente
BLANCO = c("f2efe8"); BLANCO2 = c("d6d0c4")

def ciudadano_mapa():
    """Ciudadano de Cúspide: traje claro impecable, pañuelo dorado, nariz arriba."""
    def extra(d, dy):
        d.point((5, 12), ORO[0]); d.point((4, 12), ORO[0])
    return pf(c("e8c0a0"), c("c8a060"), "corto", c("e8e0d0"), c("c8c0b0"), c("e0d8c8"), c("8a6a4a"), extra=extra)

def ciudadana_mapa():
    def extra(d, dy):
        d.rectangle((3, 11, 7, 20), c("a8d0f0")); d.line((3, 15, 7, 15), ORO[0])           # vestido celeste
        d.rectangle((2, 0, 8, 1), c("f8f0e0"))                                              # sombrero
    return pf(c("f0cca8"), c("e0c070"), "largo", c("a8d0f0"), c("88b0d0"), c("f0cca8"), c("f8f0e0"), extra=extra)

def nino_cuspide_mapa():
    def extra(d, dy):
        d.rectangle((3, 0, 7, 1), c("3a6aa8"))
    img = pf(c("f0cca8"), c("6a4a2a"), "corto", c("ffffff"), c("d8d8e0"), c("3a6aa8"), c("2a2a3a"), extra=extra)
    out = nuevo(16, 24)
    out.alpha_composite(img.resize((14, 20), Image.NEAREST), (1, 4))
    return out

def olmo_mapa():
    """Olmo, el viejo jardinero: sombrero de paja, delantal de tierra, el único que sonríe de verdad."""
    def extra(d, dy):
        d.rectangle((2, 1, 8, 2), c("d8b860")); d.rectangle((3, 0, 7, 1), c("c8a850"))
        d.rectangle((3, 12, 7, 17), c("6a4a2e"))
        d.point((5, 9), c("e8e4dc"))
    return pf(c("c08a60"), c("e8e4dc"), "corto", c("5a7a4a"), c("4a6a3a"), c("5a4a3a"), c("3a2a1a"), extra=extra, encorvado=True)

def sirviente_mapa():
    """Un trabajador de abajo, subido a limpiar: overol gris y el collar de control."""
    def extra(d, dy):
        d.line((4, 10 + dy, 7, 10 + dy), c("8a96a8")); d.point((5, 10 + dy), c("ff4a4a"))
    def despues(d, dy):
        d.line((12, 8, 12, 21), c("8a6a4a")); d.rectangle((11, 20, 14, 22), c("c8b890"))    # escoba
    return pf(c("b88a68"), c("3a3430"), "corto", c("6a6e74"), c("4e5258"), c("4a4e54"), c("22262a"), extra=extra, despues=despues, encorvado=True)

def guardia_alba_mapa():
    """Guardia del Alba: armadura blanca con bordes de oro, casco con cresta y lanza."""
    def extra(d, dy):
        d.rectangle((3, 0, 7, 4), BLANCO); d.line((3, 4, 7, 4), ORO[0]); d.line((5, 0, 5, -1), ORO[0])
        d.rectangle((3, 11, 7, 17), BLANCO); d.line((3, 13, 7, 13), ORO[0])
    def despues(d, dy):
        d.line((13, 0, 13, 21), ORO[1]); d.polygon([(12, 1), (13, -2), (14, 1)], c("e8e8f0"))
    return pf(c("e0b090"), c("c8a060"), "corto", BLANCO, BLANCO2, c("e0dcd4"), ORO[1], extra=extra, despues=despues)

def guardia_alba_combate():
    def extra(d):
        d.polygon([(8, 16), (15, 15), (15, 32), (9, 32)], BLANCO); d.line((9, 22, 15, 22), ORO[0])
        d.rectangle((9, 0, 15, 6), BLANCO); d.line((9, 6, 15, 6), ORO[0]); d.line((12, 0, 15, 0), ORO[0])
    def despues(d):
        d.line((26, 4, 26, 46), ORO[1], 2); d.polygon([(24, 6), (26, 0), (28, 6)], c("e8e8f0"))
    return figura(c("e0b090"), c("c8a060"), "corto", BLANCO, BLANCO2, c("e0dcd4"), ORO[1], ojos=c("3a5a8a"), extra=extra, despues=despues)

MAR_P = c("e0b090"); MAR_PELO = c("d8d0c0")

def marcus_mapa(manchado=False):
    """Marcus: traje blanco impecable, corbata roja, pelo plateado peinado hacia atrás."""
    def extra(d, dy):
        d.line((5, 11, 5, 16), c("8a1a1a"))
        if manchado:
            d.point((3, 13), c("3a3434")); d.point((6, 15), c("6a1a1a")); d.point((4, 17), c("3a3434"))
    return pf(MAR_P, MAR_PELO, "corto", BLANCO, BLANCO2, c("e8e4dc"), c("c8c0b0"), ojo=c("3a3a44"), extra=extra)

def marcus_combate():
    def extra(d):
        d.line((15, 17, 15, 30), c("8a1a1a"))
        d.polygon([(11, 17), (15, 17), (15, 22)], c("c8c0b0"))
        d.rectangle((9, 3, 15, 4), MAR_PELO)
    def despues(d):
        d.point((19, 19), ORO[0]); d.point((20, 19), ORO[2])                                 # prendedor del sol
        d.line((5, 30, 1, 34), MAR_P)                                                         # mano abierta, ofreciendo
    return figura(MAR_P, MAR_PELO, "corto", BLANCO, BLANCO2, c("e8e4dc"), c("c8c0b0"), ojos=c("3a3a44"), extra=extra, despues=despues)

def marcus_rodillas_mapa():
    import arte_valle
    img = arte_valle.de_rodillas_mapa(marcus_mapa(True))
    d = ImageDraw.Draw(img)
    d.rectangle((3, 22, 12, 23), c("d6d0c4"))
    return img

def retrato_olmo():
    def det(d):
        d.rectangle((8, 6, 40, 10), c("d8b860")); d.rectangle((14, 2, 34, 6), c("c8a850"))
    return retrato_simple(c("c08a60"), c("e8e4dc"), c("5a7a4a"), c("4a6a3a"), c("2a3a2a"), c("3a5a2a"), "triste", "sonrisa", det, False, True)

def retrato_elite():
    def det(d):
        d.rectangle((20, 40, 28, 44), ORO[0])
    return retrato_simple(c("e8c0a0"), c("c8a060"), c("e8e0d0"), c("c8c0b0"), c("8ac0e8"), c("3a6a9a"), "enojo", "seria", det)

def retrato_elite_mujer():
    def det(d):
        d.rectangle((8, 4, 40, 8), c("f8f0e0")); d.point((34, 26), ORO[0])
    return retrato_simple(c("f0cca8"), c("e0c070"), c("a8d0f0"), c("88b0d0"), c("8ac0e8"), c("3a6a9a"), "fina", "seria", det, True)

def retrato_guardia_alba():
    def det(d):
        d.rectangle((11, 6, 36, 16), BLANCO); d.line((11, 16, 36, 16), ORO[0]); d.line((22, 2, 26, 2), ORO[0])
    return retrato_simple(c("e0b090"), c("c8a060"), BLANCO, BLANCO2, c("8ac0e8"), c("3a5a8a"), "recta", "seria", det)

def retrato_nino_cuspide():
    return retrato_simple(c("f0cca8"), c("6a4a2a"), c("ffffff"), c("d8d8e0"), c("8ac0e8"), c("3a6a9a"), "fina", "sonrisa")

def retrato_sirviente():
    def det(d):
        d.line((14, 40, 34, 40), c("8a96a8")); d.point((24, 40), c("ff4a4a"))
    return retrato_simple(c("b88a68"), c("3a3430"), c("6a6e74"), c("4e5258"), c("1a1e24"), c("3a2a1a"), "triste", "seria", det, False, True)

def generar_personas():
    for nombre, f in (("ciudadano_cuspide_mapa", ciudadano_mapa), ("ciudadana_cuspide_mapa", ciudadana_mapa),
                      ("nino_cuspide_mapa", nino_cuspide_mapa), ("olmo_mapa", olmo_mapa), ("sirviente_mapa", sirviente_mapa),
                      ("guardia_alba_mapa", guardia_alba_mapa), ("guardia_alba_combate", guardia_alba_combate),
                      ("marcus_mapa", marcus_mapa), ("marcus_combate", marcus_combate),
                      ("marcus_rodillas_mapa", marcus_rodillas_mapa)):
        guardar(f(), f"personajes/{nombre}.png")
    for nombre, f in (("olmo", retrato_olmo), ("elite", retrato_elite), ("elite_mujer", retrato_elite_mujer),
                      ("guardia_alba", retrato_guardia_alba), ("nino_cuspide", retrato_nino_cuspide), ("sirviente", retrato_sirviente)):
        guardar(f(), f"retratos/{nombre}.png")


# ---------------------------------------------------------------------------
# CRIATURAS
# ---------------------------------------------------------------------------
# ------------------------------------------------ ECO CRISTALINO (humanoide de cuarzo)
EC = c("bfe6f0"); EC2 = c("8ac0d4"); EC3 = c("e8fbff"); EC_P = c("6a7a86")
def eco_base(d, img):
    P(d, [(24, 40), (30, 40), (30, 60), (24, 60)], EC_P); P(d, [(34, 40), (40, 40), (40, 60), (34, 60)], EC_P)   # piernas de piedra
    P(d, [(22, 20), (42, 20), (44, 42), (20, 42)], EC_P)                                     # torso
    P(d, [(26, 6), (38, 6), (40, 18), (24, 18)], EC_P)                                       # cabeza
    P(d, [(20, 22), (8, 30), (4, 44), (10, 46), (14, 34), (22, 30)], EC)                     # brazo de cuarzo
    P(d, [(44, 22), (56, 28), (62, 42), (56, 46), (50, 34), (42, 30)], EC)
    P(d, [(28, 2), (32, -2), (36, 2), (34, 8), (30, 8)], EC)                                 # cresta de cristal
    P(d, [(22, 20), (18, 14), (24, 16)], EC); P(d, [(42, 20), (46, 14), (40, 16)], EC)

def eco_det(d, img):
    d.line((6, 44, 14, 30), EC3); d.line((58, 44, 50, 30), EC3)
    d.rectangle((28, 11, 30, 13), c("4ae0ff")); d.rectangle((34, 11, 36, 13), c("4ae0ff"))
    for (x, y) in ((26, 26), (36, 30), (30, 36)):
        P(d, [(x, y), (x + 3, y - 4), (x + 5, y)], EC2)
    d.point((31, 0), c("ffffff")); d.point((10, 36), c("ffffff")); d.point((55, 36), c("ffffff"))

# ------------------------------------------------ GÁRGOLA DE ASFALTO (alada, pesada, de asfalto)
GA = c("4a4a52"); GA2 = c("34343c"); GA3 = c("6a6a74"); GA_L = c("e8c84a")
def gargola_base(d, img):
    P(d, [(4, 10), (20, 22), (24, 36), (12, 34), (2, 24)], GA2)                             # ala lejana
    P(d, [(16, 46), (24, 46), (24, 60), (16, 60)], GA2); P(d, [(36, 46), (44, 46), (44, 60), (36, 60)], GA2)
    P(d, [(14, 30), (22, 22), (40, 22), (48, 30), (48, 48), (14, 48)], GA)                   # cuerpo rechoncho
    P(d, [(36, 10), (46, 6), (56, 10), (58, 20), (52, 26), (40, 26), (36, 18)], GA)          # cabeza
    P(d, [(38, 8), (36, 0), (42, 6)], GA3); P(d, [(52, 8), (56, 0), (56, 9)], GA3)          # cuernos
    P(d, [(8, 50), (14, 44), (18, 50)], GA)                                                  # cola
    P(d, [(22, 30), (16, 12), (24, 2), (30, 8), (34, 4), (38, 14), (36, 30)], GA3)           # ala cercana, abierta hacia arriba

def gargola_det(d, img):
    d.line((24, 28, 20, 12), GA2); d.line((28, 28, 28, 8), GA2); d.line((33, 28, 35, 8), GA2)   # nervios del ala
    d.rectangle((44, 13, 46, 15), GA_L); d.rectangle((50, 13, 52, 15), GA_L)                # ojos amarillos
    d.line((44, 21, 54, 21), c("1a1a1e"))
    for x in range(16, 46, 6):
        d.line((x, 40, x + 3, 40), c("e8e0c0"))                                              # líneas de la carretera
    for (x, y) in ((20, 34), (30, 28), (40, 44)):
        d.point((x, y), GA3)

# ------------------------------------------------ DEMONIO DE VAPOR (calderas, tubos y vapor)
DV = c("c8643a"); DV2 = c("9a4a2a"); DV3 = c("e88a4a"); DV_M = c("6a6a72")
def demonio_base(d, img):
    P(d, [(18, 44), (26, 44), (24, 60), (16, 60)], DV2); P(d, [(38, 44), (46, 44), (48, 60), (40, 60)], DV2)
    P(d, [(16, 22), (48, 22), (52, 38), (46, 48), (18, 48), (12, 38)], DV)                   # caldera
    P(d, [(24, 6), (40, 6), (44, 20), (20, 20)], DV)                                         # cabeza
    P(d, [(22, 8), (14, 0), (24, 4)], DV3); P(d, [(42, 8), (50, 0), (40, 4)], DV3)          # cuernos de vapor
    P(d, [(12, 26), (4, 34), (6, 44), (12, 40), (16, 32)], DV2)                              # brazos
    P(d, [(52, 26), (60, 34), (58, 44), (52, 40), (48, 32)], DV2)

def demonio_det(d, img):
    d.ellipse((24, 28, 40, 42), c("3a1a10")); d.ellipse((27, 31, 37, 39), c("ffb04a")); d.ellipse((29, 33, 35, 37), c("fff0a0"))   # horno
    d.rectangle((26, 12, 29, 14), c("fff0a0")); d.rectangle((35, 12, 38, 14), c("fff0a0"))
    d.line((26, 17, 38, 17), c("3a1a10"))
    for x in (18, 46):
        d.rectangle((x - 2, 18, x + 1, 24), DV_M)
    for (x, y, r) in ((14, 12, 4), (50, 10, 5), (8, 20, 3), (56, 22, 3)):
        d.ellipse((x - r, y - r, x + r, y + r), (240, 240, 245, 200))                       # vapor

# ------------------------------------------------ HERALDO DEL ALBA (humanoide dorado con alas de luz)
HE = c("f0c84a"); HE2 = c("c89a2a"); HE3 = c("fff2a8"); HE_B = c("ffffff")
def heraldo_base(d, img):
    P(d, [(4, 8), (24, 22), (22, 40), (6, 34), (0, 20)], (255, 240, 180, 255))               # alas de luz
    P(d, [(60, 8), (40, 22), (42, 40), (58, 34), (63, 20)], (255, 240, 180, 255))
    P(d, [(26, 42), (31, 42), (30, 60), (24, 60)], HE2); P(d, [(33, 42), (38, 42), (40, 60), (34, 60)], HE2)
    P(d, [(22, 20), (42, 20), (44, 44), (20, 44)], HE)                                       # túnica de oro
    P(d, [(26, 6), (38, 6), (40, 18), (24, 18)], HE)                                         # cabeza sin rostro
    P(d, [(20, 22), (12, 34), (16, 38), (24, 28)], HE); P(d, [(44, 22), (52, 34), (48, 38), (40, 28)], HE)

def heraldo_det(d, img):
    d.ellipse((22, -2, 42, 8), outline=HE_B)                                                 # aureola
    d.rectangle((27, 11, 37, 13), HE_B)                                                      # visor de luz (sin ojos)
    d.line((32, 20, 32, 44), HE2); d.line((22, 32, 42, 32), HE3)
    for k in range(7):
        a = math.pi * (k / 6)
        d.point((32 + int(math.cos(a) * 28), 30 - int(math.sin(a) * 26)), HE3)
    d.point((14, 36), HE_B); d.point((50, 36), HE_B)

def generar_criaturas():
    g.criatura("eco_cristalino", eco_base, eco_det, EC3)
    g.criatura("gargola_de_asfalto", gargola_base, gargola_det, GA3)
    g.criatura("demonio_de_vapor", demonio_base, demonio_det, DV3)
    g.criatura("heraldo_del_alba", heraldo_base, heraldo_det, HE3)


# ---------------------------------------------------------------------------
# FONDOS DE COMBATE
# ---------------------------------------------------------------------------
def fondo_cuspide():
    """Cúspide: cielo azul de verdad, nubes debajo, mármol y la Aguja a lo lejos."""
    rng = random.Random(651)
    hz = 108
    cielo = nuevo(W, H)
    gradiente(cielo, (0, 0, W, hz + 12), [CIELO[0], CIELO[1], CIELO[2], CIELO[3], CIELO[4]])
    d = ImageDraw.Draw(cielo)
    d.ellipse((392, 18, 424, 50), c("fff2b0")); d.ellipse((398, 24, 418, 44), c("fffbe0"))
    nubes = g.nubes_capa(rng, [(255, 255, 255, 200), (236, 244, 252, 180), (220, 232, 246, 160)], n=16)
    lejos = nuevo(W, H)
    d = ImageDraw.Draw(lejos)
    d.rectangle((0, hz - 8, W, hz + 6), NUBE[1])
    for x in range(0, W, 30):
        d.ellipse((x - 10, hz - 18, x + 30, hz + 2), NUBE[0])
    medio = nuevo(W, H)
    d = ImageDraw.Draw(medio)
    d.polygon([(226, 0), (244, 0), (250, hz - 30), (220, hz - 30)], MARMOL[0])               # la Aguja
    d.polygon([(235, 0), (244, 0), (250, hz - 30), (235, hz - 30)], MARMOL[1])
    d.rectangle((190, hz - 30, 280, hz + 4), MARMOL[0]); d.rectangle((190, hz - 30, 280, hz - 27), ORO[0])
    for x in range(196, 280, 10):
        d.rectangle((x, hz - 24, x + 4, hz + 2), MARMOL[2])
    for x in (40, 110, 360, 430):                                                             # cipreses podados
        d.ellipse((x - 6, hz - 34, x + 6, hz + 2), SETO[0]); d.ellipse((x - 3, hz - 30, x + 1, hz - 20), SETO[2])
    suelo = nuevo(W, H)
    def det(d):
        for y in range(hz + 8, H, 18):
            d.line((0, y, W, y), MARMOL[3])
        for x in range(0, W, 36):
            d.line((x, hz + 8, x - 30, H), MARMOL[3])
        d.line((0, hz + 60, W, hz + 60), ORO[0])
    suelo_propio(suelo, rng, hz, MARMOL[0], MARMOL[3], MARMOL[2], det,
                 (c("b8b0a0"), (MARMOL[1], MARMOL[2]), [MARMOL[0], MARMOL[1], ORO[0]], None))
    return cielo, nubes, lejos, medio, suelo, []

def fondo_trono():
    """La sala del trono de la Aguja: mármol negro, columnas y el ventanal al cielo."""
    rng = random.Random(652)
    hz = 108
    cielo = nuevo(W, H, SALA[2])
    d = ImageDraw.Draw(cielo)
    gradiente(cielo, (140, 10, 340, hz - 10), [CIELO[1], CIELO[2], CIELO[3], NUBE[1]])
    d = ImageDraw.Draw(cielo)
    d.rectangle((136, 6, 344, 10), ORO[0]); d.rectangle((136, hz - 10, 344, hz - 6), ORO[0])
    for x in (136, 204, 272, 340):
        d.rectangle((x, 6, x + 4, hz - 6), ORO[1])
    nubes = g.nubes_capa(rng, [(255, 250, 230, 40), (255, 240, 200, 30)], n=10)              # polvo dorado en la luz
    lejos = nuevo(W, H)
    d = ImageDraw.Draw(lejos)
    for x in (30, 90, 380, 440):
        d.rectangle((x, 0, x + 22, hz + 6), MARMOL[0]); d.rectangle((x + 16, 0, x + 22, hz + 6), MARMOL[3])
        d.rectangle((x - 3, 0, x + 25, 6), ORO[0])
    medio = nuevo(W, H)
    d = ImageDraw.Draw(medio)
    d.rectangle((214, hz - 40, 266, hz + 6), MARMOL[2]); d.ellipse((206, hz - 70, 274, hz - 20), ORO[0])   # el trono vacío
    d.ellipse((216, hz - 60, 264, hz - 30), ORO[2]); d.rectangle((222, hz - 34, 258, hz - 6), ROJO_A)
    suelo = nuevo(W, H)
    def det(d):
        d.polygon([(200, hz + 6), (280, hz + 6), (330, H), (150, H)], ROJO_A)                 # alfombra roja
        d.line((200, hz + 6, 150, H), ORO[0]); d.line((280, hz + 6, 330, H), ORO[0])
        for _ in range(30):
            d.point((rng.randrange(W), rng.randrange(hz + 10, H)), SALA[3])
    suelo_propio(suelo, rng, hz, SALA[0], SALA[2], SALA[1], det,
                 (c("1a161e"), (SALA[1], SALA[3]), [SALA[0], SALA[1], ORO[1]], None))
    return cielo, nubes, lejos, medio, suelo, []


# ---------------------------------------------------------------------------
# ILUSTRACIONES: la llegada, el clímax y los dos finales (480x270, como la intro)
# ---------------------------------------------------------------------------
def criatura_png(nombre):
    ruta = os.path.join(g.ARTE, "criaturas", nombre + ".png")
    return Image.open(ruta).convert("RGBA")

def pegar_criatura(img, nombre, x, y_pies, k=1, flip=False, tinte=None):
    spr = criatura_png(nombre)
    if flip:
        spr = spr.transpose(Image.FLIP_LEFT_RIGHT)
    if tinte:
        spr = g.tintar(spr, tinte[0], tinte[1])
    g.pegar(img, spr, x, y_pies + (64 - 61) * k, k=k)

def pan_figura(mayor=False):
    """Pan de pie (la figura del combate). Mayor: el pelo un poco más largo."""
    img = g.pan_combate()
    if mayor:
        img = img.copy()
        px = img.load()
        for y in range(img.height - 1, 0, -1):          # el pelo baja un par de píxeles
            for x in range(img.width):
                if px[x, y][3] == 0 and px[x, y - 1][:3] == (16, 16, 22) and y < img.height // 3:
                    px[x, y] = px[x, y - 1]
    return img

def silueta_luz(spr, col, borde):
    """Silueta oscura con un borde de luz (para que se lea la forma contra el fondo)."""
    return contorno(g.silueta(spr, col), borde)

def colinas(img, y, col, rng, alto=20):
    d = ImageDraw.Draw(img)
    pts = [(0, H)]
    for x in range(0, W + 40, 40):
        pts.append((x, y - rng.randint(0, alto)))
    pts.append((W, H))
    d.polygon(pts, col)

def escena_llegada():
    """Pan sale del ascensor y ve, por primera vez, un cielo azul."""
    rng = random.Random(661)
    img = nuevo(W, H)
    gradiente(img, (0, 0, W, 190), [CIELO[0], CIELO[1], CIELO[2], CIELO[3], CIELO[4]])
    d = ImageDraw.Draw(img)
    d.ellipse((360, 30, 400, 70), c("fff2b0")); d.ellipse((368, 38, 392, 62), c("fffbe0"))
    for (x, y) in ((40, 50), (150, 30), (250, 60)):
        g.nube(d, x, y, NUBE[3], NUBE[2])
    d.rectangle((0, 170, W, 200), NUBE[1])
    for x in range(-20, W, 50):
        d.ellipse((x, 160, x + 70, 196), NUBE[0])
    d.polygon([(230, 30), (250, 30), (258, 160), (222, 160)], MARMOL[0]); d.polygon([(240, 30), (250, 30), (258, 160), (240, 160)], MARMOL[1])
    d.ellipse((234, 34, 246, 46), ORO[0])
    d.rectangle((150, 150, 330, 200), MARMOL[0]); d.rectangle((150, 150, 330, 154), ORO[0])
    for x in range(158, 330, 14):
        d.rectangle((x, 158, x + 5, 198), MARMOL[2])
    d.rectangle((0, 200, W, H), MARMOL[0])
    for x in range(0, W, 24):
        d.line((x, 200, x - 40, H), MARMOL[3])
    d.line((0, 200, W, 200), ORO[0])
    sil = silueta_luz(pan_figura(), c("1a1e2a"), c("b6dcf8"))
    g.pegar(img, sil, 130, 262, k=2)
    d = ImageDraw.Draw(img)
    d.rectangle((60, 120, 92, 262), c("6a7078")); d.rectangle((64, 126, 88, 262), c("1a1e24"))     # puerta del ascensor
    _ = rng
    return img

def escena_climax():
    """Marcus de rodillas en la sala destrozada, el traje manchado. Pan de pie frente a él."""
    img = nuevo(W, H, SALA[2])
    gradiente(img, (150, 10, 330, 120), [CIELO[1], CIELO[2], CIELO[3], NUBE[1]])
    d = ImageDraw.Draw(img)
    d.rectangle((146, 6, 334, 10), ORO[0]); d.rectangle((146, 118, 334, 122), ORO[0])
    for x in (146, 236, 330):
        d.rectangle((x, 6, x + 4, 122), ORO[1])
    d.line((180, 20, 210, 70), c("e8f4fc")); d.line((210, 70, 196, 110), c("e8f4fc"))           # vidrio rajado
    for x in (30, 400):
        d.rectangle((x, 0, x + 40, 200), MARMOL[0]); d.rectangle((x + 30, 0, x + 40, 200), MARMOL[3])
    d.polygon([(400, 120), (440, 110), (430, 200), (396, 200)], SALA[2])                         # columna rota
    d.rectangle((0, 200, W, H), SALA[0])
    d.polygon([(200, 200), (280, 200), (330, H), (150, H)], ROJO_A)
    rng = random.Random(662)
    for _ in range(26):
        x, y = rng.randrange(W), rng.randrange(204, H)
        d.polygon([(x, y), (x + 6, y - 4), (x + 10, y)], rng.choice(MARMOL[:4]))
    marcus = g.figura(MAR_P, MAR_PELO, "corto", BLANCO, BLANCO2, c("e8e4dc"), c("c8c0b0"), ojos=c("3a3a44"))
    rod = nuevo(32, 48)
    rod.alpha_composite(marcus.crop((0, 0, 32, 32)), (0, 10))
    dr = ImageDraw.Draw(rod)
    dr.rectangle((8, 40, 24, 45), c("e8e4dc")); dr.rectangle((6, 44, 11, 47), c("c8c0b0")); dr.rectangle((21, 44, 26, 47), c("c8c0b0"))
    for (x, y, col) in ((10, 22, c("3a3434")), (13, 28, c("7a1a1a")), (18, 24, c("3a3434")), (12, 36, c("5a2a2a")), (20, 30, c("3a3434"))):
        dr.point((x, y), col); dr.point((x + 1, y), col)
    dr.line((18, 7, 20, 7), c("7a1a1a"))                                                          # sangre en la boca (sonríe)
    g.pegar(img, rod, 300, 236, k=3)
    pan = silueta_luz(pan_figura(), c("0e0c12"), c("86c2f2"))
    g.pegar(img, pan, 170, 252, k=3)
    return img

def escena_final_a_valle():
    """Final A: Kael manda caravanas de semillas y madera desde el valle."""
    rng = random.Random(671)
    img = nuevo(W, H)
    gradiente(img, (0, 0, W, 150), [c("e8a86a"), c("f0c890"), c("f4e0b8"), c("dce8e0")])
    colinas(img, 150, c("7a9a6a"), rng, 24)
    colinas(img, 175, c("5a8a4a"), rng, 14)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 200, W, H), c("6a9a4a"))
    d.polygon([(0, 230), (W, 205), (W, 222), (0, 250)], c("a88a5a"))                             # camino
    import arte_valle
    for (x, y) in ((260, 230), (360, 220)):
        d.rectangle((x, y - 26, x + 56, y - 6), c("8a6a3a")); d.rectangle((x, y - 30, x + 56, y - 26), c("c8a868"))
        for k in range(4):
            d.ellipse((x + 4 + k * 13, y - 40, x + 14 + k * 13, y - 28), c("6aa84a"))             # plantines
        d.ellipse((x + 4, y - 10, x + 16, y + 2), c("3a2a1a")); d.ellipse((x + 40, y - 10, x + 52, y + 2), c("3a2a1a"))
        d.line((x + 56, y - 16, x + 76, y - 18), c("5a3a22"), 2)
    g.pegar(img, arte_valle.kael_combate(), 150, 244, k=3)
    g.pegar(img, arte_valle.aldeano_mapa(), 330, 238, k=3)
    return img

def escena_final_a_integracion():
    """Final A: los de Bastión y el Sumidero salen afuera; los Gatos y las Bestias Blancas ayudan."""
    rng = random.Random(672)
    img = nuevo(W, H)
    gradiente(img, (0, 0, W, 160), [c("8ab0c8"), c("a8c8d8"), c("c8dce4"), c("e0e8e4")])
    g.skyline(img, 170, c("8a7a6a"), rng, (30, 80), (16, 36))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 190, W, H), c("8a8070"))
    for _ in range(18):
        x, y = rng.randrange(W), rng.randrange(196, H)
        d.rectangle((x, y, x + rng.randint(6, 16), y + rng.randint(4, 8)), c("6a5a4a"))
    d.rectangle((300, 160, 360, 200), c("5a6a7a")); d.rectangle((306, 166, 354, 194), c("8ac8e8"))  # filtro de agua
    d.line((330, 194, 330, 220), c("8ac8e8"), 3)
    pegar_criatura(img, "bestia_blanca", 230, 236, k=2)
    pegar_criatura(img, "gato_mutado", 110, 250, k=2)
    for (x, y, col) in ((60, 240, c("8a5a3a")), (170, 246, c("3a6a8a")), (400, 242, c("a83a3a"))):
        persona = g.persona_frente(c("c8966e"), c("2a1a10"), "corto", col, oscurecer(col, 0.8), c("3a3430"), c("221c18"))
        g.pegar(img, persona, x, y, k=3)
    return img

def escena_final_a_cuspide():
    """Final A: la élite de Cúspide baja por los ascensores de cristal a trabajar la tierra."""
    rng = random.Random(673)
    img = nuevo(W, H)
    gradiente(img, (0, 0, W, 192), [CIELO[1], CIELO[2], CIELO[3], c("d8e8d0")])
    d = ImageDraw.Draw(img)
    for x in (80, 380):                                                                           # tubos de cristal
        d.rectangle((x, 0, x + 30, 200), (190, 230, 250, 180)); d.rectangle((x, 0, x + 2, 200), ORO[1]); d.rectangle((x + 28, 0, x + 30, 200), ORO[1])
        d.rectangle((x + 4, 120, x + 26, 160), c("6a7078"))
    d.rectangle((0, 190, W, H), TIERRA[0])
    for y in range(196, H, 12):
        d.line((0, y, W, y), TIERRA[1])
        for x in range(10 + (y % 24), W, 26):
            d.line((x, y, x, y - 5), c("6aa84a")); d.point((x - 1, y - 5), c("8ac86a"))
    for (x, y, f) in ((170, 244, ciudadano_mapa), (240, 250, ciudadana_mapa), (310, 246, ciudadano_mapa)):
        g.pegar(img, f(), x, y, k=3)
    d = ImageDraw.Draw(img)
    for x in (178, 318):
        d.line((x + 14, 214, x + 20, 244), c("8a6a4a"), 2); d.rectangle((x + 16, 242, x + 24, 246), c("9a9aa2"))  # palas
    _ = rng
    return img

def escena_final_a_amanecer():
    """Final A: Pan, mayor, en una colina con sus criaturas. El cielo negro se aclara: un amanecer azul."""
    rng = random.Random(674)
    img = nuevo(W, H)
    gradiente(img, (0, 0, W, 200), [c("1a2a4a"), c("2a4a7a"), c("4a7ab0"), c("8ab8e0"), c("f0c890"), c("ffe0a0")])
    d = ImageDraw.Draw(img)
    d.ellipse((210, 160, 270, 220), c("fff0b0"))
    for k in range(10):
        a = math.pi + k * math.pi / 9
        d.line((240 + math.cos(a) * 40, 190 + math.sin(a) * 40, 240 + math.cos(a) * 140, 190 + math.sin(a) * 140), (255, 240, 190, 90), 2)
    colinas(img, 200, c("3a4a3a"), rng, 16)
    d = ImageDraw.Draw(img)
    d.ellipse((120, 196, 360, 300), c("2a3a2a"))
    pan = silueta_luz(pan_figura(True), c("101418"), c("ffe0a0"))
    g.pegar(img, pan, 240, 216, k=2)
    for (nombre, x, y, k, fl) in (("gato_mutado", 196, 222, 1, False), ("lobo_de_ceniza", 290, 226, 1, True),
                                  ("espectro_sonico", 150, 214, 1, False), ("bestia_blanca", 330, 232, 1, True),
                                  ("caballero_de_neon", 120, 236, 1, False), ("aves_negras", 360, 206, 1, True)):
        pegar_criatura(img, nombre, x, y, k=k, flip=fl, tinte=(c("101418"), 0.82))
    return img

def escena_final_b_valle():
    """Final B: el valle sin Kael. Invernaderos quemados; la gente, escoltada a los túneles."""
    rng = random.Random(681)
    img = nuevo(W, H)
    gradiente(img, (0, 0, W, 160), [c("1a1c24"), c("2a2c34"), c("3a3a42"), c("4a4a50")])
    colinas(img, 160, c("2a2a2e"), rng, 20)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 190, W, H), c("3a3634"))
    for x in (60, 300):                                                                            # invernaderos quemados
        d.polygon([(x, 190), (x + 30, 150), (x + 60, 190)], c("1a1a1a"))
        for k in range(0, 60, 10):
            d.line((x + k, 190, x + 30, 150), c("4a4a4a"))
        d.line((x + 10, 140, x + 20, 100), (90, 90, 96, 160), 6)
    d.rectangle((400, 150, 470, 210), c("12141a")); d.rectangle((410, 160, 460, 210), c("06080a"))   # boca del túnel
    for (x, col) in ((200, c("6a6e74")), (240, c("6a6e74")), (280, c("6a6e74"))):
        g.pegar(img, g.tintar(g.persona_frente(c("b88a68"), c("2a2220"), "corto", col, oscurecer(col, 0.8), c("4a4e54"), c("22262a"), encorvado=True), c("2a2a3a"), 0.3), x, 238, k=3)
    import arte_fortaleza
    g.pegar(img, g.tintar(arte_fortaleza.soldado_mapa(), c("1a1a2a"), 0.3), 340, 240, k=3)
    return img

def escena_final_b_subyugacion():
    """Final B: los monstruos de Pan, con armaduras pesadas, patrullan Neón y la Fortaleza."""
    rng = random.Random(682)
    img = nuevo(W, H)
    gradiente(img, (0, 0, W, 170), [c("0e0c18"), c("1a1630"), c("2a2240")])
    g.skyline(img, 190, c("1a1626"), rng, (40, 110), (20, 44), ventanas=c("3a8aaa"))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 190, W, H), c("16141e"))
    for x in range(0, W, 40):
        d.line((x, 196, x + 20, 196), c("2a2a3a"))
    for (nombre, x, k) in (("lobo_de_ceniza", 140, 2), ("bestia_blindada", 320, 2)):
        pegar_criatura(img, nombre, x, 248, k=k, tinte=(c("20202a"), 0.45))
    d = ImageDraw.Draw(img)
    for (x, y) in ((112, 170), (300, 172)):                                                       # armaduras y collares
        d.rectangle((x, y, x + 60, y + 10), c("4a4a56")); d.point((x + 30, y + 5), c("ff3a3a"))
    for (x, y) in ((140, 160), (330, 150)):
        d.ellipse((x, y, x + 6, y + 6), c("ff3a3a"))
    return img

def escena_final_b_trono():
    """Final B: la silueta de Pan, sentado en el trono de Marcus. La élite le sirve, aterrorizada."""
    img = fondo_trono()[0].copy()
    d = ImageDraw.Draw(img)
    d.rectangle((0, 140, W, H), SALA[0])
    d.polygon([(200, 140), (280, 140), (330, H), (150, H)], ROJO_A)
    d.ellipse((196, 40, 284, 128), ORO[1]); d.rectangle((210, 80, 270, 160), MARMOL[3])
    d.rectangle((214, 96, 266, 150), ROJO_A2)
    pan = g.silueta(pan_figura(True), c("060608"))
    sentado = nuevo(pan.width, pan.height)
    sentado.alpha_composite(pan.crop((0, 0, pan.width, pan.height * 2 // 3)), (0, pan.height // 6))
    ds = ImageDraw.Draw(sentado)
    w, hh = pan.width, pan.height
    ds.rectangle((w // 4, hh * 5 // 6 - 3, w * 3 // 4, hh * 5 // 6), c("060608"))
    ds.rectangle((w // 4, hh * 5 // 6, w // 4 + 4, hh - 1), c("060608")); ds.rectangle((w * 3 // 4 - 4, hh * 5 // 6, w * 3 // 4, hh - 1), c("060608"))
    g.pegar(img, contorno(sentado, c("86c2f2")), 240, 166, k=2)
    for (x, f) in ((110, ciudadano_mapa), (370, ciudadana_mapa)):
        g.pegar(img, g.tintar(f(), c("2a2a3a"), 0.4), x, 250, k=3)
    return img

def escena_final_b_rostro():
    """Final B: primer plano de Pan, ojos vacíos, apretando el collar de su madre frente al ventanal."""
    img = nuevo(W, H, c("0a0a10"))
    gradiente(img, (300, 20, 470, 200), [c("3a4458"), c("4a5468"), c("5a6070"), c("6a6a70")])
    d = ImageDraw.Draw(img)
    d.rectangle((296, 16, 474, 20), ORO[3]); d.rectangle((296, 200, 474, 204), ORO[3]); d.rectangle((384, 16, 388, 204), ORO[3])
    d.rectangle((300, 170, 470, 200), c("4a4a4a"))
    cara = g.pan_hd()
    capa = nuevo(96, 96)
    dc = ImageDraw.Draw(capa)
    for cx in (37, 58):
        dc.rectangle((cx - 7, 40, cx + 7, 52), (10, 10, 16, 140))                                 # ojeras hundidas
    cara.alpha_composite(capa)
    dc = ImageDraw.Draw(cara)
    for cx in (37, 58):
        dc.line((cx - 2, 47, cx + 2, 47), c("2a6a4a"))                                            # sin brillo
    cara = g.tintar(cara, c("4a5a8a"), 0.35)
    g.pegar(img, cara, 150, 250, k=2)
    d = ImageDraw.Draw(img)
    d.line((168, 250, 184, 214), c("c8c8d0")); d.line((196, 250, 184, 214), c("c8c8d0"))          # la cadena del collar
    d.polygon([(178, 208), (184, 200), (190, 208), (184, 220)], c("9a6ad8")); d.point((183, 206), c("e0c8ff"))
    return img

ESCENAS_CUSPIDE = [("cuspide_llegada", escena_llegada), ("climax_marcus", escena_climax),
                   ("final_a_valle", escena_final_a_valle), ("final_a_integracion", escena_final_a_integracion),
                   ("final_a_cuspide", escena_final_a_cuspide), ("final_a_amanecer", escena_final_a_amanecer),
                   ("final_b_valle", escena_final_b_valle), ("final_b_subyugacion", escena_final_b_subyugacion),
                   ("final_b_trono", escena_final_b_trono), ("final_b_rostro", escena_final_b_rostro)]


def generar_tiles_cuspide():
    rng = random.Random(666)
    registro = {}
    g.armar_atlas(tiles_marmol(rng), "tiles/marmol.png", registro)
    return registro


def generar():
    generar_decorados()
    generar_personas()
    generar_criaturas()
    for nombre, escena in ESCENAS_CUSPIDE:
        guardar(escena(), f"cinematica/{nombre}.png")
