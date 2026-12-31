# Herramientas

Lo que se programó para este juego: el adaptador del kit y lo propio. Lo que se corre a mano va con su comando.

| Script | Qué hace |
|---|---|
| `adapter.py` | Adaptador del kit: `python3 tools/adapter.py export`, `import [--pseudo] [--disc N]`, `roundtrip [--rewrite]` |
| `formats.py` | Formatos de los archivos con texto (`.sbl`, `.txd`, `batdat.us`, subtítulos, `iwase`) |
| `exe.py` | Textos fijos del ejecutable y de `OV02.OVL` |
| `menufont.py` | Letras españolas en las fuentes pequeñas de los menús |
| `pictures.py` | Resúmenes, final, derrota, ajuste de pantalla y menú del título, en español |
| `captions.py` | Nombres de lugar al entrar a una zona, EXIT, misiones GS, «Loading...» y «○ button: Start» |
| `labels.py` | Rótulos dibujados en las texturas de los menús y del combate |
| `fonts/` | Fuentes libres (OFL) con las que se componen, con su licencia |
| `gs.py` | Texturas `.xtx` y `.txy`: leerlas y escribirlas |
| `arx.py` | Compresión ARX (pantalla de título) |
| `support.py` | Versión japonesa de apoyo, emparejada línea a línea: `python3 tools/support.py` |
| `text.py` | Codificación del texto del juego |
| `hooks.py` | Ganchos de `loc.py check` |
| `xsarc.py` | Índices de los contenedores `XENOSAGA.*` |
| `iso.py` | Leer y reconstruir las ISO |
