# Árbol de Navidad · Reox Lab v1.1.0

Se distribuyen 2 400 caracteres sobre la superficie de un cono. En cada fotograma se aplica una rotación tridimensional alrededor del eje vertical y se proyectan los puntos sobre la pantalla. La vuelta dura 15 s. Se usan 150 adornos en tres colores, 84 copos y la semilla 3.

Se tomó como referencia el reel «Marry Christmas! 35 lines of Python» de @pycodeai. [Reel original](https://www.instagram.com/reel/DgnR3ATJp6Y/).

## Generación y pruebas

Se usan Python, NumPy, Pillow, Pygments, FFmpeg y ffprobe. Fontconfig localiza Montserrat Variable cuando está disponible (con respaldo en DejaVu Sans Bold) y Pillow usa DejaVu Sans Mono para el núcleo de código y los caracteres.

```sh
python3 -m pip install -r requirements.txt
python3 render.py
python3 -m pytest -q
```

Se genera `arbol-navidad-9x16-v110.mp4` con vídeo H.264 a 1080 × 1920, 30 fps, 45,0 s exactos y audio AAC. Para revisar un fotograma, se puede ejecutar `python3 render.py --fotograma 22 --salida /tmp/arbol-22.png`.

## Música

«Campanas de Navidad» se sintetiza en `componer_musica` a partir de osciladores sinusoidales. El audio generado se dedica al dominio público bajo CC0 1.0 Universal. [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/deed.es).

## Marca

El corte v1.1.0 sigue el esqueleto maestro §2.3 (45 s) e incorpora el símbolo de circuito dorado v2 (`assets/logo-v2.png`) en la cabecera fija desde el fotograma 0 y en la tarjeta final vino `#80001E` (42–45 s).
