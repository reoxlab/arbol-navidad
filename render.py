"""Compone el vídeo vertical 9:16 v1.1.0 con Pillow y lo codifica con FFmpeg."""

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
SALIDA = RAIZ / "arbol-navidad-9x16-v110.mp4"
RUTA_LOGO = RAIZ / "assets" / "logo-v2.png"
ANCHO, ALTO = 1080, 1920
FPS, DURACION = 30, 45
CARBON, VINO, ORO = "#131315", "#80001E", "#CCA757"
MARFIL, GRIS, BLANCO = "#FFF6E8", "#B5ABB3", "#FFFFFF"
PUNTOS = construir_arbol()
TRONCO = tronco()
INDICES, COLORES, FRECUENCIAS, FASES = adornos()
NIEVE = preparar_nieve()
COORDENADAS = np.vstack((PUNTOS, TRONCO))


@lru_cache
def fuente(tamano, mono=False, peso="Bold"):
    """Devuelve una fuente de tamaño en píxeles, monoespaciada o sans con el peso indicado."""
    if mono:
        nombre = "DejaVuSansMono-Bold.ttf" if peso == "Bold" else "DejaVuSansMono.ttf"
        return ImageFont.truetype(nombre, tamano)
    try:
        familia = subprocess.check_output(
            ["fc-match", "-f", "%{family}\n%{file}", "Montserrat"], text=True).splitlines()
        if len(familia) >= 2 and "Montserrat" in familia[0]:
            letra = ImageFont.truetype(familia[1], tamano)
            letra.set_variation_by_name(peso)
            return letra
    except (OSError, subprocess.CalledProcessError):
        pass
    nombre = "DejaVuSans-Bold.ttf" if peso == "Bold" else "DejaVuSans.ttf"
    return ImageFont.truetype(nombre, tamano)


def rotulo(lienzo, x, y, mensaje, tamano, color=MARFIL, mono=False, peso="Bold"):
    """Dibuja mensaje con anclaje superior ascendente izquierdo en x, y y tamaño en píxeles."""
    lienzo.text((x, y), mensaje, font=fuente(tamano, mono, peso), fill=color, anchor="la")


def rotulo_centrado(lienzo, cx, y, mensaje, tamano, color=MARFIL, mono=False, peso="Bold"):
    """Dibuja mensaje centrado horizontalmente en cx con anclaje ascendente en y."""
    letra = fuente(tamano, mono, peso)
    lienzo.text((cx - letra.getlength(mensaje) / 2, y), mensaje, font=letra, fill=color, anchor="la")


@lru_cache
def logo_v2(tamano):
    """Carga el logo v2 de circuito dorado y recorta su fondo oscuro por canal verde."""
    imagen = Image.open(RUTA_LOGO).convert("RGB").crop((270, 260, 1340, 1340))
    imagen = imagen.resize((tamano, tamano), Image.Resampling.LANCZOS)
    datos = np.array(imagen)
    alfa = np.clip((datos[:, :, 1].astype(np.float32) - 25.0) / 38.0, 0.0, 1.0)
    rgba = np.dstack((datos, (alfa * 255).astype(np.uint8)))
    return Image.fromarray(rgba, mode="RGBA")


def cabecera(imagen, lienzo):
    """Dibuja las capas fijas superiores: logo v2 + REOX LAB y pastilla Simulado con Python."""
    lienzo.rounded_rectangle((56, 52, 124, 120), radius=16, fill="#240812",
                             outline=ORO, width=2)
    marca = logo_v2(54)
    imagen.paste(marca, (63, 59), marca)
    rotulo(lienzo, 138, 68, "REOX LAB", 34, ORO)
    rotulo(lienzo, 348, 72, "/   NAVIDAD", 26, GRIS, mono=True)
    lienzo.rounded_rectangle((56, 136, 404, 186), radius=25, fill="#201B22",
                             outline=ORO, width=2)
    rotulo_centrado(lienzo, 230, 148, "Simulado con Python", 22, MARFIL, peso="Regular")


def _extraer_bloque(lineas, firma):
    """Extrae la firma y las líneas de código real de una función sin docstring ni vacías."""
    inicio = lineas.index(firma)
    bloque = [lineas[inicio]]
    en_docstring = False
    for linea in lineas[inicio + 1:]:
        if linea and not linea.startswith(" "):
            break
        limpia = linea.strip()
        if not limpia:
            continue
        if limpia.startswith('"""'):
            if limpia.count('"""') >= 2 and len(limpia) > 3:
                continue
            en_docstring = not en_docstring
            continue
        if en_docstring:
            continue
        bloque.append(linea)
    return bloque


@lru_cache
def codigo_nucleo():
    """Devuelve las líneas clave reales de arbol.py segmentadas por color de sintaxis."""
    lineas = (RAIZ / "arbol.py").read_text().splitlines()
    fragmento = (
        _extraer_bloque(lineas, "def matriz_y(theta):")
        + _extraer_bloque(lineas, "def proyectar(puntos, focal=FOCAL):")
    )
    estilo = get_style_by_name("monokai")
    filas = [[]]
    codigo_texto = "\n".join(fragmento).replace("    ", "  ")
    for token, valor in lex(codigo_texto, PythonLexer()):
        color = estilo.style_for_token(token)["color"]
        for indice, parte in enumerate(valor.split("\n")):
            if indice:
                filas.append([])
            if parte:
                filas[-1].append((parte, "#" + color if color else MARFIL))
    return filas[:-1] if filas and not filas[-1] else filas


def panel_nucleo_tecnico(imagen):
    """Dibuja sobre la simulación el fragmento fijo de 6 líneas reales de arbol.py."""
    capa = Image.new("RGBA", imagen.size, (0, 0, 0, 0))
    dibujo = ImageDraw.Draw(capa)
    dibujo.rounded_rectangle((42, 690, 1038, 1140), radius=28, fill=(22, 22, 26, 235),
                             outline=(204, 167, 87, 230), width=3)
    dibujo.rounded_rectangle((42, 690, 1038, 756), radius=28, fill=(56, 36, 43, 245))
    dibujo.rectangle((42, 728, 1038, 756), fill=(56, 36, 43, 245))
    combinada = Image.alpha_composite(imagen.convert("RGBA"), capa).convert("RGB")
    imagen.paste(combinada)
    lienzo = ImageDraw.Draw(imagen)
    rotulo(lienzo, 74, 709, "arbol.py   ·   núcleo 3D", 26, ORO, mono=True)
    filas = codigo_nucleo()
    mono = fuente(22, mono=True)
    for i, fila in enumerate(filas):
        y = 784 + i * 44
        x = 74
        for parte, color in fila:
            rotulo(lienzo, x, y, parte, 22, color, mono=True)
            x += mono.getlength(parte)
    lienzo.line((74, 1060, 1006, 1060), fill="#4B4146", width=2)
    rotulo_centrado(lienzo, 540, 1078, "x′ = x·f/(f + z)     y′ = y·f/(f + z)",
                    30, ORO, mono=True)


@lru_cache
def glifo(caracter, tamano):
    """Devuelve la máscara de un carácter centrado en una celda de tamaño en píxeles."""
    tamano = max(6, tamano)
    mascara = Image.new("L", (tamano * 2, tamano * 2))
    ImageDraw.Draw(mascara).text((tamano, tamano), caracter, font=fuente(tamano, True),
                                fill=255, anchor="mm")
    return mascara


def estrella(imagen, x, y, escala=1.0):
    """Dibuja una estrella dorada de caracteres con centro en x, y en píxeles."""
    lienzo = ImageDraw.Draw(imagen)
    r_ext = 62 * escala
    r_int = 25 * escala
    vertices = []
    for i in range(10):
        angulo = i * np.pi / 5 - np.pi / 2
        radio = r_ext if i % 2 == 0 else r_int
        vertices.append((x + radio * np.cos(angulo), y + radio * np.sin(angulo)))
    mascara = Image.new("1", imagen.size)
    ImageDraw.Draw(mascara).polygon(vertices, fill=1)
    margen = int(r_ext) + 4
    paso_x = max(7, round(10 * escala))
    paso_y = max(8, round(11 * escala))
    tam_cruz = max(12, round(18 * escala))
    for px in range(max(0, int(x) - margen), min(ANCHO, int(x) + margen + 1), paso_x):
        for py in range(max(0, int(y) - margen), min(ALTO, int(y) + margen + 1), paso_y):
            if mascara.getpixel((px, py)):
                rotulo(lienzo, px, py, "+", tam_cruz, "#FFE192", True)


def dibujar_arbol(imagen, t, cantidad, centro, base, escala_x, escala_y,
                  con_adornos=True, escala_glifo=1.0):
    """Rota a tiempo t en segundos y dibuja cantidad de puntos en sus coordenadas de pantalla.

    Centro y base están en píxeles y las escalas en píxeles por unidad del modelo.
    Si con_adornos es False, dibuja solo el cono verde y el tronco sin luces.
    """
    rotados = COORDENADAS @ matriz_y(2 * np.pi * t / PERIODO).T
    planos, profundidad = proyectar(rotados)
    luminosidad = brillo(t, FRECUENCIAS, FASES)
    posiciones = planos * (escala_x, -escala_y) + (centro, base)
    colores = np.clip(profundidad[:, None] * np.array([69, 198, 122]), 0, 255)
    colores[len(PUNTOS):] = np.clip(
        profundidad[len(PUNTOS):, None] * np.array([155, 96, 63]), 0, 255)
    son_adornos = np.zeros(len(rotados), dtype=bool)
    if con_adornos:
        colores[INDICES] = COLORES * ((0.20 + 0.80 * luminosidad) * profundidad[INDICES]
                                      .clip(0.7, 1.0))[:, None]
        son_adornos[INDICES] = True
    colores = colores.astype(np.uint8)
    for i in np.argsort(rotados[:, 2])[::-1]:
        if cantidad <= i < len(PUNTOS):
            continue
        px, py = posiciones[i]
        adorno = son_adornos[i]
        tamano = max(6, round((30 if adorno else 20) * profundidad[i] * escala_glifo))
        caracter = "✦" if adorno else "·+*"[i % 3]
        imagen.paste(tuple(colores[i]), (int(px) - tamano, int(py) - tamano),
                     glifo(caracter, tamano))
    estrella(imagen, centro, base - 8 * escala_y, escala=escala_glifo)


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


def _dibujar_referencia(imagen, lienzo, t):
    """Dibuja la escena 2 (3–10 s) señalando 2400 puntos, 84 copos y la rotación θ."""
    dibujar_arbol(imagen, t, len(PUNTOS), 540, 1520, 114, 128)
    if t < 5.5:
        rotulo_centrado(lienzo, 540, 236, "Geometría del cono", 46)
        lienzo.rounded_rectangle((62, 314, 434, 422), radius=22, fill="#201B22",
                                 outline=ORO, width=2)
        rotulo(lienzo, 90, 330, "2400 puntos", 38, ORO)
        rotulo(lienzo, 90, 380, "sobre la superficie", 23, MARFIL, peso="Regular")
        lienzo.line((434, 392, 512, 850), fill=ORO, width=3)
        lienzo.ellipse((503, 841, 521, 859), fill=ORO)
    elif t < 7.8:
        rotulo_centrado(lienzo, 540, 236, "Partículas ambientales", 46)
        copos_xy = nieve(t, NIEVE) * (ANCHO, ALTO)
        candidatos = [p for p in copos_xy if 460 < p[1] < 1300 and (p[0] < 320 or p[0] > 760)]
        cx, cy = candidatos[0] if candidatos else copos_xy[0]
        lienzo.rounded_rectangle((62, 314, 466, 422), radius=22, fill="#201B22",
                                 outline=ORO, width=2)
        rotulo(lienzo, 90, 330, "84 copos", 38, ORO)
        rotulo(lienzo, 90, 380, "caída continua", 23, MARFIL, peso="Regular")
        lienzo.line((466, 368, float(cx), float(cy)), fill=ORO, width=3)
        lienzo.ellipse((cx - 10, cy - 10, cx + 10, cy + 10), outline=ORO, width=3)
    else:
        rotulo_centrado(lienzo, 540, 236, "Variable de estado: ángulo θ", 44)
        lienzo.rounded_rectangle((62, 314, 512, 422), radius=22, fill="#201B22",
                                 outline=ORO, width=2)
        rotulo(lienzo, 90, 330, "1 vuelta en 15 s", 38, ORO)
        rotulo(lienzo, 90, 380, "eje vertical Y", 23, MARFIL, peso="Regular")
        lienzo.arc((270, 1465, 810, 1605), start=20, end=160, fill=ORO, width=4)
        lienzo.polygon([(790, 1575), (816, 1558), (804, 1592)], fill=ORO)


def _dibujar_cambio(imagen, lienzo, t):
    """Dibuja la escena 3 (10–20 s): crecimiento punto a punto y proyección Ry(θ) en vivo."""
    rotulo_centrado(lienzo, 540, 224, "Rotación + proyección en vivo", 44)
    cantidad = max(1, min(len(PUNTOS), int((t - 10.0) / 5.0 * len(PUNTOS))))
    dibujar_arbol(imagen, t, cantidad, 540, 1235, 102, 108)
    lienzo.rounded_rectangle((54, 1348, 1026, 1656), radius=26, fill="#201B22",
                             outline=VINO, width=3)
    theta_deg = (t * 360.0 / PERIODO) % 360.0
    rotulo(lienzo, 82, 1372, f"Ry(θ)    θ = {theta_deg:05.1f}°", 31, ORO, mono=True)
    matriz = matriz_y(2 * np.pi * t / PERIODO)
    for i, fila in enumerate(matriz):
        rotulo(lienzo, 82, 1428 + i * 38,
               "  ".join(f"{valor:+.2f}" for valor in fila), 25, MARFIL, mono=True)
    rotulo(lienzo, 516, 1428, "x′ = x·f/(f + z)", 27, MARFIL, mono=True)
    rotulo(lienzo, 516, 1470, "y′ = y·f/(f + z)", 27, MARFIL, mono=True)
    punto = matriz @ PUNTOS[max(0, cantidad - 1) // 2]
    (px, py), _ = proyectar(punto)
    rotulo(lienzo, 516, 1518, f"f = {FOCAL:g}   P′ = ({px:+.2f}, {py:+.2f})",
           23, ORO, mono=True)
    rotulo(lienzo, 82, 1592, f"{cantidad} / {len(PUNTOS)} puntos", 29, ORO, mono=True)


def _dibujar_contraste(imagen, lienzo, t):
    """Dibuja la escena 5 (24–36 s): luces en 3 colores frente al árbol sin luces a misma escala."""
    rotulo_centrado(lienzo, 540, 224, "Contraste a misma escala", 48)
    rotulo_centrado(lienzo, 278, 336, "Sin luces", 34, GRIS)
    rotulo_centrado(lienzo, 802, 336, "3 colores", 34, ORO)
    lienzo.line((540, 336, 540, 1250), fill="#4B4146", width=2)
    dibujar_arbol(imagen, t, len(PUNTOS), 278, 1175, 56, 64,
                  con_adornos=False, escala_glifo=0.70)
    dibujar_arbol(imagen, t, len(PUNTOS), 802, 1175, 56, 64,
                  con_adornos=True, escala_glifo=0.70)
    lienzo.rounded_rectangle((54, 1300, 1026, 1538), radius=26, fill="#201B22",
                             outline=VINO, width=3)
    rotulo_centrado(lienzo, 540, 1330, "b(t) = 0,5 + 0,5·sen(2πft + φᵢ)",
                    36, ORO, mono=True)
    rotulo_centrado(lienzo, 540, 1396, "f entre 0,5 y 2 Hz según el adorno",
                    28, MARFIL, peso="Regular")
    for idx, rgb in enumerate([(255, 30, 40), (255, 205, 40), (65, 145, 255)]):
        nivel = 0.25 + 0.75 * float(brillo(t, 0.7 + idx * 0.5, idx * 2.1))
        tono = tuple(int(c * nivel) for c in rgb)
        cx = 440 + idx * 100
        lienzo.ellipse((cx - 14, 1468, cx + 14, 1496), fill=tono, outline=MARFIL, width=1)


def _dibujar_veredicto(imagen, lienzo, t):
    """Dibuja la escena 6 (36–42 s): respuesta a la pregunta inicial y cifras medidas."""
    rotulo_centrado(lienzo, 540, 218, "3D de verdad", 64, MARFIL)
    rotulo_centrado(lienzo, 540, 300, "Rotación + proyección", 38, ORO)
    dibujar_arbol(imagen, t, len(PUNTOS), 540, 1280, 100, 108)
    lienzo.rounded_rectangle((54, 1372, 1026, 1612), radius=26, fill="#201B22",
                             outline=ORO, width=2)
    rotulo_centrado(lienzo, 540, 1402, f"{len(PUNTOS)} puntos · {COPOS} copos", 34, MARFIL)
    rotulo_centrado(lienzo, 540, 1464, f"1 vuelta en {PERIODO:g} s · 3 colores", 34, ORO)
    rotulo_centrado(lienzo, 540, 1528, "35 líneas · sin imágenes · solo matemáticas",
                    28, MARFIL, peso="Regular")


def _dibujar_tarjeta_final():
    """Dibuja la escena 7 (42–45 s): tarjeta única en vino #80001E con logo v2 y CTA."""
    imagen = Image.new("RGB", (ANCHO, ALTO), VINO)
    lienzo = ImageDraw.Draw(imagen)
    lienzo.rounded_rectangle((52, 260, 1028, 1540), radius=46, fill=VINO,
                             outline=ORO, width=4)
    marca = logo_v2(220)
    imagen.paste(marca, ((ANCHO - marca.width) // 2, 360), marca)
    rotulo_centrado(lienzo, 540, 680, "¡Suscríbete!", 68, ORO)
    rotulo_centrado(lienzo, 540, 860, "Ciencia y tecnología", 66, BLANCO)
    rotulo_centrado(lienzo, 540, 956, "sin humo", 72, BLANCO)
    rotulo_centrado(lienzo, 540, 1180, "@reoxlab", 52, ORO)
    return imagen


def fotograma(t):
    """Devuelve un fotograma RGB de 1080 × 1920 para t en segundos según el esqueleto maestro."""
    if t >= 42:
        return _dibujar_tarjeta_final()
    imagen = fondo().copy()
    lienzo = ImageDraw.Draw(imagen)
    dibujar_nieve(lienzo, t)
    cabecera(imagen, lienzo)
    if t < 3:
        rotulo_centrado(lienzo, 540, 260, "¿Un árbol de Navidad, hecho de matemáticas?", 36, MARFIL)
        dibujar_arbol(imagen, t, len(PUNTOS), 540, 1510, 114, 128)
    elif t < 10:
        _dibujar_referencia(imagen, lienzo, t)
    elif t < 20:
        _dibujar_cambio(imagen, lienzo, t)
    elif t < 24:
        rotulo_centrado(lienzo, 540, 224, "Núcleo matemático real", 46, MARFIL)
        dibujar_arbol(imagen, t, len(PUNTOS), 540, 1490, 112, 124)
        panel_nucleo_tecnico(imagen)
    elif t < 36:
        _dibujar_contraste(imagen, lienzo, t)
    else:
        _dibujar_veredicto(imagen, lienzo, t)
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
                   "-c:a", "aac", "-b:a", "128k", "-shortest",
                   "-movflags", "+faststart", str(temporal)]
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
