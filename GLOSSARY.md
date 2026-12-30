# Glosario

Términos fijos de la traducción. La guía de estilo está en [STYLE.md](STYLE.md).

## Reglas

- **G-1** Si la serie tiene una traducción oficial al español (otro juego, el anime, un manual), los términos que comparte con este juego llevan el nombre oficial. Se toma solo el término; el registro es siempre el de esta traducción. Fuente: los Xenoblade (1 DE, 2, 3 y X DE), en los términos que comparten con este juego [DECISIONS 2026-12-29]. [IVA]
- **G-2** Lo propio de este juego se decide aquí. Hasta que esté decidido, el término va a [PENDING.md](PENDING.md) con una propuesta. [IVA]
- **G-3** Un término de esta tabla se usa igual en todo el juego. `loc.py check` avisa cuando el original lo tiene y la traducción no (`glosario`). [Encargo §6]

## Cómo se arma

1. El terminólogo revisa los candidatos (los de la fuente oficial, si hay, y los términos de sistema del juego) y propone las filas: *oficial* si es el mismo término, o *por decidir* si significa otra cosa en este juego.
2. Las filas *oficial* entran a la tabla. Las *por decidir* van a [PENDING.md](PENDING.md) para que las decida el usuario.

## Términos

Por sección. *Oficial* (G-1) o *decidido* por el usuario (G-2), con fecha. La primera columna es el original en inglés; `loc.py` lee toda tabla cuya cabecera empiece por `

Las filas *XS1 fecha* se heredan de Xenosaga Episode I [DECISIONS 2026-12-27]: son los términos de su glosario que también salen en el texto de este juego.

### Nombres propios y términos de la serie

| Inglés | Español | Fuente | Nota |
|---|---|---|---|
| KOS-MOS | KOS-MOS | XS1 2026-11-27 | Personaje: androide de combate desarrollado por Vector. Femenino. En mayúsculas y con guion. |
| Shion Uzuki | Shion Uzuki | XS1 2026-11-27 | Personaje: protagonista, ingeniera de Vector. Femenino. Se la nombra «Shion» o «Uzuki». |
| MOMO | MOMO | XS1 2026-11-27 | Personaje: Realian. Femenino. Siempre en mayúsculas. |
| Ziggy | Ziggy | XS1 2026-11-27 | Personaje: cyborg. Apodo de «Ziggurat 8». |
| Ziggurat 8 | Ziggurat 8 | XS1 2026-11-27 | Designación completa de Ziggy; también nombre de quien habla. |
| Ziggurat | Ziggurat | XS1 2026-11-27 | Modelo de cyborg («Ziggurat Industries»); también Ziggy cuando se presenta. |
| Jr. | Jr. | XS1 2026-11-27 | Personaje. |
| Gaignun Kukai | Gaignun Kukai | XS1 2026-11-27 | Personaje: director de la Kukai Foundation. Se lo nombra «Gaignun». |
| Kukai | Kukai | XS1 2026-11-27 | Apellido y nombre de la Kukai Foundation. |
| chaos | chaos | XS1 2026-11-27 | Personaje, tripulante del Elsa. |
| Matthews | Matthews | XS1 2026-11-27 | Personaje: capitán del Elsa. |
| Hammer | Hammer | XS1 2026-11-27 | Personaje: tripulante del Elsa (navegante). |
| Tony | Tony | XS1 2026-11-27 | Personaje: tripulante del Elsa (piloto). |
| Cherenkov | Cherenkov | XS1 2026-11-27 | Personaje: oficial de la Woglinde (comandante). |
| Virgil | Virgil | XS1 2026-11-27 | Personaje: oficial de la Woglinde (teniente). |
| Swaine | Swaine | XS1 2026-11-27 | Personaje: sargento. Habla como «Sgt. Swaine». |
| Miyuki Itsumi | Miyuki Itsumi | XS1 2026-11-27 | Personaje. Se la nombra «Miyuki». |
| Albedo | Albedo | XS1 2026-11-27 | Personaje. |
| Margulis | Margulis | XS1 2026-11-27 | Personaje (comandante). |
| Joachim Mizrahi | Joachim Mizrahi | XS1 2026-11-27 | Personaje, científico. «Mizrahi» solo es el apellido. |
| Juli Mizrahi | Juli Mizrahi | XS1 2026-11-27 | Personaje. |
| Shelley | Shelley | XS1 2026-11-27 | Personaje: secretaria de Gaignun, en la Kukai Foundation. |
| Mary | Mary | XS1 2026-11-27 | Personaje: secretaria de Gaignun, en la Kukai Foundation. |
| Helmer | Helmer | XS1 2026-11-27 | Personaje: representante de Second Miltia. |
| Luty | Luty | XS1 2026-11-27 | Personaje secundario (niña) de la Kukai Foundation. |
| Johnny | Johnny | XS1 2026-11-27 | Personaje secundario de la Kukai Foundation. |
| Mina | Mina | XS1 2026-11-27 | Personaje secundario: la chica del mostrador. |
| King | King | XS1 2026-11-27 | Personaje: jefe de una pandilla. |
| Scott | Scott | XS1 2026-11-27 | Personaje: ayudante del Profesor (habla como «Assistant Scott»). |
| Febronia | Febronia | XS1 2026-11-27 | Personaje. |
| Pellegri | Pellegri | XS1 2026-11-27 |  |
| Kevin | Kevin | XS1 2026-11-27 |  |
| Wilhelm | Wilhelm | XS1 2026-11-27 |  |
| Jin | Jin | XS1 2026-11-27 |  |
| Yuriev | Yuriev | XS1 2026-11-27 |  |
| Woglinde | Woglinde | XS1 2026-11-27 | Nave de la Federación. Artículo: «la Woglinde». |
| Elsa | Elsa | XS1 2026-11-27 | Nave de Matthews. Artículo: «el Elsa». |
| Durandal | Durandal | XS1 2026-11-27 | Nave de la Kukai Foundation. Artículo: «el Durandal». |
| Dämmerung | Dämmerung | XS1 2026-11-27 |  |
| Proto Merkabah | Proto Merkabah | XS1 2026-11-27 | Nombre propio de un lugar. |
| Encephalon | Encéfalo | XS1 2026-11-30 | Espacio virtual de Vector al que se entra por inmersión («Encephalon dive» → «inmersión en el Encéfalo»); también rótulo de lugar en los mapas. Oficial en Xenoblade 2 («Encéfalo»). |
| Miltia | Miltia | XS1 2026-11-27 | Planeta. |
| Ariadne | Ariadne | XS1 2026-11-27 | Planeta. |
| Pleroma | Pleroma | XS1 2026-11-27 |  |
| Nephilim | Nephilim | XS1 2026-11-27 |  |
| Gnosis | Gnosis | XS1 2026-11-27 | Término de la serie. Igual en singular y plural («los Gnosis»). |
| Realian | Realian | XS1 2026-11-27 | Término de la serie. Plural «Realians», como en el original. |
| A.G.W.S. | A.G.W.S. | XS1 2026-11-27 | Sigla de «Anti-Gnosis Weapon System». |
| U.M.N. | U.M.N. | XS1 2026-11-27 | Sigla de «Unus Mundus Network», la red. Con punto final. Siempre en femenino («la U.M.N.»), también en departamentos y organismos. |
| U-TIC | U-TIC | XS1 2026-11-27 | Artículo: «la U-TIC (organización)». |
| U.R.T.V. | U.R.T.V. | XS1 2026-11-27 |  |
| U-DO | U-DO | XS1 2026-11-27 |  |
| Zohar | Zohar | XS1 2026-11-27 | Término de la serie. |
| T.C. | T.C. | XS1 2026-11-27 | Era del calendario («T.C. 4767»). Con punto final. |
| M.W.S. | M.W.S. | XS1 2026-11-27 | Sigla de un sistema de combate que se compara con el A.G.W.S. Con punto final. |
| Vector | Vector | XS1 2026-11-27 |  |
| Xenosaga | Xenosaga | XS1 2026-11-27 | Título de la serie. |
| EVS | EVS | XS1 2026-11-27 | Sigla del simulador de entornos. |
| Erde Kaiser | Erde Káiser | XS1 2026-11-30 | Nombre propio de un robot gigante. Oficial en Xenoblade 2 («Erde Káiser»). |
| Simeon | Simeon | XS1 2026-11-27 |  |

### Sistema

| Inglés | Español | Fuente | Nota |
|---|---|---|---|
| HP | HP | XS1 2026-11-30 |  |
| EP | EP | XS1 2026-11-30 |  |
| Skill | Habilidad | XS1 2026-11-30 |  |
| Skills | Habilidades | XS1 2026-11-30 |  |
| Boost Gauge | Barra de Impulso | XS1 2026-11-30 |  |
| Evasion | Evasión | XS1 2026-11-30 |  |
| rare item | objeto raro | XS1 2026-11-30 |  |
| Non-elemental | No elemental | XS1 2026-11-30 |  |
| One enemy | Un enemigo | XS1 2026-11-30 |  |
| One ally | Un aliado | XS1 2026-11-30 |  |
| All enemies | Todos los enemigos | XS1 2026-11-30 |  |
| All allies | Todos los aliados | XS1 2026-11-30 |  |
| Ether Shield | Escudo etérico | XS1 2026-11-30 |  |
| Poison Guard | Antiveneno | XS1 2026-11-30 | serie de 20 nombres con la misma regla («Prevents "X"»). |
| Slow Guard | Antilentitud | XS1 2026-11-30 |  |
| Lost Guard | Antipérdida | XS1 2026-11-30 |  |
| Bind Guard | Antiatadura | XS1 2026-11-30 |  |
| EP Guard | Anti-EP | XS1 2026-11-30 |  |
| Normal Attack | Ataque normal | XS1 2026-11-30 |  |
| Event Slot | Casilla de evento | XS1 2026-11-30 |  |
| save point | punto de guardado | XS1 2026-11-30 | diálogos y descripciones de objetos («Save Points only»). |

### Cargos y tratamientos

| Inglés | Español | Fuente | Nota |
|---|---|---|---|
| Chief Uzuki | jefa Uzuki | XS1 2026-11-30 |  |
| Assistant Chief | subjefe | XS1 2026-11-30 | cargo en la Woglinde; el texto dice «he isn't here» (masculino). |
| Captain | capitán | XS1 2026-11-30 | cargo común; minúscula a media frase. |
| the Captain | el capitán | XS1 2026-11-30 |  |
| Captain Matthews | capitán Matthews | XS1 2026-11-30 |  |
| Commander | comandante | XS1 2026-11-30 | cargo común. |
| Commander Cherenkov | comandante Cherenkov | XS1 2026-11-30 |  |
| Lieutenant | teniente | XS1 2026-11-30 | grado común. |
| Lieutenant Virgil | teniente Virgil | XS1 2026-11-30 |  |
| Director Gaignun | director Gaignun | XS1 2026-11-30 | cargo común. («Representative Director Gaignun», una vez: «director representante Gaignun».) |
| Representative Helmer | representante Helmer | XS1 2026-11-30 | cargo común (de Second Miltia). |
| Professor | Profesor | XS1 2026-11-30 | lenguaje común; es también el nombre de quien habla, y ahí va con mayúscula. |
| the Professor | el profesor | XS1 2026-11-30 |  |
| Assistant Scott | Ayudante Scott | XS1 2026-11-30 | es el ayudante del Profesor; «asistente» también vale, pero «ayudante» es más claro para un laboratorio. |
| Little Master | joven amo | XS1 2026-11-30 | trato que la gente de Gaignun le da a Jr.; lenguaje común, en español neutro. «Señorito» suena a España. Minúscula a media frase, también como vocativo. |
| Master Gaignun | señor Gaignun | XS1 2026-11-30 | trato de la misma gente que dice «Little Master»; «amo Gaignun» haría pareja con «joven amo», pero suena forzado. |
| Ms. Uzuki | señorita Uzuki | XS1 2026-11-30 |  |
| Mommy | mami | XS1 2026-11-30 | Cómo nombra MOMO a su madre; infantil, como el inglés. |
| Daddy | papi | XS1 2026-11-30 | Cómo nombra MOMO a su padre; también Shion, de niña, en su recuerdo. |
| Roger | Recibido | XS1 2026-12-01 | respuesta por radio (escenas, combate). |
| Affirmative | Afirmativo | XS1 2026-12-01 | respuesta militar (escenas); no se confunde con «Entendido». |

### Organizaciones

| Inglés | Español | Fuente | Nota |
|---|---|---|---|
| Federation | Federación | XS1 2026-11-30 |  |
| Galaxy Federation | Federación Galáctica | XS1 2026-11-30 |  |
| Federation government | gobierno de la Federación | XS1 2026-11-30 |  |
| Federation Fleet | Flota de la Federación | XS1 2026-11-30 |  |
| Kukai Foundation | Fundación Kukai | XS1 2026-11-30 |  |
| the Foundation | la Fundación | XS1 2026-11-30 |  |
| U-TIC Organization | Organización U-TIC | XS1 2026-11-30 | «U-TIC» queda; «Organization» es lenguaje común. |
| Vector First R&D Division | Primera División de I+D de Vector | XS1 2026-11-30 |  |
| First R&D | Primera División de I+D | XS1 2026-11-30 |  |
| Second R&D | Segunda División de I+D | XS1 2026-11-30 |  |
| Second Division | Segunda División | XS1 2026-11-30 |  |
| Third Division | Tercera División | XS1 2026-11-30 |  |
| Marine | infante de marina | XS1 2026-11-30 | lenguaje común; «marine» es anglicismo. |
| Marines | infantes de marina | XS1 2026-11-30 |  |
| Headquarters | sede central | XS1 2026-11-30 | lenguaje común; el sentido depende de quién habla. |
| HQ | cuartel general | XS1 2026-11-30 |  |
| U.M.N. Control Center | Centro de Control de la U.M.N. | XS1 2026-11-30 |  |
| Seraphim Sisters | Seraphim Sisters | XS1 2026-11-30 | nombre artístico de un grupo musical; se deja como marca. |

### Lugares

| Inglés | Español | Fuente | Nota |
|---|---|---|---|
| Second Miltia | Segunda Miltia | XS1 2026-11-30 | «Miltia» queda; el ordinal es lenguaje común. |
| Second Miltian | de Segunda Miltia | XS1 2026-11-30 |  |
| Old Miltia | Antigua Miltia | XS1 2026-11-30 | igual que «Second Miltia». |
| Miltian Conflict | Conflicto de Miltia | XS1 2026-11-30 | lenguaje común; «de Miltia» evita inventar un gentilicio («miltiano»). |
| Miltian | de Miltia | XS1 2026-11-30 |  |
| Song of Nephilim | Song of Nephilim | XS1 2026-11-30 | es el nombre propio de un lugar de la serie, como «Proto Merkabah»; pero son palabras comunes. |
| Lost Jerusalem | Jerusalén Perdida | XS1 2026-11-30 | término de la serie hecho de palabras comunes, y «Jerusalén» tiene forma española. |
| Isolation Area | Zona de Aislamiento | XS1 2026-11-30 |  |
| Foundation | Fundación | XS1 2026-12-01 | zona (rótulos de las salas de los segmentos), como «Fundación Kukai». |
| Cleaners | Tintorería | XS1 2026-12-01 | rótulo de lugar. |

### Términos de la serie

| Inglés | Español | Fuente | Nota |
|---|---|---|---|
| Ether | Éter | XS1 2026-11-30 | Término de la serie (las habilidades), pero es una palabra común con traducción directa; la regla traduce el lenguaje común. En los compuestos va el adjetivo «etérico», como en los Xenoblade («Ether Def» → «Def. etérica»). |
| A.I. | IA | XS1 2026-11-30 | lenguaje común; en español la sigla es «IA». |
| Unus Mundus Network | Unus Mundus Network | XS1 2026-11-30 | es la forma larga de U.M.N.; si se traduce «Network», la sigla deja de cuadrar. |
| 100-Series Observational Unit | unidad de observación serie 100 | XS1 2026-11-30 |  |
| Hilbert Effect | efecto Hilbert | XS1 2026-11-30 | lenguaje común con nombre propio, como «efecto Doppler». |
| Zohar Project | Proyecto Zohar | XS1 2026-11-30 | lenguaje común. |
| elevator | ascensor | XS1 2026-12-04 | También «ascensor de carga»; no «elevador». |
| Segment Address | Segment Address | XS1 2026-11-30 | mecánica de la serie (puertas que se abren con objetos «Segment»); queda en inglés. «No.» → «n.º» también en «Door No. 4» → «puerta n.º 4». |
| Procurator | procurador | XS1 2026-11-30 | tipo de A.I. asistente de la U.M.N.; palabra latina con forma española. |
| Rhine Maiden | Rhine Maiden | XS1 2026-11-30 | nombre propio de un desarrollo de Vector, en la línea de «Woglinde» y «Dämmerung»; por decidir porque son palabras comunes. |
| cluster | clúster | XS1 2026-12-01 |  |
| 100-Series Realian | Realian serie 100 | XS1 2026-12-01 | «serie 100» en minúscula a media frase (E-59). |
| 100-Series Observational Realian | Realian de observación serie 100 | XS1 2026-12-01 |  |
| Original Zohar | Zohar Original | XS1 2026-12-01 |  |
| Contact Subcommittee | Subcomité de Contacto | XS1 2026-12-01 |  |
| Species Preservation Act | Ley de Preservación de Especies | XS1 2026-12-01 |  |
| Federation Police | Policía de la Federación | XS1 2026-12-01 |  |
| environmental bugs | bichos ambientales | XS1 2026-12-01 | Juega con *bug*; como «Bicho Rosa». |
| gate jump | salto por el portal | XS1 2026-12-01 | *gate* → «portal». |
| gate out | salida del portal | XS1 2026-12-01 |  |
| managing director | director general | XS1 2026-12-01 |  |
| Captain Roman | capitana Roman | XS1 2026-12-01 | Lapis Roman. |
| Life Recycling Act | Ley de Reciclaje de Vida | XS1 2026-11-30 |  |

### Objetos y técnicas

| Inglés | Español | Fuente | Nota |
|---|---|---|---|
| Med Kit | Botiquín | XS1 2026-11-30 |  |
| Med Kit S | Botiquín S | XS1 2026-11-30 |  |
| Med Kit DX | Botiquín DX | XS1 2026-11-30 |  |
| Ether Pack | Paquete etérico | XS1 2026-11-30 |  |
| Revive DX | Reanimador DX | XS1 2026-11-30 |  |
| Rejuvenator | Rejuvenecedor | XS1 2026-11-30 |  |
| Antidote | Antídoto | XS1 2026-11-30 |  |
| Hemlock | Cicuta | XS1 2026-11-30 |  |
| Bio Sphere | Biosfera | XS1 2026-11-30 |  |
| Swimsuit | Traje de baño | XS1 2026-11-30 |  |
| Engagement Ring | Anillo de compromiso | XS1 2026-11-30 |  |
| Decoder | Decodificador | XS1 2026-11-30 |  |
| Robot Part | Pieza de robot | XS1 2026-11-30 |  |
| Starlight | Luz Estelar | XS1 2026-11-30 |  |
| Spell Ray | Rayo Hechizo | XS1 2026-11-30 |  |

### Enemigos y ataques

| Inglés | Español | Fuente | Nota |
|---|---|---|---|
| Dragon | Dragón | XS1 2026-11-30 |  |
| U-TIC Soldier | Soldado U-TIC | XS1 2026-11-30 |  |
| Speed Sword | Espada veloz | XS1 2026-12-01 |  |
| Ice Brand | Filo de hielo | XS1 2026-12-01 |  |
| Hell Pyre | Pira infernal | XS1 2026-12-01 |  |
| Blood of Hades | Sangre de Hades | XS1 2026-12-01 |  |
| Mark of Hades | Marca de Hades | XS1 2026-12-01 |  |
| Abyss | Abismo | XS1 2026-12-01 |  |

### Otros términos

| Inglés | Español | Fuente | Nota |
|---|---|---|---|
| Warning | Advertencia | XS1 2026-12-04 |  |
| decoder | decodificador | XS1 2026-12-04 |  |
| airlock | esclusa | XS1 2026-12-04 |  |
| a piece of cake | pan comido | XS1 2026-12-04 |  |
| Danger | Peligro | XS1 2026-12-04 |  |
| slide deck | cubierta deslizante | XS1 2026-12-04 |  |
| lift | ascensor | XS1 2026-12-04 |  |
| critical hit | golpe crítico | XS1 2026-12-04 |  |
| the Song | el Song | XS1 2026-12-04 |  |
| Ariadne Flower | Flor de Ariadne | XS1 2026-12-04 |  |
| bartender | cantinero | XS1 2026-12-04 |  |
| waitress | mesera | XS1 2026-12-04 |  |
| armory | armería | XS1 2026-12-04 |  |
| beam weapon | arma láser | XS1 2026-12-05 |  |
| nanomachine | nanomáquina | XS1 2026-12-05 |  |
| Federation Marine Corps | Cuerpo de Infantería de Marina de la Federación | XS1 2026-12-05 |  |

### Rótulos y palabras sueltas

Valen en los menús y el combate; en un diálogo se traducen según el sentido. `loc.py` no las comprueba (la cabecera no empieza por «Inglés»).

| Rótulo | Español | Fuente | Nota |
|---|---|---|---|
| Bridge | Puente | XS1 2026-11-30 |  |
| Hangar | Hangar | XS1 2026-11-30 |  |
| Park | Parque | XS1 2026-11-30 |  |
| Dock | Muelle | XS1 2026-11-30 |  |
| Lv | Nv. | XS1 2026-11-30 |  |
| Dexterity | Destreza | XS1 2026-11-30 |  |
| Agility | Agilidad | XS1 2026-11-30 |  |
| Speed | Velocidad | XS1 2026-11-30 |  |
| Slash | Corte | XS1 2026-11-30 |  |
| Pierce | Perforación | XS1 2026-11-30 |  |
| Beam | Láser | XS1 2026-12-05 | Letra L. |
| Spirit | Espíritu | XS1 2026-11-30 |  |
| Lightning | Rayo | XS1 2026-11-30 |  |
| Fire | Fuego | XS1 2026-11-30 |  |
| Ice | Hielo | XS1 2026-11-30 |  |
| Near | Cerca | XS1 2026-11-30 | rótulos del combate y todas las descripciones de armas y técnicas. «Far» (cámara) → «Lejos». |
| Line | Línea | XS1 2026-11-30 |  |
| All | Todos | XS1 2026-11-30 |  |
| Poison | Veneno | XS1 2026-11-30 |  |
| Slow | Lentitud | XS1 2026-11-30 |  |
| Stop | Paro | XS1 2026-11-30 |  |
| Sleep | Sueño | XS1 2026-11-30 |  |
| Curse | Maldición | XS1 2026-11-30 |  |
| Bind | Atadura | XS1 2026-11-30 |  |
| Safety | Seguridad | XS1 2026-11-30 |  |
| Veil | Velo | XS1 2026-11-30 |  |
| Items | Objetos | XS1 2026-11-30 |  |
| Reserve | Reserva | XS1 2026-11-30 |  |
| Weapons | Armas | XS1 2026-11-30 |  |
| Accessories | Accesorios | XS1 2026-11-30 |  |
| Ammo | Munición | XS1 2026-11-30 |  |
| Revive | Reanimador | XS1 2026-11-30 |  |
| G | G | XS1 2026-11-30 |  |
| Tutorial | Tutorial | XS1 2026-11-30 |  |
| Cannon | Cañón | XS1 2026-12-01 |  |
| Shield | Escudo | XS1 2026-12-01 |  |
| Aird | Aird | XS1 2026-12-01 |  |
| Analyze | Analizar | XS1 2026-11-30 |  |
| gate | portal | XS1 2026-12-01 | De la U.M.N. y las naves: «portal de transferencia», «salto por el portal». |
| cyborg | cíborg | XS1 2026-12-01 |  |
| hyperspace | hiperespacio | XS1 2026-12-01 |  |
| archetype | arquetipo | XS1 2026-12-01 |  |
| mainframe | mainframe | XS1 2026-12-01 | Sin traducir. |
| bodyguard | guardaespaldas | XS1 2026-12-01 |  |
| the Original | el Original | XS1 2026-12-01 |  |
| the Kaiser | el Káiser | XS1 2026-12-01 | Como en «Erde Káiser». |
| CEO | director ejecutivo | XS1 2026-12-01 |  |
| Mom | mamá | XS1 2026-12-01 |  |
