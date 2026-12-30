# Herramientas

Lo que se programó para este juego: el adaptador del kit y lo propio. Lo que se corre a mano va con su comando.

| Script | Qué hace |
|---|---|
| `adapter.py` | Adaptador del kit: `python3 tools/adapter.py export`, `import [--pseudo] [--disc N]`, `roundtrip [--rewrite]` |
| `formats.py` | Formatos de los archivos con texto (`.sbl`, `.txd`, `batdat.us`, subtítulos, `iwase`) |
| `exe.py` | Textos fijos del ejecutable y de `OV02.OVL` |
| `arx.py` | Compresión ARX (pantalla de título) |
| `text.py` | Codificación del texto del juego |
| `hooks.py` | Ganchos de `loc.py check` |
| `xsarc.py` | Índices de los contenedores `XENOSAGA.*` |
| `iso.py` | Leer y reconstruir las ISO |
