#!/usr/bin/env python3
"""Convierte los módulos del curso a celdas ejecutables en el navegador (webR, extensión quarto-live).

Se corre una vez sobre las fuentes .qmd (desde la rama webr). Lo que hace en cada módulo:
  - front matter: engine knitr, los paquetes que webR instala al cargar la página (webr.packages) y
    el include de quarto-live;
  - cada bloque ```{r} pasa a ```{webr} con autorun (corre al cargar y se puede editar), salvo:
      * los que tienen eval: false (instalar paquetes, scraping real, renv…): quedan como R fijo;
      * los que necesitan un paquete que no existe en webR (ncdf4, módulo 9): quedan como R fijo y se
        ejecutan al compilar, como antes;
  - fig-cap no existe en quarto-live: el pie pasa a un párrafo .pie-live bajo el bloque;
  - un bloque oculto al inicio carga los paquetes sin mensajes de arranque.
Módulo 9: el bloque `paquetes` (que carga ncdf4) queda fijo y su contenido, sin ncdf4, va al bloque
oculto; y `tsm` se recrea con terra (sin NetCDF) antes de las soluciones, que lo usan.
Módulo 10: el texto cita `lambda` con R en línea; tras convertir se agregó a mano, después del bloque
`propios`, un bloque R oculto que lo calcula al compilar.

Uso:  python3 _scripts/a_webr.py [módulo.qmd …]   (sin argumentos, todos los NN-*.qmd)
"""
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SIN_WEBR = {"ncdf4"}                                     # paquetes que no existen en webR
FIJOS_09 = {"paquetes", "crear-netcdf", "leer-netcdf", "terra-netcdf", "climatologia",
            "fig-serie-nc", "fig-mapa-nc"}                # cadena NetCDF del módulo 9
INCLUDE = "{{< include ./_extensions/r-wasm/live/_knitr.qmd >}}"

TSM_09 = r'''```{webr}
#| include: false
#| autorun: true
# Recrea en el navegador el ráster `tsm` de la sección NetCDF (ncdf4 no existe en webR); lo usan las soluciones.
lon <- seq(-82, -77, by = 0.5); lat <- seq(1, 8, by = 0.5); meses <- 0:59
tsm <- rast(nrows = length(lat), ncols = length(lon), nlyrs = length(meses),
            xmin = -82.25, xmax = -76.75, ymin = 0.75, ymax = 8.25)
for (k in seq_along(meses)) {
  base <- 28 - 0.35 * (lat - 1); ciclo <- 1.2 * sin(2 * pi * meses[k] / 12)
  evento <- if (meses[k] %in% 24:33) 2.6 - 0.35 * (lat - 1) else 0 * lat
  m <- outer(base + evento, rep(1, length(lon))) + ciclo + rnorm(length(lon) * length(lat), sd = 0.15)
  tsm[[k]] <- rast(m[nrow(m):1, ], extent = ext(tsm))
}
```

'''

BLOQUE = re.compile(r"^```\{r\}\n((?:#\|[^\n]*\n)*)(.*?)^```[ \t]*$", re.M | re.S)


def paquetes(texto: str) -> list[str]:
    usados = re.findall(r"(?:library|require)\(([A-Za-z0-9.]+)\)|\b([A-Za-z][A-Za-z0-9.]+)::", texto)
    nombres = {a or b for a, b in usados}
    return sorted(n for n in nombres if n not in SIN_WEBR)


def convertir(ruta: Path) -> str:
    s = ruta.read_text(encoding="utf-8")
    if "engine: knitr" in s:
        return f"{ruta.name}: ya convertido"
    fin = s.index("\n---\n", 4)
    fm, cuerpo = s[:fin], s[fin + 5:]
    pkgs = paquetes(cuerpo)
    nueve = ruta.name.startswith("09-")
    # en el orden del módulo: el último cargado gana (p. ej. terra::extract sobre tidyr::extract)
    orden = list(dict.fromkeys(re.findall(r"library\(([A-Za-z0-9.]+)\)", cuerpo)))
    cargar = [f"library({p})" for p in orden if p in pkgs]
    fijos, vivos = 0, 0

    def cambiar(m: re.Match) -> str:
        nonlocal fijos, vivos
        opciones, codigo = m.group(1), m.group(2)
        etiqueta = re.search(r"#\| label: (\S+)", opciones)
        etiqueta = etiqueta.group(1) if etiqueta else ""
        if "#| eval: false" in opciones or (nueve and etiqueta in FIJOS_09):
            fijos += 1
            return m.group(0)
        vivos += 1
        pie = re.search(r'#\| fig-cap: "(.*)"\s*\n', opciones)
        opciones = re.sub(r"#\| fig-cap: .*\n", "", opciones)
        extra = "" if "#| warning" in opciones else "#| warning: false\n"   # como execute.warning/message del libro
        bloque = "```{webr}\n" + opciones + "#| autorun: true\n" + extra + codigo + "```"
        if nueve and etiqueta == "soluciones":
            bloque = TSM_09 + bloque
        if pie:
            bloque += f"\n\n::: {{.pie-live}}\n{pie.group(1)}\n:::"
        return bloque

    cuerpo = BLOQUE.sub(cambiar, cuerpo)

    if nueve:   # el bloque `paquetes` queda fijo (carga ncdf4); su contenido, sin ncdf4, va al oculto
        p = re.search(r"#\| label: paquetes\n(.*?)```", cuerpo, re.S).group(1)
        oculto = "\n".join(l for l in p.splitlines() if "ncdf4" not in l and not l.startswith("library("))
    else:
        oculto = ""
    setup = ("```{webr}\n#| include: false\n#| autorun: true\n# Carga los paquetes sin mensajes de arranque.\n"
             "options(tidyverse.quiet = TRUE)\nsuppressPackageStartupMessages({\n  "
             + "\n  ".join(cargar) + "\n})\n" + (oculto.strip() + "\n" if oculto.strip() else "") + "```\n")

    fm = fm.replace("format: html\n", "")
    # quarto-live carga webr.packages en este orden: el del módulo (el último gana en los conflictos)
    pkgs = sorted(pkgs, key=lambda x: (orden.index(x) if x in orden else 99, x))
    fm += "\nengine: knitr\nwebr:\n  packages: [" + ", ".join(pkgs) + "]"
    ruta.write_text(fm + "\n---\n\n" + INCLUDE + "\n\n" + setup + cuerpo, encoding="utf-8")
    return f"{ruta.name}: {vivos} ejecutables, {fijos} fijos, paquetes: {', '.join(pkgs)}"


if __name__ == "__main__":
    archivos = [Path(a) for a in sys.argv[1:]] or sorted(RAIZ.glob("[0-9][0-9]-*.qmd"))
    for a in archivos:
        print(convertir(RAIZ / a.name))
