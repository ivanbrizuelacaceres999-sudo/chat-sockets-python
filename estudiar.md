q son los hilos threads y porque no los uso 

un hilo es una unidad pequeña de ejecucion q el sistema operaivo puede gerstionar .Tradicionalmente , un servidor de chat crea un hilo por cda cliente , Si se conectan 100 personas , hay 100 hilos correindo en paralelo 
problema del Multithreading  Cada Hilo consume memoria ram (aproximadamente 8 mb en algunos sistemas) y genera un costo llamado Cambio de Contexto .El rpocesador pierde tiempo saltando de un hilo a otro .Ademas si dos hilos intentan modifcar los datos del chat al mismo tiempo , el programa puede romperse (probelmas de sincronizacion)


La alternavida de mi proyecto I/O Multiplexing (Multiplexacion de Entrada/salida )

mi servidor es Monohilo (un solo hilo/loop principal ).En lugar de crear hilos que se queden durmiendo esperando a q un cliente escriba , uso una tecnica de Asincronia por eventos  contralada por el sistema operativo 

palabras clave para entender 

Loop Bucle de Eventos  ejemplo 

si trabajas en modo Sincronico /Multihilo Tradcional  nos quedariamos parados al lado de una mesa esperando a q un cliente mire elmenu y deci que pedir , No podriamos atender a nadie mas hasta que ese cleitne termine.Para atender a 100 mesas , el bar necestaria 100 mozos mcuho gasgo de sueldo y memoria 

El Lopp es tu una forma de trabajar como unico mozo eficiente Monohilo 

das una vuelta por mesas  el buclie loop q nunca para 
 pregunatas a las mesa 1 ,2 ,3  s lis para pedir si dicen no etoda via estoy mirando no quedandome esperando y paso a la siguente  la mesa dos pedi un pedido TomGroup el pedido y se lo paso a la concina Operacion I/O  seguis girando por resto de las mesas cuadno la cocina tiene cervezas lista en tu proxima vuelta la recoges y la entregas 

 en codigo El Loop es un bucle infinito while true q esta constantemente preguntadole al sistema operativo algun clietne envio un mensaje alguna archivo termino de leerse hay alguna conexion nueva si hay algo lo precesa rapido sino pasa al siguiente evento nunca se bloquea esperando 


glosario de conceptos clave 

hilo Thread 

es la unidad mas chica de ejecucion de un programa si el programa fuera un cuerpo bumano un hilo seria una mano realizando un tarea un programa tradicional monohilo  tiene una sola mano q ejecuta las lineas de codigo una por una 


Multithreading Multihilo 


es la capacidad de un programa de usar multiples mano hulos al mimo tiempo para hacer tareas en paralelo 

el problema  cada mano extra requiere su propio espacio de memoria Stack y el cerebro CPU se estresa coordinandolas y decidiendo a cual prestarle a tencion cada milisegundo Cambio de contrexto o Context Switch 


I/O multiplexing Multiplexacion de entrada y salida 

es la tecnoglia que le prermite a un unico hilo monitorear multiples conexiones de red (sokets) al mismo tiempo 

En lugar de que el codigo estee preguntando por el cliente le decis al sistema ioperativo usando herramientas nativas como select , poll o l mas moderna y eficiente epoll en Linux  avisame cuando cualqueira de estos 100 cliente made un paquete .El sistema operativo hace ese trabajo pesado y cuando pasa algo te despierta algo te dierta eloop para q lo manejes 


Porque no uso hilos en mi proyecto 


Al elegir I/O multiplexing con un esquema monohilo ganamos tres fuentes criticos 

 consumo de memoria riduculamente bajo no tenemos 100 hilos cpnsumiendo megabytes de ram en reposo .tenemos un solo hilo manejando la estructuras de datos livinas. EL servidor puede escalar a miles de conexiones concurrentes en una maquina chica 

 cero problemas de concurrencia Thread Safety  en un entorno multihilo  , si el hilo A y el hilo B intentan modificar la misma variable al mismo tiempo  el programa revienta o corrompe datos . Necesitas usar bloqueos en tu siervidor monohilo como solo una cosa pasa a la vez no hay chanches de que dos hilos pisen el mismo dato .Tu codigo es mas simple y seguro 

 Evita el contexto Switch la CPU no pierde tiempo saltando de un hilo a otro se enfoca en vaciar la cola de eventos lo mas rapido posible 


 evitas el contexto Switch La CPU no pierde tiempo saltando de un hilo a otro se enfoca vaciar la cola de eventos lo mas rapido posible 


# contenido extra
 el I/O Multiplexing puede haber mas de un hilo onda por ejemplo mas de un hilo esperando ele evento supongo q si porq sino se tardaria demasiado en responder cada vento y en el ejemplo q me diste como sabe cual ejecutar primero si la 5 o la 8

¡Espectacular cómo vas uniendo los puntos! Llegaste a la pregunta del millón, la que separa a los desarrolladores junior de los que realmente entienden arquitectura de software.

Vamos por partes para desarmar estas dos dudas brutales: si se pueden usar más hilos con multiplexación y cómo se decide el orden de los eventos.

1. ¿Se puede usar más de un hilo con I/O Multiplexing?
Sí, absolutamente. De hecho, ese es el verdadero nivel "Súper Saiyajin" de los servidores de alto rendimiento. Se conoce como el patrón Multi-Reactor o Event Loop Multihilo.

Tu lógica es perfecta: si un solo hilo se satura porque llegan millones de eventos o porque un evento tarda un poquito más de la cuenta, tener un solo mozo no da abasto.

¿Cómo se estructura esto en el mundo real? Se usa una combinación inteligente:

El Hilo Principal (Main/Acceptor Thread): Hay un único hilo que se encarga exclusivamente de "escuchar" el tablero de luces. Su único trabajo en la vida es ver qué mesa apretó el botón. No toma el pedido, no va a la cocina, no hace nada más. Solo mira el tablero.

El Pool de Hilos de Trabajo (Worker Threads): Atrás del mozo principal hay un equipo de, por ejemplo, 4 o 8 hilos (generalmente uno por cada núcleo real de tu procesador).

Cuando la Mesa 5 y la Mesa 80 aprietan el botón al mismo tiempo, el hilo principal agarra los dos eventos del tablero y hace esto:

Le pasa el evento de la Mesa 5 al Hilo de Trabajo 1.

Le pasa el evento de la Mesa 80 al Hilo de Trabajo 2.

Así, combinás lo mejor de los dos mundos: la eficiencia del tablero de luces (Multiplexación) con la fuerza bruta de tu procesador (Multithreading). Tecnologías como Netty (en Java) o servidores web como Swoole (en PHP) y los Worker Processes de Nginx funcionan exactamente así.

2. En el ejemplo, ¿cómo sabe el sistema cuál ejecutar primero (la 5 o la 8)?
A nivel de hardware y sistema operativo, el "mismo tiempo" absoluto no existe. Aunque a nosotros nos parezca que ocurrieron a la vez, las tarjetas de red y el procesador trabajan a velocidades de nanosegundos (10 
−9
  segundos).

El encargado de decidir el orden es el Kernel del Sistema Operativo (Linux, Windows, etc.) a través de dos filtros:

Filtro A: El orden de llegada físico (La cola de la tarjeta de red)
Los mensajes de la Mesa 5 y la Mesa 80 viajan en forma de impulsos eléctricos o de luz por los cables de red. Supongamos que los paquetes de datos llegan a la tarjeta de red de tu servidor.
La tarjeta de red tiene un chip que procesa los paquetes uno por uno a medida que tocan los circuitos. Si el paquete de la Mesa 5 tocó el chip un nanosegundo antes que el de la Mesa 80, el sistema operativo lo anota primero en la lista. Es un estricto "el que llega primero, se atiende primero" (FIFO: First In, First Out).

Filtro B: ¿Qué pasa si el sistema operativo te los entrega juntos?
Cuando ejecutás la función de multiplexación (como epoll_wait en Linux), vos le preguntás al sistema: "Che, dame los eventos que tengas listos". El sistema operativo te devuelve un array (una lista) con las conexiones que tienen datos para leer.

Si el sistema operativo metió en esa lista a la Mesa 5 en la posición [0] y a la Mesa 80 en la posición [1], tu bucle for va a recorrer esa lista en orden tradicional:

Python
# Así se ve tu loop por dentro cuando el SO le da los eventos listos
eventos_listos = [evento_mesa_5, evento_mesa_80]

for evento in eventos_listos:
    procesar(evento) # Primero ejecuta el índice 0 (Mesa 5), luego el índice 1 (Mesa 80)
¿Se tarda demasiado un solo hilo?
Pensá en esto: procesar un mensaje de texto de un socket (leerlo de la memoria y reenviarlo) le toma a un procesador moderno unos 0.00001 segundos.

Si tenés un solo hilo y te llegan 100 eventos "juntos", el evento número 100 va a tener que esperar un milisegundo entero a que se procesen los otros 99. Para un ser humano, una espera de 1 milisegundo es instantánea (el parpadeo de un ojo tarda 300 milisegundos). Por eso, para aplicaciones de chat, un solo hilo suele ser más que suficiente y no se tarda nada.

# finaliza 




#   QUE ES LA TECNICA SELEC 

esta es la joya del proyecto select() es una llamada al sistema system call que te permite monitorear multiples conexiones al mismo tiempo usando un hilo de ejecucion 

# como funciona 

le pasas una lista de sokets (inputs ) a selec.select(inputs, 1,0). El sistema operativo  frena el codigo ahi y vigila todos esos sokets por vs , en cuanto uno o mas sockets reciben datos (o una nueva conexion) select() se despierta y te devuekve una lista (readable) con los sockets que tienen novedades 

# sokets no blanqueantes ( setblocking(false)) 

por defecto si le pedis datos un soket con recv() y ek ckuebte no escribio nada tu programa se congela ahi  a esperar . al hacerlos no bloqueantes el soket responde inmediatamente si no hay datos tira un aviso y sigue esto es obligatorio para que select() funcione fluidamente 

# Que es un Socket y cuales son sus Protocolos ?

Un socket es un concepto abstracto . Es el punto final (endpoint ) de una comunicacion bidireccional entre dos programas que corren en una red. Pensalo como el enchufe donde conectas el cable de red de tu aplicacion 


en tu liena de codigo socket .socket( soket.AF_INET , soket.SOCK_STREAM ) estas definiendo los dos protocolos principales de la arquitectura de internet 

# Familia de direcciones AF_INET (capa de red )
 
indica que vas a usar el protocolo IPv4 para identificar a las computadoras en la red mediante direcciones de 32 bits ( como 192.168.1.5) o tu direccion de ip local 

# Tipo de Socket Sock_Stream protocolo TCP (capa de transporte)

Elegiste TCP ( transmision Control Protocol ) porque para un chat no podes permitir perder mensajes o que lleguen desordenados .Sus caracteristicas clave son 

# Orientada a la conexion:
 Antes de mandar un mensaje , el cliente y el servidor deben hacer un saludo de manos ( 3 - way handshake) para establecer el canal 

# cofibale 
 si un paquete de datos se pierde en el camino TCP lo detecta y lo vuelve a pedir automaticamente 

confiable si un apquete de datos se pierde en el camino TCP detecta y lo devuelve a pedir automaticamente 

# flujo
 de  bytes ordenado Grantiza que lo que se manda primero llega primero 


# repondeme estas preguntas mas profundidad en como funcina el sistema system call y ejemplo de como funcion selct()

# que es un sockets no blanauqenates ejemplo y difrencia y si hay mas tipos decime 


# que es un enpoint , en q consiste el protocolo IPv4  , concepto de http 
# ejemplos de protocolo TCP capaz profundizar un poco mas 

1. Profundidad en select() y la System Call (Llamada al Sistema)
¿Qué es realmente una System Call?
Tu programa corre en un espacio protegido llamado User Space (Espacio de Usuario). Desde ahí, tu código no tiene permiso para tocar directamente la placa de red o los cables. El único que puede controlar el hardware es el Kernel (el núcleo del Sistema Operativo), que vive en el Kernel Space.

Una System Call es un puente. Cuando ponés select.select(), tu programa frena, levanta la mano y le dice al CPU: "Che, le paso el control al Kernel. Tomá esta lista de sockets y avisame cuando pase algo".

Ejemplo paso a paso de cómo funciona select()
Imaginate que tenés un servidor de chat con 3 clientes conectados (Socket 4, Socket 5 y Socket 6). Además, tenés el socket principal que escucha nuevas conexiones (Socket 3).

Creás la lista de seguimiento: inputs = [3, 4, 5, 6]

Llamás a select: readable, _, _ = select.select(inputs, [], [])

El Kernel actúa: El sistema operativo agarra esa lista, se fija en las tarjetas de red y duerme a tu programa. Tu script de Python no consume 0% de CPU mientras espera.

Ocurre la magia: El cliente del Socket 5 presiona Enter y envía "Hola". La placa de red recibe los bits, el Kernel los acomoda en el búfer del Socket 5 y marca ese socket como "listo para leer".

Se despierta select: El Kernel le devuelve el control a tu programa. Ahora, la variable readable ya no contiene los 4 sockets; contiene únicamente [5].

Tu código procesa: Hacés un bucle sobre readable, como solo está el 5, hacés socket_5.recv(1024), leés el "Hola", lo procesás en un milisegundo y el loop vuelve a empezar y a llamar a select().

2. Sockets No Bloqueantes: Ejemplo, Diferencia y Tipos
Por defecto, los sockets son Bloqueantes. Si hacés data = sock.recv(1024) y el cliente no mandó nada, tu programa se clava ahí, congelado en esa línea de código hasta que el cliente decida escribir o se desconecte.

¿Por qué select() exige sockets NO bloqueantes (setblocking(False))?
Imaginá que select() te avisa que el Socket 4 y el Socket 5 tienen datos listos.
Tu loop procesa el Socket 4 con un recv(). Pero, por un error de la red, llegaron menos bytes de los esperados. Si el socket fuera bloqueante, tu programa se quedaría congelado dentro del procesamiento del Socket 4, y el Socket 5 (que quizás tiene un mensaje re importante listo) se quedaría esperando eternamente.

Al hacerlo no bloqueante:

Si hay datos, recv() los lee instantáneamente.

Si por alguna razón no hay datos o la operación se interrumpe, recv() no se congela; lanza una excepción inmediata (BlockingIOError o EWOULDBLOCK) que vos podés atrapar con un try/except para seguir adelante.

Diferencia en código (Ejemplo)
Bloqueante (Tradicional):

Python
sock.setblocking(True)
print("Esperando datos...")
data = sock.recv(1024)  # Si el cliente no escribe, el programa muere acá temporalmente.
print("Datos recibidos!")

* **No Bloqueante (Tu modelo):**
  ```python
  sock.setblocking(False)
  try:
      data = sock.recv(1024)  # Intenta leer
      print("Leído al toque!")
  except BlockingIOError:
      print("No hay datos todavía, pero no me congelo. ¡Sigo de largo!")
¿Hay más tipos de sockets?
Sí, según cómo manejen la información:

Stream Sockets (SOCK_STREAM): Usan TCP. Son flujos continuos de bytes, confiables y ordenados (los que usás vos).

Datagram Sockets (SOCK_DGRAM): Usan UDP. Mandan paquetes sueltos ("datagramas"). No garantizan que lleguen ni que lo hagan en orden, pero son rápidos como la luz. Se usan para streaming de video, llamadas de voz o videojuegos (donde si se pierde un paquete de posición, no pasa nada porque ya viene el siguiente).

Raw Sockets: Sockets crudos. Te permiten saltarte las capas de transporte y manipular directamente las cabeceras de IP. Se usan para herramientas de hacking o análisis de redes (como Wireshark).

3. Endpoint, IPv4 y HTTP
¿Qué es un Endpoint?
En redes, un Endpoint (punto final) es la combinación exacta de una Dirección IP y un Puerto. Es la dirección postal completa de tu aplicación en el universo de internet.

La IP identifica a la casa (la computadora).

El Puerto identifica a la persona que vive adentro (el proceso/programa).

Ejemplo: 192.168.1.5:8080 es un endpoint. Indica que los datos van dirigidos a la máquina 192.168.1.5, específicamente al programa que está escuchando en el puerto 8080.

¿En qué consiste el protocolo IPv4?
Es el sistema de direccionamiento clásico de internet (Capa de Red). Consiste en darle a cada dispositivo un número de 32 bits, dividido en 4 bloques de números del 0 al 255 separados por puntos (ejemplo: 172.217.162.4, que es Google).
Su único trabajo es el enrutamiento: empaquetar tus datos y pegarle una etiqueta que diga "Origen: Mi IP -> Destino: IP del Servidor", asegurándose de que los routers de internet sepan qué camino tomar para llevar el paquete de una máquina a la otra.

Concepto de HTTP (Hypertext Transfer Protocol)
HTTP es un protocolo de la Capa de Aplicación (vive mucho más arriba que TCP e IP). Es el idioma que hablan los navegadores web y los servidores.

A diferencia de tus sockets de chat que mantienen una conexión abierta todo el tiempo (bidireccional), HTTP es de tipo Request/Response (Petición/Respuesta) y no tiene estado (stateless):

El cliente (navegador) abre una conexión TCP, pide una página: GET /index.html.

El servidor lee el pedido, te devuelve el código HTML de la página.

El servidor cierra la conexión TCP (en versiones viejas) o la deja en espera, pero se olvida de quién sos. Si apretás un botón, se inicia un proceso totalmente nuevo.

4. Profundizando en el Protocolo TCP
Como bien pusiste, TCP es orientado a la conexión, confiable y ordenado. Vamos a ver cómo logra esa "magia" de no perder nada a través de dos mecanismos profundos:

El Saludo de Tres Vías (3-Way Handshake)
Antes de que un cliente de tu chat pueda mandar un "Hola", TCP se asegura de que ambas partes estén listas y sincronizadas. Se mandan 3 paquetes invisibles de control:

Plaintext
Cliente                                      Servidor
   |                                            |
   | ---- [SYN] (Quiero conectar, mi nro es X) ->|
   |                                            |
   | <--- [SYN-ACK] (Te recibo! Mi nro es Y) ---|
   |                                            |
   | ---- [ACK] (Entendido, ¡conectados!) ------>|
   |                                            |
Este saludo sirve para acordar los Números de Secuencia, que son la clave de la confiabilidad.

¿Cómo garantiza TCP que no se pierda nada y llegue ordenado? (Mecanismo ARQ)
Imaginate que mandás el texto "VAMOS JAIKO". TCP rompe ese texto en tres paquetes pequeños:

Paquete 1: "VAM" (Número de secuencia: 1)

Paquete 2: "OS " (Número de secuencia: 2)

Paquete 3: "JAIKO" (Número de secuencia: 3)

¿Qué pasa en el camino? Supongamos que por interferencia en el Wi-Fi, el Paquete 2 se destruye y nunca llega al servidor. El servidor recibe el Paquete 1 y el Paquete 3.

Garantía de Orden: El servidor ve que tiene el byte 1 y el byte 3. Sabe que falta el 2, así que retiene el Paquete 3 en una sala de espera (búfer). No se lo entrega a tu código de Python todavía, porque si lo hiciera, el chat leería "VAMJAIKO".

Garantía de Confiabilidad (Acuse de recibo / ACK): El servidor le manda un mensaje al cliente diciendo: "Recibí hasta el paquete 1. Sigo esperando el paquete 2". Si el cliente ve que pasa un tiempo (Timeout) y el servidor no le dio el "OK" (ACK) del paquete 2, el cliente lo vuelve a reenviar automáticamente.

Una vez que llega el Paquete 2 rezagado, el TCP del servidor los acomoda en orden (1 -> 2 -> 3) y recién ahí le avisa a tu función select() y a tu recv() para que consumas el string perfecto: "VAMOS JAIKO".

Tu código de Python no se tiene que preocupar por cables caídos, paquetes duplicados o interferencias; TCP se disfraza de "caño limpio y perfecto" donde lo que entra por un lado, sale idéntico por el otro.



#
import socket
import select
# en cualquier computadora del mundo la direccion ip 127 0 0 1 es una ip especial llamada IP DE loopback o bucle local y esta asociada al nombre localhost 

como funciona  cuando tu servidor se ata a bin a 127 0 0 1 le estamos diciendo al sistema operativo solo escucha la conexiones que vengan desde adentro de esta misma maquina 

2. El Puerto 55555 (¿Por qué no el 3000?)
Podés usar el puerto 3000 si querés, ¡funciona exactamente igual! El creador de este script metió 55555 simplemente para demostrar que podés elegir casi cualquier número.

En el protocolo TCP/UDP, los puertos van desde el 0 hasta el 65535. Se dividen en tres rangos:

Puertos del 0 al 1023 (Puertos Conocidos): Reservados para el sistema operativo y servicios core (ej: HTTP es 80, HTTPS es 443, SSH es 22). Para levantar algo acá en Linux/Mac, necesitás usar sudo (permisos de administrador).

Puertos del 1024 al 49151 (Puertos Registrados): Acá es donde viven tus herramientas de desarrollo. React usa el 3000, Vite usa el 5173, Flask el 5000, MongoDB el 27017.

Puertos del 49152 al 65535 (Puertos Dinámicos/Privados): Puertos libres que podés usar para lo que quieras sin pisar casi ningún software conocido. El 55555 cae acá.
# ── Configuración del servidor ─────────────────────────────
HOST = "127.0.0.1"   # localhost — solo conexiones locales
PORT = 55555          # puerto elegido (> 1024 = no necesitás permisos de admin)
BUFFER_SIZE = 1024    #


#el modulo lo q usas

¡Qué gran ojo tenés para la estructura del código! Estás tocando un tema clave de la Programación Orientada a Objetos (POO) en Python y cómo se organizan las librerías.

Vamos a dividir tu duda en las dos partes que mencionás: primero, qué hace exactamente esa línea de código (que es un salvavidas total), y segundo, cómo diferenciar cuándo usás el módulo y cuándo usás el objeto/clase.

1. ¿Para qué sirve server_socket.setsockopt(...)?
El nombre viene de "Set Socket Option" (Configurar Opción del Socket). Sirve para cambiar comportamientos internos del socket que vienen definidos por defecto en el sistema operativo.

Particularmente, pasarle socket.SOL_SOCKET, socket.SO_REUSEADDR, 1 sirve para solucionar un dolor de cabeza clásico en el desarrollo de redes.

El problema sin esta línea:
Cuando un servidor TCP se apaga (ya sea porque apretaste Ctrl+C o porque el código tiró un error), el sistema operativo no libera el puerto (en tu caso el 55555) inmediatamente. Lo deja en un estado llamado TIME_WAIT que dura entre 1 y 2 minutos. Es un mecanismo de seguridad de redes por si quedaron paquetes "viajando tarde" por el cable.
Si vos querés reiniciar tu servidor rápido para probar un cambio, el sistema operativo te va a tirar un error horrible: OSError: [Errno 98] Address already in use.

La solución:
Al poner esa línea con el número 1 (que significa True / Activar), le estás diciendo al sistema operativo:

"Che, si mato el servidor y lo vuelvo a levantar, reutilizá el puerto inmediatamente. No me hagas esperar el TIME_WAIT".

socket.SOL_SOCKET: Significa Socket Level. Indica que la opción que vas a cambiar es genérica para cualquier socket, no específica de un protocolo raro.

socket.SO_REUSEADDR: Significa Socket Option Reuse Address. Es la opción específica que querés activar.

2. ¿Cómo diferenciar cuándo usás el Módulo y cuándo usás el Objeto/Clase?
Tu intuición es totalmente correcta. La regla en Python es la siguiente: cuando usás el punto directamente después de la palabra que importaste, estás usando el módulo. Cuando lo usás después de tu variable, estás usando el objeto.

Mirá la diferencia exacta en esa misma línea:

Plaintext
 variable_objeto.método( módulo.CONSTANTE_1, módulo.CONSTANTE_2, valor )
        │           │        │       │           │       │       │
  server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR,   1   )
El Módulo (socket.)
Lo usás como un "diccionario" o "caja de herramientas" gigante donde están guardadas las configuraciones, constantes y la clase constructora.

¿Cuándo va? Cuando necesitás apuntar a un valor fijo que la librería ya definió para todo el mundo (como socket.AF_INET, socket.SOL_SOCKET, socket.SO_REUSEADDR).

Esos valores no cambian, son simplemente números de configuración que el sistema operativo entiende.

El Objeto/Instancia (server_socket.)
Esta es tu variable. Ya no es la "clase abstracta" ni el módulo; es tu "caño" de red real y concreto que creaste en la línea anterior.

setsockopt es un método de instancia (una función que vive adentro de ese objeto específico).

Al ejecutar server_socket.setsockopt(...), estás modificando la configuración de ese socket en particular que guardaste en esa variable, y no de todos los sockets del mundo.

En resumen:
socket.socket(): Usás el módulo para llamar al constructor y fabricar un objeto.

socket.CONSTANTE: Usás el módulo para leer una configuración fija.

server_socket.metodo(): Usás el objeto que vos creaste para que haga una acción (como configurarse, escuchar con .listen(), o cerrarse con .close()).

¿Se ve más clara la diferencia entre usar la "caja de herramientas" (socket) y usar el "juguete que armaste" (server_socket)?



