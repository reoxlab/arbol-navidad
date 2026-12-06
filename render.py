"""Compone el vídeo vertical con Pillow y lo codifica con FFmpeg."""

import argparse
from functools import lru_cache
from pathlib import Path
import subprocess
import tempfile
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pygments import lex
from pygments.lexers import PythonLexer
from pygments.styles import get_style_by_name

from arbol import (COPOS, FOCAL, PERIODO, adornos, brillo, construir_arbol, matriz_y,
                   nieve, preparar_nieve, proyectar, tronco)

RAIZ = Path(__file__).resolve().parent
SALIDA = RAIZ / "arbol-navidad-v100-9x16.mp4"
ANCHO, ALTO = 1080, 1920
FPS, DURACION = 30, 45
CARBON, VINO, ORO = "#131315", "#80001E", "#CCA757"
MARFIL, GRIS = "#FFF6E8", "#B5ABB3"
PUNTOS = construir_arbol()
TRONCO = tronco()
INDICES, COLORES, FRECUENCIAS, FASES = adornos()
NIEVE = preparar_nieve()
COORDENADAS = np.vstack((PUNTOS, TRONCO))


@lru_cache
def fuente(tamano, mono=False, peso="Bold"):
    """Devuelve una fuente de tamaño en píxeles, monoespaciada o Montserrat con el peso indicado."""
    if mono:
        return ImageFont.truetype("DejaVuSansMono.ttf", tamano)
    ruta = subprocess.check_output(
        ["fc-match", "-f", "%{file}", "Montserrat"], text=True).strip()
    letra = ImageFont.truetype(ruta, tamano)
    letra.set_variation_by_name(peso)
    return letra


def rotulo(lienzo, x, y, mensaje, tamano, color=MARFIL, mono=False):
    """Dibuja mensaje con anclaje superior izquierdo en x, y y tamaño en píxeles."""
    lienzo.text((x, y), mensaje, font=fuente(tamano, mono), fill=color, anchor="lt")


@lru_cache
def codigo():
    """Devuelve líneas de arbol.py segmentadas por color de sintaxis, con su número inicial.

    Se muestra desde la matriz hasta la construcción del cono para mantener la lectura en móvil.
    """
    lineas = (RAIZ / "arbol.py").read_text().splitlines()
    inicio = lineas.index("def matriz_y(theta):")
    fin = lineas.index("def proyectar(puntos, focal=FOCAL):")
    estilo = get_style_by_name("monokai")
    filas = [[]]
    for token, valor in lex("\n".join(lineas[inicio:fin]).replace("    ", "  "), PythonLexer()):
        color = estilo.style_for_token(token)["color"]
        for indice, parte in enumerate(valor.split("\n")):
            if indice:
                filas.append([])
            if parte:
                filas[-1].append((parte, "#" + color if color else MARFIL))
    return inicio + 1, filas[:-1]


def editor(lienzo, t):
    """Dibuja el editor con el código real que se escribe a tiempo t en segundos."""
    lienzo.rounded_rectangle((48, 416, 1032, 1584), radius=30, fill="#202222",
                             outline="#4B4146", width=2)
    lienzo.rounded_rectangle((48, 416, 1032, 510), radius=30, fill="#38242B")
    lienzo.rectangle((48, 465, 1032, 510), fill="#38242B")
    rotulo(lienzo, 78, 448, "arbol.py", 34, ORO, True)
    primero, filas = codigo()
    avance = min(len(filas) - 1, (t - 3.1) * 4.8)
    renglon = int(avance)
    mono = fuente(21, True)
    for i in range(max(0, renglon - 16), renglon + 1):
        y = 548 + (i - max(0, renglon - 16)) * 57
        rotulo(lienzo, 77, y, f"{primero + i:02d}", 21, GRIS, True)
        x = 124
        caracteres = sum(len(parte) for parte, _ in filas[i])
        restantes = int(caracteres * (avance - renglon)) if i == renglon else caracteres
        if avance == len(filas) - 1:
            restantes = caracteres
        for parte, color in filas[i]:
            tramo = parte[:restantes]
            if tramo:
                rotulo(lienzo, x, y, tramo, 21, color, True)
                x += mono.getlength(tramo)
            restantes -= len(tramo)
            if restantes <= 0:
                break
        if i == renglon and int(t * 3) % 2 == 0:
            lienzo.rectangle((x, y, x + 7, y + 23), fill=ORO)
    rotulo(lienzo, 70, 1660, "asin convierte la columna en ángulo" if t < 7 else
           "Nosotros rotamos de verdad", 40)
    rotulo(lienzo, 70, 1730, "El truco del reel de @pycodeai" if t < 7 else
           "Matriz de rotación Ry(θ)", 33, ORO)


@lru_cache
def glifo(caracter, tamano):
    """Devuelve la máscara de un carácter centrado en una celda de tamaño en píxeles."""
    mascara = Image.new("L", (tamano * 2, tamano * 2))
    ImageDraw.Draw(mascara).text((tamano, tamano), caracter, font=fuente(tamano, True),
                                fill=255, anchor="mm")
    return mascara


def estrella(imagen, x, y):
    """Dibuja una estrella dorada de caracteres con centro en x, y en píxeles."""
    lienzo = ImageDraw.Draw(imagen)
    vertices = []
    for i in range(10):
        angulo = i * np.pi / 5 - np.pi / 2
        radio = 62 if i % 2 == 0 else 25
        vertices.append((x + radio * np.cos(angulo), y + radio * np.sin(angulo)))
    mascara = Image.new("1", imagen.size)
    ImageDraw.Draw(mascara).polygon(vertices, fill=1)
    for px in range(int(x) - 64, int(x) + 65, 10):
        for py in range(int(y) - 64, int(y) + 65, 11):
            if mascara.getpixel((px, py)):
                rotulo(lienzo, px, py, "+", 18, "#FFE192", True)


def dibujar_arbol(imagen, t, cantidad, centro, base, escala_x, escala_y):
    """Rota a tiempo t en segundos y dibuja cantidad de puntos en sus coordenadas de pantalla.

    Centro y base están en píxeles y las escalas en píxeles por unidad del modelo.
    Los puntos lejanos se dibujan primero. Los adornos comparten la posición de su punto.
    """
    rotados = COORDENADAS @ matriz_y(2 * np.pi * t / PERIODO).T
    planos, profundidad = proyectar(rotados)
    luminosidad = brillo(t, FRECUENCIAS, FASES)
    posiciones = planos * (escala_x, -escala_y) + (centro, base)
    colores = np.clip(profundidad[:, None] * np.array([69, 198, 122]), 0, 255)
    colores[len(PUNTOS):] = np.clip(
        profundidad[len(PUNTOS):, None] * np.array([155, 96, 63]), 0, 255)
    colores[INDICES] = COLORES * ((0.20 + 0.80 * luminosidad) * profundidad[INDICES]
                                  .clip(0.7, 1.0))[:, None]
    colores = colores.astype(np.uint8)
    son_adornos = np.zeros(len(rotados), dtype=bool)
    son_adornos[INDICES] = True
    for i in np.argsort(rotados[:, 2])[::-1]:
        if cantidad <= i < len(PUNTOS):
            continue
        px, py = posiciones[i]
        adorno = son_adornos[i]
        tamano = round((27 if adorno else 20) * profundidad[i])
        caracter = "✦" if adorno else "·+*"[i % 3]
        imagen.paste(tuple(colores[i]), (int(px) - tamano, int(py) - tamano),
                     glifo(caracter, tamano))
    estrella(imagen, centro, base - 8 * escala_y)


def dibujar_nieve(lienzo, t):
    """Dibuja la nieve reciclada a tiempo t en segundos sobre el lienzo completo."""
    for i, (x, y) in enumerate(nieve(t, NIEVE)):
        px, py = x * ANCHO, y * ALTO
        radio = 1 + i % 4
        gris = 72 + i % 5 * 21
        lienzo.ellipse((px - radio, py - radio, px + radio, py + radio),
                       fill=(gris, gris, gris + 8))


@lru_cache
def fondo():
    """Devuelve el fondo carbón con un resplandor central en vino."""
    x = np.linspace(-1, 1, ANCHO)[None, :]
    y = np.linspace(-1, 1, ALTO)[:, None]
    luz = np.exp(-2.8 * (x * x + y * y))[:, :, None]
    pixeles = np.array([19, 19, 21]) + luz * np.array([24, 0, 11])
    return Image.fromarray(pixeles.astype(np.uint8))


@lru_cache
def simbolo():
    """Devuelve el símbolo de marca en RGBA ajustado al tamaño de la tarjeta."""
    imagen = Image.open(RAIZ / "assets" / "simbolo.png").convert("RGBA")
    imagen.thumbnail((245, 245), Image.Resampling.LANCZOS)
    return imagen


def fotograma(t):
    """Devuelve un fotograma RGB de 1080 × 1920 para t en segundos."""
    imagen = fondo().copy()
    lienzo = ImageDraw.Draw(imagen)
    dibujar_nieve(lienzo, t)
    if t >= 41:
        lienzo.rounded_rectangle((56, 405, 1024, 1480), radius=46, fill=VINO,
                                 outline=ORO, width=3)
        marca = simbolo()
        lienzo.ellipse((365, 495, 715, 845), fill=ORO)
        imagen.paste(marca, ((ANCHO - marca.width) // 2, 550), marca)
        for y, texto, tamano, color in [(912, "Ciencia y tecnología", 70, MARFIL),
                                        (1010, "sin humo", 80, MARFIL),
                                        (1220, "Suscríbete · @reoxlab", 42, ORO)]:
            letra = fuente(tamano)
            rotulo(lienzo, (ANCHO - letra.getlength(texto)) / 2, y, texto, tamano, color)
        return imagen
    rotulo(lienzo, 66, 154, "REOX LAB   /   NAVIDAD", 31, ORO, True)
    if 3.2 <= t < 11:
        rotulo(lienzo, 65, 256, "Del texto al espacio", 68)
        editor(lienzo, t)
        return imagen
    if t < 3.2:
        rotulo(lienzo, 64, 242, "Un árbol de Navidad,", 66)
        rotulo(lienzo, 64, 331, "hecho de matemáticas", 62)
        rotulo(lienzo, 66, 438, "35 líneas. Sin imágenes. Solo matemáticas.", 34, ORO)
        dibujar_arbol(imagen, t, len(PUNTOS), 540, 1580, 112, 125)
    elif t < 24:
        cantidad = min(len(PUNTOS), int((t - 11) / 3.5 * len(PUNTOS)))
        dibujar_arbol(imagen, t - 11, cantidad, 540, 1295, 119, 125)
        lienzo.rounded_rectangle((54, 1440, 1026, 1764), radius=26, fill="#201B22",
                                 outline=VINO, width=3)
        rotulo(lienzo, 80, 1466, f"Ry(θ)    θ = {((t - 11) * 24) % 360:05.1f}°", 32, ORO, True)
        matriz = matriz_y(2 * np.pi * (t - 11) / PERIODO)
        for i, fila in enumerate(matriz):
            rotulo(lienzo, 82, 1528 + i * 37,
                   "  ".join(f"{valor:+.2f}" for valor in fila), 26, MARFIL, True)
        rotulo(lienzo, 510, 1545, "x′ = x·f/(f + z)", 28, MARFIL, True)
        rotulo(lienzo, 510, 1584, "y′ = y·f/(f + z)", 28, MARFIL, True)
        punto = matriz @ PUNTOS[max(0, cantidad - 1) // 2]
        (px, py), _ = proyectar(punto)
        rotulo(lienzo, 510, 1626, f"f = {FOCAL:g}   P′ = ({px:+.2f}, {py:+.2f})",
               24, ORO, True)
        rotulo(lienzo, 80, 1693, f"{cantidad} puntos   ·   {COPOS} copos", 31, ORO, True)
    elif t < 34:
        rotulo(lienzo, 65, 247, "Luces en tres colores", 61)
        dibujar_arbol(imagen, t - 11, len(PUNTOS), 540, 1455, 136, 130)
        lienzo.rounded_rectangle((54, 1610, 1026, 1770), radius=26, fill="#201B22")
        rotulo(lienzo, 78, 1643, "b(t) = 0,5 + 0,5 sen(2πft + φᵢ)", 39, ORO, True)
        rotulo(lienzo, 80, 1705, "f entre 0,5 y 2 Hz según el adorno", 27)
    else:
        rotulo(lienzo, 64, 238, "3D de verdad", 82)
        rotulo(lienzo, 67, 345, "Rotación + proyección", 44, ORO)
        dibujar_arbol(imagen, t - 11, len(PUNTOS), 540, 1465, 115, 123)
        rotulo(lienzo, 67, 1620, f"{len(PUNTOS)} puntos · {COPOS} copos", 44)
        rotulo(lienzo, 67, 1690, f"1 vuelta en {PERIODO:g} s · 3 colores", 39, ORO)
    rotulo(lienzo, 66, 1810, "Simulado con Python", 27, GRIS, True)
    return imagen


def componer_musica(ruta):
    """Escribe música original en ruta como WAV PCM mono a 44,1 kHz, con fundidos."""
    tasa = 44100
    audio = np.zeros(tasa * DURACION)
    duracion_nota = 0.47
    tiempo = np.arange(int(tasa * 1.65)) / tasa
    acordes = [(60, 64, 67, 72), (57, 60, 64, 71), (53, 57, 60, 69), (55, 59, 62, 67)]
    for paso in range(int(DURACION / duracion_nota)):
        acorde = acordes[(paso // 8) % len(acordes)]
        nota = acorde[(0, 2, 1, 3, 2, 1, 3, 2)[paso % 8]] + 12
        hz = 440 * 2 ** ((nota - 69) / 12)
        campana = (np.sin(2 * np.pi * hz * tiempo)
                   + 0.22 * np.sin(2 * np.pi * 2.01 * hz * tiempo))
        campana *= (1 - np.exp(-160 * tiempo)) * np.exp(-4 * tiempo)
        inicio = int(paso * duracion_nota * tasa)
        longitud = min(len(campana), len(audio) - inicio)
        audio[inicio:inicio + longitud] += 0.12 * campana[:longitud]
    fundido = np.linspace(0, 1, tasa * 2)
    audio[:len(fundido)] *= fundido
    audio[-len(fundido):] *= fundido[::-1]
    with wave.open(str(ruta), "wb") as archivo:
        archivo.setparams((1, 2, tasa, 0, "NONE", "not compressed"))
        archivo.writeframes((audio * 32767).astype("<i2").tobytes())


def ensamblar(salida):
    """Codifica todos los fotogramas con audio y publica el MP4 en salida al terminar."""
    with tempfile.TemporaryDirectory(prefix=".render-", dir=salida.parent) as carpeta:
        musica = Path(carpeta) / "musica.wav"
        temporal = Path(carpeta) / "video.mp4"
        componer_musica(musica)
        comando = ["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                   "-s", f"{ANCHO}x{ALTO}", "-r", str(FPS), "-i", "pipe:0",
                   "-i", str(musica), "-c:v", "libx264", "-preset", "veryfast",
                   "-crf", "18", "-threads", "6", "-pix_fmt", "yuv420p",
                   "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(temporal)]
        with subprocess.Popen(comando, stdin=subprocess.PIPE) as proceso:
            for n in range(FPS * DURACION):
                proceso.stdin.write(fotograma(n / FPS).tobytes())
            proceso.stdin.close()
            if proceso.wait():
                raise subprocess.CalledProcessError(proceso.returncode, comando)
        temporal.replace(salida)


def main():
    """Lee la salida y el tiempo de previsualización opcional y escribe un MP4 o un PNG."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path)
    parser.add_argument("--fotograma", type=float, metavar="SEGUNDOS")
    args = parser.parse_args()
    if args.fotograma is None:
        ensamblar(args.salida or SALIDA)
    else:
        fotograma(args.fotograma).save(args.salida or RAIZ / "fotograma.png")


if __name__ == "__main__":
    main()
