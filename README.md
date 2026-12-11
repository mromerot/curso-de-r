# Curso de R

Notas de clase del curso de R, escritas entre 2013 y 2020. Van de los fundamentos del lenguaje a modelos mixtos, series de tiempo, análisis de redes y análisis espacial, en once módulos con teoría, código, gráficos y ejercicios.

Libro en línea: <https://mromerot.github.io/curso-de-r/>

## Construir

Requiere R con los paquetes que usa cada módulo (tidyverse, lme4, mgcv, igraph, sf, terra, forecast, entre otros) y Quarto.

```bash
quarto render        # escribe el sitio en docs/
```

El código se ejecuta al construir el libro; `_freeze/` guarda los resultados para no volver a ejecutar los módulos que no cambian. GitHub Pages publica la carpeta `docs/` de la rama `main`.

Autor: Mauricio Romero Torres.
