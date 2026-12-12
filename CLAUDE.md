# Curso de R (mromerot/curso-de-r)

Libro Quarto con las notas de clase del curso de R (2013-2020). Publicado en https://mromerot.github.io/curso-de-r/ desde `docs/` de `main`.

- Viene de MR-Web (`math-stats/R/`), copiado el 2026-12-11. Desde entonces la fuente es este repo.
- Es material dictado por el autor: no cambiar contenido ni estructura de los módulos sin preguntar; los arreglos se proponen.
- Construir: `quarto render` (ejecuta R; `_freeze/` se guarda en el repo). Publicar = render + commit + push, solo con orden explícita; cuenta gh `mromerot`.
- **Celdas ejecutables (webR, extensión `quarto-live` en `_extensions/`):** formato `live-html`; cada módulo tiene `engine: knitr`, `webr.packages` y bloques ```` ```{webr} ```` con `autorun: true`. Los convirtió `_scripts/a_webr.py` (corrido una vez; ver su docstring).
  - Quedan como R fijo (se ejecutan al compilar): los `eval: false` y la cadena NetCDF del módulo 9 (`ncdf4` no existe en webR). En el 9, `tsm` se recrea con terra en un bloque oculto para las soluciones; en el 10, un bloque R oculto calcula `lambda` para el texto en línea.
  - `fig-cap` no existe en quarto-live: los pies van en `::: {.pie-live}` bajo el bloque (`_live/live.css`). Los botones se traducen con `_live/espanol.html`.
  - Un bloque webR nuevo necesita sus paquetes en `webr.packages` del módulo; un objeto que use el texto en línea (`` `r x` ``) necesita además un bloque R oculto que lo calcule al compilar.
