# SPEC — arbol-navidad v1.0.0

## Objetivo
Versión Reox Lab «más chula» del reel de @pycodeai «Marry Christmas! 35 lines of Python»
(DgnR3ATJp6Y, verificado por navegador 2026-12-06 11:50 CST): un árbol de Navidad
generado por código que gira, con las luces parpadeando y la nieve cayendo.

La mejora Reox Lab: el árbol en **3D REAL**. El original dibuja caracteres en una
rejilla 2D y finge el giro con `asin` (el truco «asin turns the column into an
angle»). El nuestro construye una nube de puntos sobre un cono en 3D, la rota de
verdad alrededor del eje vertical con matrices de rotación y la proyecta a 2D.
La estética de caracteres se mantiene como primitiva de dibujo, pero la
geometría es 3D real.

## Referencia del original (verificado en pantalla)
- 35 líneas de Python: `random`, `sin/cos/asin/atan2/pi`, semilla 3, 70 puntos de
  nieve, 3 colores de adornos (rojo 255,30,40; dorado 255,205,40; azul 65,145,255).
- El código se escribe línea por línea en un editor; corre y forma un árbol de
  texto que gira, luces parpadeando, nieve cayendo; ~26–29 s en bucle.
- Textos: «35 lines. No images. Just math.», «asin turns the column into an
  angle», «The angle decides the light», «A Christmas tree, made of text.»,
  «It spins, the lights blink, the snow falls».
- Música: «All I Want For Christmas Is You (Magical Christmas Mix)» de Mariah
  Carey, CON LICENCIA — NO usarla.

## Física y matemática (la de verdad)
- **Cono**: puntos sobre la superficie de un cono de altura H y radio base R,
  en capas que se ensanchan hacia abajo: r(y) = R·(1 − y/H), y ∈ [0, H].
  El tronco es un cilindro pequeño en la base; la estrella es una estrella
  dorada de caracteres en la punta (y = H).
- **Rotación**: matriz de rotación alrededor del eje vertical Y:
  Ry(θ) = [[cos θ, 0, sin θ], [0, 1, 0], [−sin θ, 0, cos θ]].
  θ(t) = ω·t con ω constante (una vuelta completa en ~15 s).
- **Proyección**: proyección en perspectiva débil (ortográfica con factor de
  escala por profundidad para dar sensación de volumen):
  x' = x·f/(f + z), y' = y·f/(f + z), con f fijo; los puntos con z mayor
  (más lejos) se dibujan más pequeños y tenues.
- **Luces (adornos)**: 3 colores como el original; el brillo de cada adorno
  parpadea por onda senoidal: b(t) = 0,5 + 0,5·sin(2π·f·t + φᵢ),
  con f y φᵢ por adorno (f ~0,5–2 Hz). El brillo siempre queda en [0, 1].
- **Nieve**: 70+ copos (como el original, mínimo 70) con caída a velocidad
  constante y deriva lateral leve (senoidal); al salir por abajo se reciclan
  arriba: el número de copos es constante en todo momento.
- **Semilla**: fija (3, como el original) para reproducibilidad.

## Vídeo (9:16, 1080×1920, ~45 s, 30 fps)
Arco narrativo, en español, sin voz genérica (texto en pantalla):
1. Título: «Un árbol de Navidad, hecho de matemáticas» + «35 líneas. Sin
   imágenes. Solo matemáticas.» (homenaje al original).
2. El editor: el código se escribe línea por línea (el código real del
   proyecto, con sintaxis coloreada) mientras se explica el truco del
   original («asin convierte la columna en ángulo») y el cambio Reox Lab
   («nosotros rotamos de verdad: matriz Ry(θ)»).
3. El árbol se forma punto a punto y empieza a girar; panel con la matriz
   Ry(θ) y la proyección en vivo; contador de puntos y de copos.
4. Primer plano: luces parpadeando por onda senoidal (fórmula del brillo en
   pantalla), nieve cayendo, estrella dorada en la punta.
5. Veredicto: «3D de verdad: rotación + proyección» — números: puntos del
   cono, copos de nieve, una vuelta en X s, colores de adornos.
6. Tarjeta de suscripción SOLO al final: lema «Ciencia y tecnología sin
   humo» + @reoxlab.
- El árbol LLENA el cuadro 9:16 (regla de Francisco 2026-12-05): el árbol
  ocupa el centro con márgenes pequeños; los paneles de código y fórmulas
  no dejan tercios vacíos.
- Marca Reox Lab: Vino #80001E, Dorado #CCA757, Carbón #131315, Montserrat,
  símbolo v6. El verde navideño es solo el color del árbol, no un color de
  marca. Música de fondo libre de derechos, documentada con su licencia.
- «Simulado con Python» en pantalla; herramientas citadas en README/docs
  (Python/Numba si se usa Numba para el render).

## Código y tests
- `arbol.py`: geometría del cono, rotación Ry(θ), proyección, nieve, luces.
- `render.py`: render por fotogramas (PIL), editor con el código
  escribiéndose, composición 9:16, ensamblaje con ffmpeg.
- `test_arbol.py` (pytest), mínimo:
  1. La matriz Ry(θ) es ortonormal: Ryᵀ·Ry = I (tolerancia 1e-12) para
     varios θ, y Ry(0) = I.
  2. Rotación de un punto conocido: Ry(90°) aplicado a (1, 0, 0) da
     (0, 0, −1) (tolerancia 1e-12).
  3. Geometría del cono: todos los puntos cumplen r = R·(1 − y/H) dentro
     de tolerancia, y el radio crece hacia abajo (r(y=0) = R, r(y=H) = 0).
  4. Proyección: un punto en z = 0 se proyecta sin cambio de escala; un
     punto más lejos (z > 0) se proyecta más pequeño.
  5. Brillo de las luces siempre en [0, 1] para cualquier t y cualquier φ.
  6. Nieve: el número de copos es constante tras N pasos (reciclado) y
     todos los copos quedan dentro del cuadro.
  7. Semilla fija: dos construcciones del árbol con la misma semilla dan
     los mismos puntos.
  8. El vídeo final existe, dura ~45 s y es 1080×1920 (test de
     integración con ffprobe).
- TODA función con docstring en español (qué hace, parámetros, qué
  devuelve, lo no obvio). Sin excepciones.

## Verificación del coordinador (antes de reportar)
- Tests re-corridos en Magi; HEAD = origin/dev; árbol limpio.
- Vídeo: duración, 1080×1920, md5 (local y copia en ~/workspace/reoxlab/),
  fotogramas leídos por el coordinador (t≈5/15/30/44 s): editor con código,
  árbol girando, luces, nieve, tarjeta solo al final.
- Texto de publicación en español; nota Obsidian en Magi (reox:reox, 664,
  ACL user:rixuko:rw-); Graphify local en Magi.

## Entregables
SPEC, código + tests, vídeo en Magi, texto de publicación, nota Obsidian,
Graphify, push verificado, copia del vídeo con md5, COLA.md ítem 19.
Fecha objetivo: jue 24 dic 2026 19:00 CST en las 4 redes (Nochebuena).
La programación la hace el agente principal tras la verificación.
