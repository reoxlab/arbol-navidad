# Árbol de Navidad · Reox Lab v1.0.0

Se distribuyen 2 400 caracteres sobre la superficie de un cono. En cada fotograma se aplica una rotación tridimensional alrededor del eje vertical y se proyectan los puntos sobre la pantalla. La vuelta dura 15 s. Se usan 150 adornos en tres colores, 84 copos y la semilla 3.

Se tomó como referencia el reel «Marry Christmas! 35 lines of Python» de @pycodeai. [Reel original](https://www.instagram.com/reel/DgnR3ATJp6Y/).

## Generación y pruebas

Se usan Python, NumPy, Pillow, Pygments, FFmpeg y ffprobe. Fontconfig localiza Montserrat Variable, con variante Bold, y Pillow usa DejaVu Sans Mono para el editor y los caracteres.

```sh
python3 -m pip install -r requirements.txt
python3 render.py
python3 -m pytest -q
```

Se genera `arbol-navidad-v100-9x16.mp4` con vídeo H.264 a 1080 × 1920 y 30 fps, y audio AAC. Para revisar un fotograma, se puede ejecutar `python3 render.py --fotograma 15 --salida /tmp/arbol-15.png`.

## Música

«Campanas de Navidad» se sintetiza en `componer_musica` a partir de osciladores sinusoidales. El audio generado se dedica al dominio público bajo CC0 1.0 Universal. [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/deed.es).

## Grafo local

Se regenera el grafo mediante `graphify update .`. La vista interactiva se guarda en `graphify-out/graph.html`.

## Marca

El corte de revisión emplea el símbolo de circuito v2 de Reox Lab. La incorporación del símbolo de onda v6 queda pendiente del archivo de marca.
