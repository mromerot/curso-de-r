"""Prueba (2026-12-12): presentación «ejemplo fijo + caja para practicar».

Para cada bloque de R del módulo:
  1. el bloque original queda fijo (código + resultado o figura, con su pie), como antes de webR;
  2. si define objetos, un bloque webR oculto lo corre al cargar, para que cualquier caja
     funcione sin haber hecho las anteriores;
  3. debajo, una caja webR vacía (ejercicio, entorno global) para escribir el código, con
     «Ver solución» = el mismo código.
Los bloques eval:false y los que solo cargan paquetes quedan solo fijos. Las soluciones de
«Ejercicios» siguen en su recuadro plegable; antes de él va una caja libre para resolverlos.

Uso: python3 _scripts/a_ejercicios.py 03-visualizacion [04-... ...]  (fuente: el módulo en 97fa5a4, antes de webR;
la cabecera y el bloque de paquetes se toman del módulo actual).
"""
import re, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from a_webr import FIJOS_09, TSM_09     # cadena NetCDF del 9: queda fija; tsm se recrea oculto

mod = sys.argv[1]
actual = Path(f"{mod}.qmd").read_text()
orig = subprocess.run(["git", "show", f"97fa5a4:{mod}.qmd"], capture_output=True, text=True, check=True).stdout

# cabecera nueva (front matter + include + bloque oculto de paquetes) del módulo actual
fin_setup = actual.index("```\n", actual.index("suppressPackageStartupMessages")) + 4
cabecera = actual[:fin_setup]
cuerpo = orig[orig.index("\n---\n", 4) + 5:]

BLOQUE = re.compile(r"^```\{r\}\n((?:#\|[^\n]*\n)*)(.*?)^```[ \t]*$", re.M | re.S)
n = 0
nueve = mod.startswith("09-")

def caja(m):
    global n
    opciones, codigo = m.group(1), m.group(2)
    lineas = [l for l in codigo.splitlines() if l.strip() and not l.strip().startswith("#")]
    if "eval: false" in opciones or all(re.match(r"\s*(library|options|suppress)", l) for l in lineas):
        return m.group(0)
    lab = re.search(r"#\| label: (\S+)", opciones)
    etiqueta = lab.group(1) if lab else ""
    if etiqueta.startswith("solucion"):
        return m.group(0)
    if nueve and etiqueta in FIJOS_09:
        return m.group(0) + ("\n\n" + TSM_09 if etiqueta == "terra-netcdf" else "")
    if etiqueta in ("paquetes", "setup"):   # bloque de preparación: corre oculto, sin caja
        return m.group(0) + "\n\n```{webr}\n#| include: false\n#| autorun: true\n#| warning: false\n" + codigo + "```\n"
    n += 1
    eid = f"ej-{lab.group(1) if lab else n}"
    fig = "".join(l + "\n" for l in opciones.splitlines() if re.match(r"#\| fig-(width|height)", l))
    out = m.group(0) + "\n"
    if re.search(r"<-|\bdata\(|\bset\.seed\(", codigo):
        out += "\n```{webr}\n#| include: false\n#| autorun: true\n#| warning: false\n" + codigo + "```\n"
    out += (f"\n```{{webr}}\n#| exercise: {eid}\n#| envir: global\n#| warning: false\n{fig}"
            "# Escribe aquí el código de arriba y pulsa «Ejecutar».\n\n```\n"
            f"\n::: {{.solution exercise=\"{eid}\"}}\n```{{webr}}\n#| exercise: {eid}\n#| solution: true\n"
            + codigo + "```\n:::\n")
    return out

cuerpo = BLOQUE.sub(caja, cuerpo)
libre = ('```{webr}\n#| exercise: ej-libre\n#| envir: global\n#| warning: false\n'
         '# Resuelve aquí los ejercicios.\n\n```\n\n')
i = cuerpo.find("## Ejercicios")       # caja libre antes del primer recuadro plegable de soluciones
j = cuerpo.find('::: {.callout-note collapse="true"}', i) if i >= 0 else -1
if j >= 0:
    cuerpo = cuerpo[:j] + libre + cuerpo[j:]
Path(f"{mod}.qmd").write_text(cabecera + cuerpo)
print(mod, "cajas de práctica:", n)
