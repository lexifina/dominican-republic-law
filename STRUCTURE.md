# Estructura

Derecho de la República Dominicana, por tipo de norma.

```
constitucion/                     La Constitución, un archivo por artículo (articulo-001.md), transitoria-NN.md,
                                  disposicion-final.md, preambulo.md y estructura.md (títulos y capítulos)
codigos/<nombre>/                 Los códigos: codigo-penal/ (Ley núm. 74-25 con la Ley núm. 44-26),
                                  codigo-procesal-penal/ (Ley orgánica núm. 97-25), codigo-tributario/ (Ley núm. 11-92)
leyes/<año>/ley-<núm>-<aa>/        Una ley, un archivo por artículo (leyes/2007/ley-53-07/articulo-001.md)
decretos/<año>/decreto-<núm>-<aa>/ Un decreto
resoluciones/<año>/resolucion-<núm>-<aa>/
                                  Una resolución del Congreso Nacional
international/<nombre>/           Tratados (convencion-americana-sobre-derechos-humanos/)
data/                             Gráficos de completitud y paths.json
tools/                            in_force_on.py (la norma en una fecha), test_repo.py, build.py y los demás scripts
vulnerabilities/, visualisations/ Detectores y gráficos de global-law
```

Ninguna carpeta tiene más de 1.000 entradas.

## Cambios de estructura

El 17 de diciembre de 2026 los tres códigos, que estaban en la raíz junto a `leyes/`, `decretos/` y `resoluciones/`,
pasaron a la nueva carpeta `codigos/` con el mismo nombre. El traslado es un commit de solo renombres
(`Kind: documentation`); los commits anteriores tienen los códigos en su ruta antigua. `data/paths.json` asigna a cada
carpeta antigua su carpeta actual, y `tools/in_force_on.py` lee un código por cualquiera de los dos nombres
(`python tools/in_force_on.py 2026-01-01 codigos/codigo-procesal-penal 1`).
