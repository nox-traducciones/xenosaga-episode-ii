# Reglas técnicas

Lo que el juego necesita para que el texto no se rompa. Cada regla tiene un número para citarla, y la mayoría la controla `loc.py check` (el chequeo va entre paréntesis). Salen de cómo está hecho el juego, del adaptador y de la sección 8 del encargo: una traducción nunca puede romper el archivo.

Plantilla del kit: los números quedan; lo de cada regla se completa con lo que muestre la prueba técnica de este juego (PLAN, fase 1). Lo que no aplique se borra.

## Cómo está hecho el juego

Lo que mostró la prueba técnica (fase 1). Las herramientas están en `tools/`; las ISO y lo extraído, en `../local/xenosaga-episode-ii/` (fuera del repo).

- **Discos:** dos DVD de una capa. El ejecutable (`SLUS_208.92` y `SLUS_211.33`), los overlays y el grupo 0 de contenedores (`XENOSAGA.00`–`.02`) son idénticos en los dos; el disco 1 suma el grupo 1 y el disco 2, el grupo 2 (escenas en video). El texto del grupo 0 se exporta una vez y se escribe en los dos.
- **Contenedores:** como en Xenosaga I, pero el índice guarda los nombres abreviados respecto al anterior (`tools/xsarc.py`). Un archivo que ya no entra en sus sectores va al final del último contenedor del grupo y se corrige su entrada (`tools/adapter.py`). Al original le quedan 25 MB (disco 1) y 14 MB (disco 2) para llegar al límite de un DVD de una capa (4.707.319.808 bytes); con la pseudolocalización, los dos entran.
- **Texto** (`tools/formats.py` explica cada formato): guiones `cf/en/*.sbl` (campo y eventos) y `model/map/en/*.sbl` (mensajes del combate); `yosikawa/*.txd` (menús, tutorial y lugares); `yamamoto/batdat.us` (personajes, enemigos, éteres, habilidades, objetos y ataques); `movie/en/*.txt` (subtítulos, con su tiempo); `iwase/*.txt` (misiones, ciudadanos y tesoros; los `*2.txt` son la versión japonesa, sin uso). Todos usan posiciones que se recalculan, pero la memoria del juego pone topes (abajo).
- **Quien habla:** en los guiones de campo va delante del texto, `[Nombre]`. Se exporta aparte (`nombres#NNNN`, una vez por nombre) y llega a cada línea como `speaker`; el adaptador lo vuelve a poner. Los eventos (`sc8xxx`) y los subtítulos no dicen quién habla. Los perfiladores lo dedujeron en 2.875 de 3.088 líneas: está en `../local/xenosaga-episode-ii/voices.jsonl` (fuera del repo, porque cuenta parte de la historia) y el export lo pone en la nota de cada línea, «habla (deducido)».
- **Fuente:** `font0.us` y `font1.us` ya traen Latin-1 completo en la parte proporcional: á é í ó ú ü ñ, sus mayúsculas, ¡ ¿ « ». El juego lee un byte alto suelto como letra Latin-1 (`xglFont`, 0x194dd0 y 0x1979e0): no hace falta tocar la fuente. `tools/text.py` codifica.
- **Lectores que van de a dos:** varias rutinas del menú (barra de ayuda, misiones, ciudadanos) dan por hecho que un byte alto es siempre el primero de dos. Con letras españolas sueltas parten la «é» o se saltan el 00 del final y siguen con el texto siguiente. El import cambia esas instrucciones del ejecutable (`exe.PATCHES`, cada una con su motivo). Los `iwase/*.txt`, que el original guarda en Shift-JIS, se escriben en la codificación del juego.
- **Topes de memoria** (`formats.FIELDS`, `FILES` y `SCRIPT`; el import se detiene si algo los pasa): `batdat.us`, 82.176 bytes (el original ocupa 75.556: queda un 27 % sobre su texto; al pasarse, el juego se cuelga antes del título); `MainMenu.txd`, 16.384; `Tutorial.txd`, 8.192; cada guion de campo con sus textos, 131.072. Misiones, ciudadanos y tesoros se copian a registros de campos fijos: el import agranda los que apretaban (lugar, cliente, título, nombre, afición) y cada línea lleva su `max`.
- **Fuentes pequeñas de los menús** (rutinas 0x21a7d8, 0x21abe8 y 0x21afe8): tres fuentes dibujadas en texturas, para los nombres y el lugar del menú principal y los títulos de las ventanas. Solo tenían letras y cifras ASCII y se saltaban lo demás. El import les agrega á é í ó ú ü ñ y sus mayúsculas (`tools/menufont.py`): las compone con la letra original más la tilde, las pone en zonas libres de `yosikawa/font.xtx` y `battle01.xtx`, y mete en el ejecutable una rutina que las busca. No dibujan ¿ ¡ « » ni comas: se los saltan, como el original. Comprobado en el juego.
- **Textos fijos del ejecutable** (`tools/exe.py`): 124, entre rótulos de los menús y del combate, ayudas de misiones, ciudadanos y Segment File, cambio de disco y tarjeta de memoria al arrancar. Cada disco trae el ejecutable, que incluye una copia de `OV02.OVL`, y el archivo suelto: se escriben los dos. Un texto que no entra en su lugar se muda al espacio de los mensajes de error de las bibliotecas (CRI, libmpeg), donde el mismo `lui` sirve, y solo cambia el `addiu` de cada uso: el mapa de memoria no se toca. Los de cambio de disco y tarjeta de memoria no se pueden mudar y llevan `max`.
- **Imágenes con texto:** el original se transcribió a mano en `../local/xenosaga-episode-ii/images.jsonl` y se exporta como `img/`. El import redibuja solo las que cambian; ninguna cambia de tamaño en el disco.
  - **Imágenes enteras** (`tools/pictures.py`): los 22 resúmenes (`yajima/synopsis/*.jpg`, con el texto sobre una foto: se borra por brillo, se rellena con los colores de alrededor y se escribe encima), el final, la pantalla de derrota, el ajuste de pantalla y el menú del título (`yajima/titleobj.xtx`, comprimido con ARX, `tools/arx.py`). El salto de renglón de los resúmenes es libre: lo pone el import, y achica la letra si hace falta.
  - **Rótulos de las texturas** (`tools/labels.py`): menús, controles, U.M.N., Segment File y combate. Cada uno se compone con una fuente libre parecida (`tools/fonts/`, todas OFL) y los colores y el brillo del original. Si pide más ancho, se muda a una zona libre de su textura y se corrige su entrada en la tabla de sprites del ejecutable (0x3E7EE0), con un corrimiento que lo deja centrado (rutina 0x21a758). Los mensajes de golpe tienen su propia tabla en `OV01.OVL` (0xAB6608). «COMBATANT» y «RESERVE» están además en los paneles 3D del menú (`yosikawa/model/atk.txy` y `rsv.txy`).
  - **Formato:** `XTX\0`, posición de cada bloque desde 0x10 (ancho, DBW, alto; registros de 0x14) y los píxeles, subidos como PSMCT32 y leídos como PSMT8 o PSMT4 (`tools/gs.py`); las `.txy` de los modelos, igual con otra cabecera. `titleobj` es color directo.
  - **Quedan en inglés:** los carteles de los escenarios, la mira del campo («LOCK ON») y los iconos del combate con letras (MENU, SKL, BST).
- **Adaptador:** `export`, `import` (`--pseudo`; `--disc N` arma uno solo, y los dos pueden ir a la vez) y `roundtrip` (`--rewrite` rehace todas las cadenas con su mismo texto). Las dos pruebas dan archivos idénticos en los dos discos, salvo la codificación de los signos de `iwase/*.txt` en `--rewrite`.
- **Versión de apoyo** (`tools/support.py`, E-1): la japonesa (SLPS-25368 y SLPS-25369), en `../local/xenosaga-episode-ii/ja/original-{1,2}.iso`. Tiene los mismos contenedores, pero el texto de los guiones va dentro de cada guion (`cf/*.sb`, `model/map/*.bin`). `support.py` escribe `support.jsonl` con el japonés de 11.534 líneas de 12.270 y `loc.py` lo pone en cada lote. Menús, objetos, misiones y ciudadanos van por su número; los guiones, alineados por orden y por quien habla. Los subtítulos van por el tiempo en pantalla y las dos versiones no los parten igual: el japonés de una línea puede ser el de la vecina. Sin apoyo: el ejecutable, las imágenes y lo que solo tiene la USA.

## Códigos y saltos

- **T-1** Los códigos (variables, etiquetas, colores, nombres insertados) quedan intactos y en el mismo orden que en el original. Los reconoce la lista `codes` de `loc.json`. (`codigos`)
  - `£°`, el número de la ranura de la tarjeta de memoria: el juego lo busca en el texto y lo cambia por 1 o 2, así que puede ir en cualquier parte.
  - `●` (bytes A1 FC), en los mensajes del combate: espera el botón. Va donde está en el original, casi siempre al final: con texto detrás, el combate se queda parado.
  - `\(` y `\)`, marcas en misiones y ciudadanos: van en pareja, alrededor de lo mismo que en el original.
  - `%%`, el signo de porcentaje en algunos textos de campo.
  - `{0C808080}`, `{1903}` y demás entre llaves (solo en `exe/`): órdenes de la fuente (color, posición).
  - `$colRRGGBB;` y `$colcRRGGBB;`, color; `$zoomN;`, tamaño; `$rxN;` y `$ryN;`, posición; `&NN`, icono de botón; `<○>`, `<□>`, `<△>`, `<×>`, botones; `%x` (tutorial), órdenes del visor, por confirmar cuáles.
- **T-2** Saltos de línea: los fijos (`fixed_break` en `loc.json`) van exactamente donde están en el original, ni más ni menos. Los demás, si el adaptador parte los renglones, los pone el adaptador. (`saltos`)

## Espacio

- **T-3** La caja: ningún renglón puede pasar del ancho que permite el juego. Si el límite medido es el del original y no el de la pantalla, el aviso no obliga a recortar: se permiten abreviaturas reconocibles, pero nunca se quitan palabras ni se acorta de forma que se pierda el sentido. Si la forma completa no cabe, va completa y con su aviso, y se revisa en el juego. [IVA] (chequeo del proyecto, en `hooks`)
  - Escenas y videos: 478 por renglón, en unidades de la fuente (`hooks.width`); si se pasa, el renglón se descuadra y se corta. El juego los centra y no los parte.
  - Mensajes del combate: 445 por renglón y 5 renglones; no se parten solos y se cortan en el borde.
  - Diálogos de campo: el juego parte los renglones; la caja muestra 3 y se desplaza si hay más.
  - Textos dibujados: `loc.py check` avisa si un rótulo se angosta por debajo del 70 %, si un resumen no entra o si la fuente del rótulo no tiene una letra. «SEGMENT FILE» va letra por letra: dos palabras, de 7 y 4 letras.
  - Menús (`MainMenu.txd`, en las mismas unidades): barra de ayuda, 540 por renglón y 2 renglones; opciones, 210, y sus valores, 205; avisos del principio, 500; tarjeta de memoria, 611. Los demás rótulos no tienen un tope medido: se miran en la prueba en el juego.
- **T-4** Los textos con largo máximo en bytes (`max` en el lote) no pueden pasarlo: es un límite duro. Aquí lo tienen los de `exe/disco`, `exe/memoria` e `iwase/`. Cada letra ocupa 1 byte, salvo é, ä, ê, Ä, ®, × y los signos japoneses, que ocupan 2. (`bytes`)

## Caracteres

- **T-5** Solo se usan caracteres que tiene la fuente del juego. La fuente tiene todas las letras españolas, ¿ ¡ y « » (vistas en PCSX2); las pequeñas de los menús las agrega el import, sin ¿ ¡ « ». Una «¡» seguida de «ú» o «Ú» no se puede escribir: el juego lee los dos bytes como un solo signo, y `loc.py check` lo avisa. (`caracteres`)

## Qué se traduce

- **T-6** Lo que no se traduce ni cuenta (restos sin localizar, textos de prueba) va en `excluded` de `loc.json`. Aquí: el relleno de misiones con «xxxxxxxxxx», y los huecos sin uso de `MainMenu.txd` («Shion reserve», «-reserve-»), que los saca `hooks.excluded`.
- **T-7** Solo se traducen los textos que ve el jugador. Los nombres internos (archivos, etiquetas) no se exportan y no se tocan.
- **T-8** Toda línea del lote se traduce completa: ninguna queda vacía, igual al original ni con frases del original (o de la versión de apoyo) mezcladas. (`vacia`, `sin_traducir`, `ingles_mezclado`, `japones_mezclado`)
