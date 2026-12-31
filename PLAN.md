# Plan

## Decisiones

Se cierran en la fase 0, porque son caras de cambiar después.

- **Variante:** español neutro (*tú*/*ustedes*, sin regionalismos de ningún país).
- **Original:** versión USA en inglés, dos discos: SLUS-20892 (disco 1) y SLUS-21133 (disco 2).
- **Otra versión de apoyo:** la japonesa, solo para género, sujeto omitido y trato (E-1), como en Episode I. Discos SLPS-25368 y SLPS-25369; va en `support` de `loc.json`.
- **Terminología oficial:** no hay traducción oficial al español de Xenosaga. Fuente oficial parcial: los Xenoblade en español, en los términos que comparten (G-1). Mandan el glosario, las fichas y los tratos de [Xenosaga Episode I](https://github.com/nox-traducciones/xenosaga-episode-i); los nombres propios y términos de la serie quedan como en el inglés oficial.
- **Pruebas:** en PCSX2. Entrega: un parche xdelta por disco, sobre las ISO USA.
- **Sin spoilers:** los documentos, los commits y el chat nombran zonas o archivos, nunca hechos de la historia.
- **Contenido del repo:** solo la traducción y las herramientas propias; nunca archivos del juego.

## Fases

Cada fase cierra con su pull request (sin firma; lo fusiona el usuario). `loc.py progress --readme` lee estas casillas: la primera sin marcar es la etapa actual del README, y el estado de cada fase va a `status.json`, para la web.

### Fase 0. Decisiones

- [x] Cerrar las decisiones de arriba con el usuario.
- [x] Revisar con el usuario la base de STYLE.md: lo que no aplique se borra.
- [x] Repo en GitHub con las reglas comunes (`loc.py repo --apply --github`, REPO.md del kit).

### Fase 1. Prueba técnica

Antes de esto no se decide nada más.

- [x] Extraer los archivos del juego, a una carpeta fuera del repo.
- [x] Adaptador: exportar el texto al formato común (`source` de `loc.json`) e importarlo de vuelta.
- [x] Ida y vuelta idéntica: exportar e importar sin cambios da los mismos archivos.
- [x] Caracteres: si la fuente tiene las letras españolas, o cómo se agregan (T-5).
- [x] Textos fijos del ejecutable y de la tarjeta de memoria (`tools/exe.py`).
- [x] Imágenes con texto: inventario y transcripción (TECH.md).
- [x] Imágenes con texto: redibujarlas (22 resúmenes y los rótulos).
- [x] Versión japonesa de apoyo: extraerla y conectarla a cada línea (`tools/support.py`).
- [x] Límites: bytes, ancho y renglones de cada tipo de texto (T-3, T-4), y sus chequeos en `hooks`.
- [x] Pseudolocalización: todo el texto más largo y con letras españolas, en el juego, para ver cortes y glifos que faltan (las pantallas que faltan ver, en PENDING.md).
- [x] Completar TECH.md y `loc.json` (`codes`, `fixed_break`, `excluded`, `sections`).

### Fase 2. Inventario y costo

- [x] Volumen por sección (`loc.py progress`).
- [x] Costo estimado por sección, antes de empezarla.

Medido en `campo-001` (160 líneas, 13.800 caracteres): traductor, 109.000 tokens; revisor, 136.000; corrector, 86.000; editor, 57.000. En total, unos 390.000. La primera estimación, 130.000 por lote y 6,4 M en total, se quedaba corta: con las 18 líneas del set de oro cada agente ya gasta entre 73.000 y 97.000, casi todo en leer las reglas. Por eso conviene un lote más grande. Comprobado en `historia-001`, con 600 líneas y 25.000 caracteres: unos 495.000 tokens (traductor, 140.000; revisor, 172.000; corrector, 121.000; editor, 62.000), un 30 % menos por carácter, con los hallazgos repartidos por igual en todo el lote. El piloto entero, 2.312 líneas, costó unos 2,5 M. Los seis lotes siguientes (`interfaz-002`, `secundarias-002`, `combate-002`, `historia-002`, `historia-003` y `campo-002`; 2.916 líneas, 135.000 caracteres) costaron unos 2,9 M. Los cuatro siguientes (`historia-004`, `historia-005`, `campo-003` y `campo-004`; 1.633 líneas, 95.000 caracteres) costaron unos 1,7 M. Otros cuatro (`campo-005` a `campo-008`; 1.127 líneas, 106.000 caracteres), unos 1,7 M. Otros cuatro (`campo-009` a `campo-012`; 1.165 líneas, 103.000 caracteres), unos 1,7 M. Los cuatro últimos (`campo-013` a `campo-016`; 1.052 líneas, 87.000 caracteres), unos 1,7 M. Con eso termina la traducción.

| Sección | Líneas | Palabras | Lotes de 13.000 caracteres | Tokens así | Tokens con lotes del doble |
|---|---:|---:|---:|---:|---:|
| Campo | 5.027 | 74.004 | 30,1 | 11,7 M | 7,1 M |
| Historia | 3.111 | 21.176 | 8,9 | 3,5 M | 2,1 M |
| Combate | 1.830 | 8.519 | 3,2 | 1,3 M | 0,8 M |
| Secundarias | 538 | 6.100 | 2,4 | 0,9 M | 0,6 M |
| Objetos y equipo | 790 | 4.116 | 1,7 | 0,7 M | 0,4 M |
| Interfaz | 716 | 2.485 | 1,1 | 0,4 M | 0,3 M |
| Criaturas | 123 | 236 | 0,1 | 0,0 M | 0,0 M |
| Lugares | 79 | 120 | 0,0 | 0,0 M | 0,0 M |
| **Total** | **12.214** | **116.756** | **47,5** | **18,5 M** | **11,2 M** |

El glosario costó unos 0,9 M de tokens (tres terminólogos) y las fichas, 0,8 M (tres perfiladores). La tabla no cuenta el glosario, las fichas, las líneas delicadas ni el redibujo de las imágenes.

### Fase 3. Glosario y fichas

- [x] Glosario: visto bueno del usuario a los términos heredados de Xenosaga Episode I (ya están en la tabla).
- [x] Glosario: el terminólogo propone las filas de lo nuevo.
- [x] Fichas de personajes: 25, y una tabla con los secundarios.
- [x] DECISIONS.md y PENDING.md al día.

### Fase 4. Set de oro

Obligatorio: sin él, `loc.py prepare` no arma lotes.

- [x] Elegir con el usuario los casos reales (al menos uno de cada tipo; mejor dos o tres): 18.
- [x] Aprobarlo (`loc.py golden approve`).
- [x] Probar a los agentes (`loc.py golden prepare`, traductor, revisor y corrector, `loc.py golden score`) hasta que pase: `oro-001`, 17 de 18, aceptada por el usuario. Costó unos 255.000 tokens.

### Fase 5. Piloto

- [x] Un primer lote de cada tipo de texto con el equipo completo: `campo-001`, `historia-001`, `menus-001`, `objetos-001`, `combate-001` y `secundarias-001`.
- [ ] Ajustar documentos y roles con lo que salga (y volver a pasar el set de oro si cambia un prompt).

### Fase 6. Traducción
- [x] Interfaz
- [x] Objetos y equipo
- [x] Criaturas
- [x] Lugares
- [x] Historia
- [x] Secundarias
- [x] Campo
- [x] Combate

### Fase 7. Prueba en el juego

- [ ] Jugar con la traducción completa y anotar cortes, cajas que se pasan, glifos que faltan y texto que quedó sin traducir.

### Fase 8. Entrega

- [ ] Instalador o parche, probado con una copia limpia del juego.
- [ ] `project.json` completo: plataforma, requisitos, pasos de instalación y descargas (REPO.md).
- [ ] CHANGELOG.md y versión: `0.x` mientras sea de prueba (beta), `1.0` cuando esté lista (REPO.md, «Versiones»).
- [ ] Publicación en GitHub (release con la etiqueta `vX.Y.Z`).
