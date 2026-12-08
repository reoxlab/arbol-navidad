# SPEC — Árbol de Navidad v1.1.0 (RE-RENDER, esqueleto maestro)

## Contexto

Re-render de `arbol-navidad` v1.0.0 a v1.1.0. La v1.0.0 NO cumple
el esqueleto maestro (guía de marca §2.3, decisión de Francisco
2026-12-07 23:40): muestra el código (editor con arbol.py) de
3,2 a 11 s — código largo AL INICIO, no como fragmento breve a
mitad del vídeo —; el gancho no lleva pregunta («Un árbol de
Navidad, hecho de matemáticas» es una afirmación); el editor
muestra «El truco del reel de @pycodeai» (mención al autor
original); y la tarjeta vino empieza en t=41 s (4 s, no 3 s).
La matemática y los números medidos NO cambian.
El texto de publicación se conserva tal cual.
**Agendado mié 23 dic 2026 09:00 CST en las 5 redes.**

Repo: `/home/rixuko/arbol-navidad` (rama `dev`, remoto `origin`
Gitea `fpena/arbol-navidad` — verificar; si no existe remoto,
indicarlo en el informe sin inventarlo). Entorno Magi: el venv
del proyecto según README (numpy, Pillow, pytest). Audio: música
generada por el proyecto (`componer_musica`, WAV propio).
Logo v2: `/home/rixuko/logotipo-horizontal-v2-blanco.png`.

## PROHIBIDO re-calcular la geometría

Los 2400 puntos del árbol, los 84 copos y la rotación YA están
medidos. **NO se recalcula nada.** El re-render es SOLO un
re-corte del vídeo.

## Entrega

- Vídeo: `arbol-navidad-9x16-v110.mp4`, **45,0 s exactos**,
  1080×1920, 30 fps, h264, **con pista de audio real**
  (música generada, sin voz genérica, sin narración).
- Español en pantalla, unidades SI, **una cifra por plano**.
- Sin leyenda de crédito ni mención al autor original en el vídeo
  (la fuente queda solo en `docs/` y README interno).
- Toda función nueva o tocada lleva comentario/docstring en español.
- Tests en verde (pytest del proyecto).
- Commit en `dev` + push a `origin/dev`. Informe con HEAD, tests,
  md5 del vídeo y números medidos. Actualizar las fases del
  `SPEC.md` al esqueleto maestro.

## Esqueleto maestro (45 s, guía §2.3)

Capas fijas: logo v2 (gráfico, no solo texto) en cabecera desde el
fotograma 0 junto a `REOX LAB`; pastilla «Simulado con Python»
bajo la cabecera (y ≈ 130–200); simulación a cuadro completo 9:16;
música; zonas seguras libres.

1. **0–3 s — Gancho:** el árbol 3D YA rotando desde el fotograma 0
   (2400 puntos, nieve cayendo), con la pregunta en grande encima
   (1 línea): «¿Un árbol de Navidad, hecho de matemáticas?».
   Cero código. Nada de editor al inicio.
2. **3–10 s — Referencia:** se señalan los 2400 puntos y los 84
   copos; la condición que se va a variar es el ángulo de
   rotación θ (1 vuelta en 15 s).
3. **10–20 s — Cambio:** el árbol crece punto a punto y rota;
   se ve la proyección con la matriz Ry(θ) en vivo.
4. **20–24 s — Núcleo técnico:** sobre la simulación, fragmento
   FIJO de 1–6 líneas clave del código real, letra grande, sin
   recortar. Usar líneas reales de `arbol.py` (la matriz de
   rotación `matriz_y(theta)` y la proyección
   `x' = x·f/(f + z)`, `y' = y·f/(f + z)`).
   El archivo completo queda en el repo y enlazado en la descripción.
5. **24–36 s — Contraste:** las luces en tres colores con
   b(t) = 0,5 + 0,5·sen(2πft + φᵢ), f entre 0,5 y 2 Hz según el
   adorno, frente al árbol sin luces; misma escala.
6. **36–42 s — Veredicto:** se responde la pregunta inicial:
   «3D de verdad: rotación + proyección». Cifra: 2400 puntos,
   84 copos, 1 vuelta en 15 s, 3 colores. 35 líneas, sin
   imágenes, solo matemáticas.
7. **42–45 s — Tarjeta final (3 s, diseño único):** fondo vino
   `#80001E`, «¡Suscríbete!» en dorado, lema «Ciencia y tecnología
   sin humo» en blanco, `@reoxlab` en dorado. Solo al final
   (la v1.0.0 la mostraba desde t=41: ahora solo 42–45 s).

## Números (NO cambian)

- 35 líneas de código; 2400 puntos; 84 copos; 1 vuelta en 15 s;
  3 colores; f entre 0,5 y 2 Hz según el adorno.

## Qué quitar respecto a v1.0.0

- El editor con el código de 3,2 a 11 s (ahora solo el fragmento
  fijo de 20–24 s).
- La línea «El truco del reel de @pycodeai» (y cualquier mención
  al autor original en pantalla).
- La tarjeta vino desde t=41 s (ahora solo 42–45 s).

## Render

Reutilizar `render.py` adaptando duraciones y escenas al esqueleto
de arriba (la geometría no cambia). Añadir/actualizar tests:
duración 45,0 s; 1080×1920; 30 fps; pista de audio presente;
primer fotograma con simulación en movimiento (no editor);
tarjeta final solo en los últimos 3 s; sin texto «@pycodeai» ni
«reel de» en ningún fotograma.

## Verificación antes de entregar

- `ffprobe`: 1080×1920, 30 fps, 45,0 s, pista de audio presente.
- Fotogramas leídos: t≈0 (gancho en movimiento), t≈22 (núcleo
  técnico), t≈39 (veredicto), t≈43,5 (tarjeta).
- `md5sum` del vídeo anotado en el informe.
- `git log --oneline -3` y `git status` limpio tras el push;
  HEAD = origin/dev.
- Crons (SOLO tras verificar): actualizar la ruta del vídeo en sus
  3 crons (IG/Threads, FB/YT, X).
