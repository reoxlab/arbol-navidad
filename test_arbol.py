"""Comprueba la geometría, la animación, las escenas v1.1.0 y las propiedades del vídeo final."""

import json
from pathlib import Path
import subprocess

import numpy as np
import pytest

from arbol import (ALTURA, COPOS, RADIO, brillo, construir_arbol, matriz_y,
                   nieve, preparar_nieve, proyectar, radio_cono)
from render import DURACION, FPS, RUTA_LOGO, SALIDA, codigo_nucleo, fotograma


@pytest.mark.parametrize("theta", [0, np.pi / 2, -np.pi, 18.3])
def test_ortonormalidad(theta):
    """Comprueba que Ry(theta), con theta en radianes, preserva productos escalares."""
    matriz = matriz_y(theta)
    np.testing.assert_allclose(matriz.T @ matriz, np.eye(3), atol=1e-12, rtol=0)
    np.testing.assert_array_equal(matriz_y(0), np.eye(3))


def test_punto_rotado():
    """Comprueba el sentido de rotación mediante un giro de 90° sobre el primer eje."""
    np.testing.assert_allclose(matriz_y(np.pi / 2) @ [1, 0, 0],
                               [0, 0, -1], atol=1e-12, rtol=0)


def test_cono():
    """Comprueba la superficie, el orden de radios y las condiciones de los extremos."""
    x, y, z = construir_arbol().T
    assert np.all((y >= 0) & (y <= ALTURA))
    radios = np.hypot(x, z)
    np.testing.assert_allclose(radios, RADIO * (1 - y / ALTURA), rtol=0, atol=1e-12)
    assert np.all(np.diff(radios) > 0)
    np.testing.assert_array_equal(radio_cono([0, ALTURA]), [RADIO, 0])


def test_proyeccion():
    """Comprueba la escala unitaria a z cero y la reducción con distancia positiva."""
    planos, escalas = proyectar(np.array([[2., 3., 0.], [2., 3., 5.]]))
    np.testing.assert_array_equal(planos[0], [2, 3])
    assert 0 < escalas[1] < escalas[0] == 1
    assert np.linalg.norm(planos[1]) < np.linalg.norm(planos[0])


def test_brillo():
    """Muestrea brillo para varios segundos, fases en radianes y frecuencias en Hz."""
    fases = np.linspace(-2 * np.pi, 2 * np.pi, 300)
    tiempos = np.linspace(-60, 60, 600)[:, None, None]
    frecuencias = np.linspace(0.5, 2, 20)[:, None]
    valores = brillo(tiempos, frecuencias, fases)
    assert np.all((0 <= valores) & (valores <= 1))


def test_nieve():
    """Comprueba límites, cantidad y cruce del borde inferior en 1 000 pasos."""
    copos = preparar_nieve()
    anterior = nieve(0, copos)
    hubo_reciclaje = False
    for paso in range(1, 1001):
        cuadro = nieve(paso / 30, copos)
        assert cuadro.shape == (COPOS, 2)
        assert np.all((0 <= cuadro) & (cuadro < 1))
        hubo_reciclaje |= np.any(cuadro[:, 1] < anterior[:, 1])
        anterior = cuadro
    assert hubo_reciclaje


def test_semilla():
    """Comprueba que se reconstruye la misma nube con la misma semilla."""
    np.testing.assert_array_equal(construir_arbol(3), construir_arbol(3))
    assert not np.array_equal(construir_arbol(3), construir_arbol(4))


def test_primer_fotograma_en_movimiento():
    """Verifica que el fotograma 0 ya muestra la simulación 3D en movimiento y sin editor."""
    assert RUTA_LOGO.is_file(), "Falta assets/logo-v2.png"
    f0 = np.array(fotograma(0.0))
    f1 = np.array(fotograma(1.0 / FPS))
    assert f0.shape == (1920, 1080, 3)
    assert np.any(f0 != f1), "La simulación debe estar en movimiento desde t=0"
    verdes = (f0[:, :, 1] > 140) & (f0[:, :, 0] < 100)
    assert np.sum(verdes) > 3000, "El árbol 3D debe ser visible desde el fotograma 0"
    for t in (0.0, 2.0, 5.0, 8.0):
        cuadro = np.array(fotograma(t))
        assert np.sum((cuadro[:, :, 1] > 140) & (cuadro[:, :, 0] < 100)) > 3000


def test_nucleo_y_sin_menciones():
    """Verifica el fragmento fijo de 1-6 líneas reales y la ausencia de créditos al original."""
    filas = codigo_nucleo()
    assert 1 <= len(filas) <= 6
    texto_codigo = "\n".join("".join(parte for parte, _ in fila) for fila in filas)
    assert "matriz_y" in texto_codigo and "proyectar" in texto_codigo
    codigo_render = (Path(__file__).resolve().parent / "render.py").read_text().lower()
    for prohibido in ("@pycodeai", "reel de"):
        assert prohibido not in codigo_render
        assert prohibido not in texto_codigo.lower()


def test_tarjeta_final_ultimos_tres_segundos():
    """Verifica que la tarjeta vino #80001E aparece solo en los últimos 3 s (42–45 s)."""
    vino = np.array([128, 0, 30])
    for t in (41.0, 41.95):
        esquina = np.array(fotograma(t))[10, 10]
        assert not np.array_equal(esquina, vino), f"Tarjeta vino anticipada en t={t}"
    for t in (42.0, 43.5):
        esquina = np.array(fotograma(t))[10, 10]
        assert np.array_equal(esquina, vino), f"Falta tarjeta vino #80001E en t={t}"


def test_video():
    """Verifica con ffprobe el archivo de entrega, sus pistas y la duración exacta de 45,0 s."""
    assert SALIDA.is_file(), f"Genere el vídeo con render.py ({SALIDA.name})"
    datos = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format",
        "-of", "json", str(SALIDA)], text=True))
    video = next(pista for pista in datos["streams"] if pista["codec_type"] == "video")
    assert (video["width"], video["height"], video["avg_frame_rate"]) == (1080, 1920, "30/1")
    assert int(video["nb_frames"]) == FPS * DURACION == 1350
    assert float(datos["format"]["duration"]) == pytest.approx(45.0, abs=0.1)
    assert any(pista["codec_type"] == "audio" for pista in datos["streams"])
