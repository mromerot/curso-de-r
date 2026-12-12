# Curso de R (mromerot/curso-de-r)

Libro Quarto con las notas de clase del curso de R (2013-2020). Publicado en https://mromerot.github.io/curso-de-r/ desde `docs/` de `main`.

- Viene de MR-Web (`math-stats/R/`), copiado el 2026-12-11. Desde entonces la fuente es este repo.
- Es material dictado por el autor: no cambiar contenido ni estructura de los módulos sin preguntar; los arreglos se proponen.
- Construir: `quarto render` (ejecuta R; `_freeze/` se guarda en el repo). Publicar = render + commit + push, solo con orden explícita; cuenta gh `mromerot`.
- **Ejemplo fijo + caja «Practica aquí» (webR, extensión `quarto-live` en `_extensions/`, desde 2026-12-12):** formato `live-html`; cada módulo tiene `engine: knitr` y `webr.packages`. Cada bloque ```` ```{r} ```` queda fijo (código + resultado, con su `fig-cap`); debajo, un bloque webR oculto con `autorun` que corre el mismo código si crea objetos (así cualquier caja funciona sola) y una caja de ejercicio vacía (`exercise`, `envir: global`) con «Ver solución» = el mismo código. Lo generó `_scripts/a_ejercicios.py` desde el módulo sin webR (commit 97fa5a4); ver su docstring.
  - Sin caja: `eval: false`, el bloque `paquetes` (corre oculto), los `solucion*` (en su recuadro plegable; antes de él va una caja libre) y la cadena NetCDF del 9 (`ncdf4` no existe en webR; `tsm` se recrea con terra en un bloque oculto tras `terra-netcdf`).
  - Un ejemplo nuevo: bloque `{r}` + oculto + caja + solución, como los que hay; sus paquetes, en `webr.packages`. Los botones se traducen con `_live/espanol.html` («Exercise» → «Practica aquí»).
  - Versión anterior (todo el código en celdas autoejecutables): commit e5f95e2, convertida por `_scripts/a_webr.py`.
