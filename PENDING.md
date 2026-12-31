# Pendientes

La cola del usuario: lo que ninguna regla cubre, las líneas delicadas con su solución provisional, los términos por decidir y los choques entre documentos. Nada de esto cambia el texto hasta que el usuario lo decide.

Formato: `- [ ] \`clave\` (rol, motivo): «fragmento» → «propuesta». Por qué.` `loc.py findings` agrega aquí, solo, los hallazgos sin regla de cada lote. Lo decidido pasa a DECISIONS.md y se borra de aquí. En la prueba en el juego, `loc.py pending --issue` copia la lista a un issue de GitHub para tenerla al lado mientras se juega.

## Glosario

- [ ] `Room` (glosario, G-2): provisional «(sala)», junto a «Standby». Se decide al verlo en pantalla.
- [ ] `XBK…`, `XSB…` (glosario, T-3): «Ruptura total de X» y «Baja total de X»: falta ver si entran en el menú; si no, se deja el código.
- [ ] `Challah and Chutzpah` (glosario, E-23): provisional «Mucho pan y mucho descaro». Juego de palabras en el título de una misión.

## Fichas

- [ ] `0/cf/en/sc8054.sbl`, `0/cf/en/sc8060.sbl`, `0/cf/en/sc8062.sbl`, `2/movie/en/s090410.txt` (perfilador, E-30): tratos que dependen de la historia. Ya tienen solución provisional, tomada de la escena y del japonés: tú en `sc8060` y `s090410`; en `sc8062`, tú, salvo `#0012`, `#0014` y `#0041`, de usted. Se confirman en el juego.
- [ ] `0/cf/en/sc2560.sbl#0098`, `#0117` (delicadas, E-23): «It's tee time!» y la réplica «...I'm pretty sure he means "showtime."» → «¡Llegó el hoyo de la verdad!» y «...quiere decir «la hora de la verdad»». Confunde «hora» con «hoyo»: suena a error creíble y conserva el golf, que vuelve en `#0192` a `#0194`. Se pierde el espectáculo de *showtime*. Alternativa que lo guarda, sin golf: «¡Que se abra el talón!» por «¡Que se abra el telón!».

## Para la prueba en el juego

Se deciden al ver la pantalla.

- [ ] `exe/combate` (T-5): si los rótulos de la ayuda del combate (ETHER, ITEM, W.ATK...) usan la fuente normal, con tildes, o una propia sin ellas.
- [ ] Sin ver aún en el juego: misiones y ciudadanos, Segment File, tarjeta de memoria (salvo el aviso del arranque), tiendas, videos con subtítulos y el disco 2 más allá del título. Un resumen se probó puesto en otra pantalla, no al cargar una partida.
- [ ] `exe/menu`, `exe/combate` (T-3): cuánto ancho tiene cada rótulo; en la ISO de prueba van un 40 % más largos.

## De los lotes

- [ ] `0/cf/en/sc1410.sbl#0081` (traductor, E-30): Allen tutea a quien llega; el inglés no dice quién es. En el juego, ver quién lleva el grupo.
- [ ] `0/cf/en/sc1420.sbl#0002` (traductor, E-1): «Go down?» → «¿Bajar?»; el japonés pregunta si se quiere salir. Se ve en el juego.
- [ ] `0/cf/en/sc8014.sbl#0037` (delicadas, E-23): «It's perfect! It feels just like the Pequod, doesn't it?» → «¡Es perfecto! Parece el mismísimo Pequod, ¿no?». El Pequod es el barco de *Moby Dick*, y el café se llama Moby Dick. El nombre propio queda igual y «el mismísimo» recoge el *just like* con el entusiasmo de Jr.; no se explica que es un barco, porque el original tampoco lo hace. Alternativa, si no se entiende: «¡Es perfecto! Es como estar a bordo del Pequod, ¿no?».
- [ ] `0/iwase/Citizen.txt#010-Profile` (delicadas, E-23): «He loves his cat Josephine, and he's just a big pussy at heart.» → «Adora a su gato Josephine, pero en el fondo el gatito es él.». *Pussy* es a la vez gato y blandengue; «gatito» también se dice de alguien manso, y el remate vuelve sobre su gato, como en inglés. Cambios: se pierde lo vulgar de *pussy* (no encontré una palabra neutra para gato que lo tenga) y el *and* pasa a «pero», para que «él» sea King y no el gato. Alternativa, más literal: «Adora a su gato Josephine y en el fondo no es más que un gatito grandote.».
- [ ] `0/yamamoto/batdat.us#08-062-d` (revisor, E-1): el inglés no dice si el 10-15% de daño adicional se hace o se recibe; el japonés dice que se recibe, y así quedó. Se comprueba en el juego.
- [ ] `0/yamamoto/batdat.us#07-008-d` a `#07-020-d` (traductor, G-2): los tipos de enemigo «B», «G» y «M» quedan con su letra.
- [ ] `0/cf/en/sc8014.sbl#0034` (editor, E-2): «Oh, not you, too.» → «Ay, no, usted también.». Alternativa: «Ay, ¿usted también?».
- [ ] `0/cf/en/sc8015.sbl#0041` (traductor, E-40): «Dr. Mizrahi» → «Dra. Mizrahi», según el glosario; por contexto podría ser el profesor. Se decide con la escena completa.
- [ ] `0/iwase/QuestMes.txt#003-MesIPG`, `#008-MesIPG` (traductor, E-30): el juego no dice en el texto quién encarga la misión; trato por comprobar.
- [ ] Para ver en el juego (T-3): descripciones de objetos de más de 474 de ancho (`batdat.us#07-025-d`, `#07-084-d`, `#07-085-d`) y las de las llaves (`#11-000-d` a `#11-019-d`), en dos renglones; cajas del tutorial y avisos de la tarjeta con un renglón más que el original (`Tutorial.txd#0007`, `#0032`, `#0043`, `#0092`, `#0150`; `MainMenu.txd#0546`, `#0548`, `#0553`); frases que el juego junta (`MainMenu.txd#0071`, `#0072`, `#0076`, `#0224`, `#0225`); títulos de misión largos (`QuestMes.txt#004`, `#011`, `#012`).
- [ ] `0/cf/en/sc8048.sbl#0042` (delicadas, E-23): «There's no way Tony "Numero Uno's" gonna turn down a challenge like that!» → «¡Ni de broma Tony «el Número Uno» va a rechazar un reto como ese!». Con «el» suena a apodo que se pone uno mismo. Se pierde el toque extranjero de *Numero Uno*. Alternativa que lo guarda, en italiano: «Tony «il Numero Uno»».
- [ ] `0/cf/en/sc8055.sbl#0010` a `#0012` (delicadas, E-23): «The country of the hills of Mud, the land of Mu, was sacrificed...» → «El país de las colinas de lodo, la tierra de Mu, fue sacrificado...». Es una cita real: el pasaje sobre el continente perdido de Mu que Augustus Le Plongeon publicó en 1896 como traducción de un códice maya. No encontré una versión conocida en español, así que se traduce el inglés, con tono de relato antiguo. Alternativa: «colinas de barro».
- [ ] `1/movie/en/s021200.txt#0015` a `#0017` (delicadas, E-23): «"Ebony and ivory live together in perfect harmony."» → «Ébano y marfil conviven en perfecta armonía». Es el estribillo de *Ebony and Ivory* (Paul McCartney y Stevie Wonder, 1982). Sin artículos se reconoce el título, y «conviven» enlaza con las «negociaciones de paz» de antes. Alternativa: dejar el verso en inglés, como se conoce la canción.
- [ ] `0/iwase/QuestMes.txt#017-MesSCD` (delicadas, E-23): «Keep your eyes on the prize!» → «¡No pierdas de vista el premio!». Es el lema de Bonny, y en español suena a consejo que se repite. Alternativa, más de ladrona: «¡No pierdas de vista el botín!».
- [ ] `0/model/map/en/E2_EXB06.sbl#0025` a `#0028` (delicadas, E-23): «...sm...a...gh...asu», «...el...l...I...», «...Roy...sm...l», «Smell...Roy...» → «...hu... a... gh... asu», «...ue... l... e...», «...Roy... hue... l», «Huele... a Roy...». Habla rota que se va armando: los trozos salen de la frase final, como en inglés. Alternativa: armarla con «Olor... a Roy...».
- [ ] `0/cf/en/sc1520.sbl#0154` (delicadas, E-23): «Operation Lovely Love Letter!» → «¡Operación Amorosísima Carta de Amor!». Repite *amor* como el inglés repite *love*, con la exageración de Jacqueline, y conserva el nombre del objeto, «Carta de amor». Alternativa, con rima: «¡Operación Carta al Corazón!».
- [ ] `0/cf/en/sc8027.sbl#0040`, `#0041`, `sc8028.sbl#0006`, `#0007`, `sc8029.sbl#0012` a `#0022`, `sc8051.sbl#0021` a `#0023`, `1/movie/en/s030500.txt#0001` a `#0014` (traductor, E-22, E-30): no se sabe con certeza quién habla. Las de `sc8029`, `sc8051` y `s030500` llevan la voz de Mary, por el dialecto del japonés. Se ve en el juego.
- [ ] `1/movie/en/s010100.txt#0075` (traductor, E-1): el inglés dice «NN441» y el japonés «MN441»; queda como en inglés.
- [ ] `0/model/map/en/E2_EXC09.sbl#0003`, `E2_KML03.sbl#0011` a `#0013`, `E2_KML04.sbl#0000`, `#0015` (revisor, E-1): cifras y botones distintos en inglés y en japonés; queda el inglés. Se comprueba en el juego.
- [ ] `0/cf/en/sc1430.sbl#0043`, `#0044`, `#0058`, `#0059` (revisor, E-30): Narcissus trata de usted, según la tabla de secundarios, pero a KOS-MOS la tutea, como en japonés. Propuesta: anotar la excepción en la tabla.
- [ ] `0/cf/en/sc1520.sbl#0057`, `#0070`, `#0082` (traductor, E-40): le hablan a una mujer, como en los dos originales. En el juego, ver si salen también con un hombre al frente del grupo.
- [ ] `0/iwase/QuestMes.txt#034-MesFLD` (traductor, E-61): el original escribe distinto el nombre de Emelia que en el resto de la misión; se unificó.
- [ ] Para ver en el juego (T-3), lotes 002 y 003: rótulos abreviados por el ancho («predeterm.», «Palanca analógica izq.», «Hab.», «UNID.», «Bloq. de Ruptura»); `img/rotulos-combate#10`, «ESPALDA» (*BACK*): si es retroceder, sería «ATRÁS»; `exe/disco#2b7950`, «△ botón: omitir y continuar», con el orden del original por los códigos; `exe/menu#68d4c0`, «Obtienes: », y lo que el juego pone detrás; avisos de la tarjeta al límite de bytes (`exe/memoria#a83228`, `#a83280`, `#a83390`); nombres de quien habla largos (`nombres#0151`, `#0356` a `#0358`); descripciones de más de 540 de ancho (`batdat.us#12-051-d`, `#14-020-d`); la tabla de números de `E2_KML03.sbl#0019`; los renglones de `Treasure.txt` y `QuestMes.txt`.
- [ ] `2/movie/en/EP07.txt#0032` (delicadas, E-23): «...weaver of the eternal circle of Zarathustra.» → «...a ti, que tejes el círculo eterno de Zaratustra.». No encontré que sea una cita literal: alude al eterno retorno de *Así habló Zaratustra*, de Nietzsche. Con la grafía asentada en español, la alusión se reconoce, y «a ti, que tejes» no marca el género de a quien le habla. El nombre no está en el japonés ni en el glosario. Alternativa: «Zarathustra», como en inglés, si se prefiere tratarlo como nombre propio del juego.
- [ ] `0/cf/en/sc8063.sbl#0011`, `#0012`, `2/movie/en/s100110.txt#0030` a `#0036` (traductor, E-22): sin hablante conocido; llevan la voz de Mary, por el dialecto del japonés. También sin hablante: `sc8073.sbl#0017`, `s080900.txt#0146` a `#0148` y `s100110.txt#0009`. Se ve en el juego.
- [ ] `2/movie/en/s050400.txt#0024`, `s090600.txt#0044`, `s100700.txt#0031` (revisor, E-1): el inglés y el japonés dicen cosas distintas; queda el inglés.
- [ ] `1/movie/en/s040100.txt#0009` (revisor, E-1): «¿La estás viendo?»: no se sabe qué se mira. Alternativa: «¿Lo estás viendo?». Se ve en el juego.
- [ ] `2/movie/en/s080900.txt#0093` (orquestador, E-1): «You did this to them for that?» → «¿Para eso les hizo esto?», dirigido a una sola persona, como la línea anterior.
- [ ] `0/cf/en/sc1550.sbl#0034` a `#0041` (revisor, E-30): Hirad trata de usted, y de tú solo a Shion. En el juego, ver si esa conversación sale también con Shion al frente del grupo.
- [ ] `0/cf/en/sc1560.sbl#0186` a `#0196` (revisor, E-30): Tess tutea a Jin, según la tabla de secundarios; en japonés le habla con cortesía. Alternativa: usted.
- [ ] `0/cf/en/sc1560.sbl#0084`, `#0160` (revisor, E-30): respuestas sin hablante, de tú y de usted. Se ve en el juego quién las dice.
- [ ] `characters/secundarios.md`, Enrico (revisor, E-40): género «pendiente», pero `sc1540.sbl#0075` y `#0080` lo llaman «this man». Propuesta: masculino.
- [ ] `0/cf/en/sc1530.sbl#0027` a `#0056` (revisor, E-61): *designer* → «escultor», como en la misión. En `sc4060.sbl` el original dice *architect*, al parecer de la misma persona. Se decide al traducir ese guion.
- [ ] `0/cf/en/sc1570.sbl#0014`, `#0016`, `#0018` (delicadas, E-23): «as long as the dude gets the groove», «And he gets my groove?», «who gets what it means to be hip!» → «mientras el tipo capte la onda», «¿Y capta mi onda?», «que captan lo que es estar en la onda». Es la muletilla de Valentino: «captar» y «onda» se repiten en las tres, como *gets* en inglés, y van con su «genial» (*cool*) de las otras líneas. Se pierde lo musical de *groove*. Alternativa que lo guarda: «sienta el ritmo», «siente mi ritmo», «saben lo que es tener ritmo».
- [ ] `0/cf/en/sc1910.sbl#0100` (delicadas, E-23): «When times are tough and the chips are down, curry will never let you down!» → «Cuando la cosa se ponga fea y todo te salga mal, ¡el curry nunca te va a fallar!». Suena a lema, y «mal» y «fallar» riman en asonante, como *down* y *down*. Alternativa, más corta y sin rima: «En las buenas y en las malas, ¡el curry nunca te falla!».
- [ ] `0/cf/en/sc1580.sbl#0002`, `#0009`, `sc1590.sbl#0029` (revisor, E-30): respuestas del jugador a Chop y a Stella, de tú. Si las dice Shion, su ficha pediría usted. Se ve en el juego quién lidera el grupo.
- [ ] `0/cf/en/sc1940.sbl#0052`, `#0058`, `#0059` (revisor, E-40): «la nena», «la señorita» y «es tan linda» suponen que quien escucha es mujer; el original no lo dice. Se ve en el juego.
- [ ] `0/cf/en/sc1910.sbl#0003`, `#0004`, `#0008`, `#0009` (traductor, G-2): «Demo», en el nombre de una simulación y de su rival, queda igual que en inglés («Margulis Demo»). Alternativa: «Margulis de la demo».
- [ ] `0/cf/en/sc1920.sbl#0057` (revisor, E-30): va de tú, dirigida a MOMO según el japonés. Si sale con Shion al frente, pediría usted.
- [ ] `0/cf/en/sc1630.sbl` (corrector, E-61): los mismos aparatos se llaman «averiados» (`#0008`, `#0009`) y «defectuosos» (`#0015`, `#0045`). Propuesta: «defectuosos» en todas.
- [ ] `0/cf/en/sc2540.sbl#0001`, `#0039`, `#0040` (revisor, E-61): el cartel dice «1F» y «B1», y el rótulo de lugar, «piso 1»; además, «Bajar al B1» aquí y «Bajar a B2» en `sc1630`. Se unifica al ver el cartel en el juego.
- [ ] `0/cf/en/sc2540.sbl#0022`, `#0017`, `sc2550.sbl` (corrector, E-30): los droides del Elsa tratan de tú o de usted según la línea. En el juego, ver a quién le hablan.
- [ ] `0/cf/en/sc2160.sbl#0012`, `#0013` (traductor, E-1): «face rock» → «la roca con cara»; se compara con el escenario.
- [ ] `characters/secundarios.md`, Lilly (revisor, E-40): género «pendiente», pero el japonés de `sc1910.sbl#0057` la marca como mujer. Propuesta: femenino.
- [ ] `0/cf/en/sc3810.sbl#0081`, `#0089`, `#0091`, `#0095`, `#0100` (delicadas, E-23): la unidad de habla juvenil. *Like* → «o sea» al empezar la frase y «como que» en medio, sin «tipo», que como muletilla suena a unos países más que a otros (la ficha lo incluye: habría que quitarlo). «sherlocked», «sherlock» → «sherlockeó», «sherlockeando»: verbo inventado, como en inglés. «marinate» → «póngase en modo relax». «Shut up!» → «¡No me diga!», de la ficha. Alternativas: «hice de Sherlock» y «quédese un rato de relax».
- [ ] `0/cf/en/sc3810.sbl#0046` (delicadas, E-23): «I do believe I'm starting to talk like Mary.» → «Pa' mí que ya se me está pegando el modo de hablar de Mary.». La frase misma lleva la marca de Mary («pa'»), como *I do believe* en inglés. Alternativa: «Caray, creo que ya estoy empezando a hablar como Mary.».
- [ ] `0/cf/en/sc4020.sbl#0117` (delicadas, E-23): «♪ Meat...muscle! And there're four of them! ♪» → «♪ ¡Carne... músculo! ¡Y son cuatro! ♪». Letra ridícula y corta, que se puede cantar, sin agregar nada. Alternativa: «♪ ¡Carne... y músculo! ¡Y hay cuatro de ellos! ♪».
- [ ] `0/cf/en/sc2560.sbl#0132`, `#0134` (traductor, G-2): «Dragon Knight-ish bug» → «bicho con pinta de Caballero Dragón». No es un enemigo con ese nombre en el glosario, y *bug* podría ser también un error del simulador. Se ve en el juego.
- [ ] `0/cf/en/sc2570.sbl#0065` (revisor, E-40): «baby» → «PRECIOSURA»; no se sabe a quién se lo dice, y con un hombre sonaría raro. Se ve en el juego.
- [ ] `0/cf/en/sc3130.sbl#0012` (revisor, E-1): «Buenos días»; el japonés es un saludo de trabajo sin hora. Si la escena es de noche: «Saludos».
- [ ] `0/cf/en/sc3850.sbl#0115` a `#0118` (traductor, E-1): el japonés trae otro diálogo; queda el inglés. En el juego, ver que cada respuesta encaje con su réplica.
- [ ] `0/cf/en/sc3850.sbl#0078` (revisor, E-30): va de tú y a una sola persona, según el japonés. Si sale con Jr. al frente, pediría usted.
- [ ] `0/cf/en/sc4030.sbl#0061`, `#0073` (traductor y revisor, E-23): preguntas del concurso que dependen del escenario: el letrero en inglés («LOANS ST») y los «estantes para libros». En el juego, comprobar que llevan a la respuesta correcta.
- [ ] `0/cf/en/sc4030.sbl#0115`, `#0127` (traductor, G-3): «llave de desbloqueo» y «Llave de la bóveda», como en el glosario; en japonés es la misma palabra. Se ve en el juego si es el mismo objeto.
- [ ] `0/cf/en/sc4020.sbl#0134`, `#0135` (revisor, E-40): «una experta», porque en japonés la respuesta la da MOMO. En el juego, ver si sale también con otra persona.
- [ ] `characters/secundarios.md`, Luther (revisor, E-40): género «pendiente», pero en japonés habla como hombre y `sc3850.sbl#0049` ya lo marca. Propuesta: masculino.
