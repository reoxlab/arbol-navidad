"""Geometría y animación reproducible del árbol de Navidad."""

import numpy as np

SEMILLA = 3
ALTURA, RADIO = 8.0, 3.45
PERIODO = 15.0
FOCAL = 15.0
COPOS = 84
COLORES = np.array([(255, 30, 40), (255, 205, 40), (65, 145, 255)])


def matriz_y(theta):
    """Devuelve la matriz 3 × 3 de rotación alrededor de Y.

    theta es el ángulo en radianes.
    """
    coseno, seno = np.cos(theta), np.sin(theta)
    return np.array([[coseno, 0, seno], [0, 1, 0], [-seno, 0, coseno]])


def radio_cono(y, altura=ALTURA, radio=RADIO):
    """Devuelve el radio del cono a la altura y.

    y está entre cero y altura. Las longitudes se expresan en
    unidades del modelo.
    """
    return radio * (1 - np.asarray(y) / altura)


def construir_arbol(semilla=SEMILLA):
    """Devuelve puntos N × 3 del cono, ordenados de la punta a la base.

    La semilla controla la posición angular y vertical dentro de cada capa.
    """
    azar = np.random.default_rng(semilla)
    capas = np.arange(2400) + azar.random(2400)
    y = ALTURA * (1 - capas / 2400)
    angulo = azar.uniform(0, 2 * np.pi, len(y))
    radio = radio_cono(y)
    x = radio * np.cos(angulo)
    z = radio * np.sin(angulo)
    return np.column_stack((x, y, z))


def proyectar(puntos, focal=FOCAL):
    """Devuelve las coordenadas N × 2 y las escalas para puntos N × 3 con z > −focal.

    La cámara está del lado de z negativo. La focal se expresa en unidades del modelo.
    """
    escala = focal / (focal + puntos[..., 2])
    return puntos[..., :2] * escala[..., None], escala


def brillo(t, frecuencia, fase):
    """Devuelve el brillo en [0, 1] para t en segundos, frecuencia en Hz y fase en radianes."""
    return 0.5 + 0.5 * np.sin(2 * np.pi * frecuencia * t + fase)


def adornos(semilla=SEMILLA):
    """Devuelve índices del cono, colores RGB, frecuencias en Hz y fases en radianes.

    La semilla fija la ubicación y las propiedades de los adornos.
    """
    azar = np.random.default_rng([semilla, 1])
    indices = azar.choice(len(construir_arbol(semilla)), 150, replace=False)
    return (indices, COLORES[np.arange(len(indices)) % len(COLORES)],
            azar.uniform(0.5, 2, len(indices)), azar.uniform(0, 2 * np.pi, len(indices)))


def tronco():
    """Devuelve los puntos N × 3 de un cilindro de radio 0,43 bajo la base del cono."""
    angulo, y = np.meshgrid(np.linspace(0, 2 * np.pi, 40, endpoint=False),
                            np.linspace(-0.9, 0, 14))
    return np.column_stack((0.43 * np.cos(angulo.ravel()), y.ravel(),
                            0.43 * np.sin(angulo.ravel())))


def preparar_nieve(semilla=SEMILLA, cantidad=COPOS):
    """Devuelve cantidad filas con posición normalizada, velocidad de caída y fase.

    La velocidad se mide en fracciones de cuadro por segundo y la fase en radianes.
    """
    azar = np.random.default_rng([semilla, 2])
    return np.column_stack((azar.random((cantidad, 2)),
                            azar.uniform(0.035, 0.12, cantidad),
                            azar.uniform(0, 2 * np.pi, cantidad)))


def nieve(t, copos):
    """Devuelve posiciones N × 2 en [0, 1) para t en segundos y los parámetros de los copos.

    El módulo recicla las posiciones al cruzar el borde y conserva la cantidad.
    """
    x, y, velocidad, fase = copos.T
    return np.column_stack(((x + 0.018 * np.sin(1.7 * t + fase)) % 1,
                            (y + velocidad * t) % 1))
