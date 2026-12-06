"""Comprueba la geometría, la animación y las propiedades del vídeo final."""

import json
import subprocess

import numpy as np
import pytest

from arbol import (ALTURA, COPOS, RADIO, brillo, construir_arbol, matriz_y,
                   nieve, preparar_nieve, proyectar, radio_cono)
from render import SALIDA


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


def test_video():
    """Verifica con ffprobe el archivo de entrega, sus pistas y la duración en segundos."""
    assert SALIDA.is_file(), "Genere el vídeo con python3 render.py"
    datos = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format",
        "-of", "json", str(SALIDA)], text=True))
    video = next(pista for pista in datos["streams"] if pista["codec_type"] == "video")
    assert (video["width"], video["height"], video["avg_frame_rate"]) == (1080, 1920, "30/1")
    assert int(video["nb_frames"]) == 1350
    assert float(datos["format"]["duration"]) == pytest.approx(45, abs=0.1)
    assert any(pista["codec_type"] == "audio" for pista in datos["streams"])
