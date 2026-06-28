# 💬 Chat Mundial — El Protocolo

> *"El mundo ha olvidado cómo hablar. Solo vos podés reescribir el protocolo."*

---

## ¿Quién sos después de este reto?

Sos alguien que entiende que Internet no es magia. Es código que escucha,
que grita en broadcast, que maneja silencios inesperados y sigue en pie.

Construiste un sistema de comunicación desde cero, con sockets crudos y sin
frameworks que te oculten la realidad. Eso te hace parte de un grupo pequeño
que sabe qué pasa *debajo del capó*.

---

## ¿Cómo sobrevivió la aplicación?

Tres decisiones clave la mantuvieron viva:

1. **`select()`** — El servidor nunca se bloquea esperando a un solo cliente.
   Observa todos los sockets a la vez y reacciona al que tenga datos.

2. **Manejo de excepciones por socket** — Un cliente que se cae no tumba al servidor.
   Cada error se aísla, se limpia, y el loop sigue.

3. **Threading en el cliente** — El usuario puede escribir y recibir mensajes
   al mismo tiempo, sin que uno bloquee al otro.

---

## ¿Qué aprendiste cuando todo se rompió?

- Que `recv()` retorna bytes vacíos cuando el otro lado cierra la conexión.
- Que modificar un diccionario mientras lo iterás causa errores silenciosos.
- Que `setblocking(False)` es la diferencia entre un servidor reactivo y uno zombie.
- Que los errores de red no son excepciones raras — son el estado normal.

---

## 🗺️ Estructura del Proyecto

```
chat_mundial/
├── server.py    → El servidor. Usa select() para manejar múltiples clientes.
└── client.py    → El cliente. Usa threading para enviar y recibir al mismo tiempo.
```

---

## 🚀 Cómo Correrlo

### Requisitos
- Python 3.7 o superior
- Sin librerías externas (todo es de la biblioteca estándar)

### Paso 1 — Iniciá el servidor

Abrí una terminal y ejecutá:

```bash
python server.py
```

Deberías ver:
```
[SERVIDOR] 🟢 Escuchando en 127.0.0.1:55555 ...
[SERVIDOR] Esperando héroes de red...
```

### Paso 2 — Conectá un cliente

En **otra terminal** (podés abrir cuántas quieras):

```bash
python client.py
```

Te va a pedir tu nickname y luego entrarás al chat.

### Paso 3 — Probá con varios clientes

Abrí 3 o más terminales, conectá clientes con distintos nicknames, y verificá que:
- Lo que escribe uno lo ven todos los demás
- Si cerrás uno (Ctrl+C), los demás siguen conectados
- El servidor sigue corriendo sin importar qué pase con los clientes

### Comandos disponibles en el cliente

| Comando    | Efecto                     |
|------------|----------------------------|
| `/salir`   | Desconectarse del chat     |
| `Ctrl+C`   | Salida de emergencia       |

---

## 🧠 Conceptos Clave

### 1. ¿Qué es un Socket?

Un socket es un punto final de comunicación entre dos programas. Pensalo como
un teléfono: uno llama (cliente), otro atiende (servidor), y se establece
una línea de comunicación.

```
[Cliente A] ──┐
[Cliente B] ──┼──► [Servidor] ◄── gestiona todo con select()
[Cliente C] ──┘
```

En Python, los sockets se crean así:

```python
# IPv4 + TCP: la combinación más común en internet
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
```

| Parámetro         | Significado                        |
|-------------------|------------------------------------|
| `AF_INET`         | Usa direcciones IPv4 (ej: 127.0.0.1) |
| `SOCK_STREAM`     | Protocolo TCP (confiable, ordenado)  |

---

### 2. ¿Qué es `select()` y por qué lo usamos?

`select()` es una llamada al sistema operativo que monitorea múltiples
sockets simultáneamente y nos dice cuáles tienen datos listos para leer.

**Sin select()** (problemático):
```
loop:
    cliente_1.recv()  ← se congela si cliente_1 no habla
    cliente_2.recv()  ← nunca llega acá mientras espera al 1
```

**Con select()** (correcto):
```
loop:
    listos = select([cliente_1, cliente_2, cliente_3])
    para cada uno en listos:
        leer su mensaje  ← solo los que YA tienen datos
```

En el código:
```python
readable, _, exceptional = select.select(inputs, [], inputs, 1.0)
#          ↑ ignoramos outputs porque no los usamos
#                                               ↑ timeout de 1 segundo
```

**El timeout de 1.0 segundo** es importante: sin él, `select()` esperaría
para siempre si nadie habla. Con 1 segundo, el loop "despierta" cada segundo
aunque no haya actividad, permitiendo manejar señales como Ctrl+C.

---

### 3. El "Handshake" del Nickname

Cuando un cliente se conecta, ocurre este intercambio antes de empezar a chatear:

```
Servidor                    Cliente
   |                           |
   |──── "NICK" ──────────────►|  "Te pido tu nombre"
   |                           |
   |◄─── "Ezequiel" ───────────|  "Me llamo Ezequiel"
   |                           |
   |──── "Bienvenido!" ───────►|  "Ok, entraste"
   |                           |
   |  [Chat normal desde acá]  |
```

Este patrón se llama **protocolo de aplicación**: reglas que definís vos
sobre qué datos se intercambian y en qué orden.

---

### 4. Broadcast: el megáfono del servidor

Cuando llega un mensaje, el servidor lo reenvía a todos los demás clientes:

```python
def broadcast(message, sender_socket):
    for sock in list(clients.keys()):   # ← list() para evitar errores
        if sock is not sender_socket:   # ← no le mandás de vuelta al que habló
            sock.sendall(message.encode("utf-8"))
```

¿Por qué `list(clients.keys())`?
→ Si durante el loop un cliente se desconecta y lo borramos del diccionario,
  Python tiraría un error (`RuntimeError: dictionary changed size during iteration`).
  Crear una copia con `list()` al inicio del loop evita esto.

---

### 5. Threading en el cliente

El cliente necesita hacer dos cosas a la vez:
- **Escuchar** mensajes que llegan
- **Enviar** lo que el usuario escribe

Ambas operaciones son bloqueantes (se "detienen" esperando). La solución es
usar un hilo separado para una de ellas:

```
Hilo Principal (main)      Hilo Secundario (recv_thread)
────────────────────────   ────────────────────────────
input() → espera usuario   recv() → espera servidor
send al servidor    ──►    ◄── imprime lo que llega
```

```python
recv_thread = threading.Thread(target=receive_messages, daemon=True)
recv_thread.start()
# El hilo principal sigue ejecutando send_messages()
```

`daemon=True` significa: "cuando el programa principal termine, este hilo
también muere automáticamente, aunque esté en medio de algo."

---

### 6. Manejo de Desconexiones

Los clientes se pueden ir de tres maneras:

| Situación | Cómo se detecta |
|-----------|-----------------|
| Cierre limpio (`/salir`) | `recv()` retorna `b""` (bytes vacíos) |
| Crash o Ctrl+C brusco | `ConnectionResetError` |
| Error de red | Cualquier `Exception` en el bloque recv |

En todos los casos, la función `remove_client()` limpia todo:

```python
def remove_client(sock):
    if sock in clients:
        del clients[sock]      # sacar del diccionario
        inputs.remove(sock)    # sacar del monitoreo de select()
        sock.close()           # cerrar la conexión TCP
        broadcast("se fue", sock)  # avisar a los demás
```

---

### 7. Flujo Completo — De punta a punta

```
Cliente escribe "hola a todos"
        │
        ▼
client_socket.sendall("hola a todos".encode())
        │
        ▼ (viaja por TCP/IP)
        │
server.py — select() detecta datos en ese socket
        │
        ▼
data = sock.recv(1024) → "hola a todos"
nickname = clients[sock] → "Ezequiel"
full_message = "[Ezequiel]: hola a todos"
        │
        ▼
broadcast(full_message, sender_socket)
        │
     ┌──┴──┐
     ▼     ▼
  Cliente B  Cliente C
  imprime    imprime
"[Ezequiel]: hola a todos"
```

---

## 🧯 Errores Comunes y Soluciones

| Error | Causa | Solución |
|-------|-------|----------|
| `Address already in use` | El servidor anterior no cerró bien | Espera 30 seg o usa `SO_REUSEADDR` (ya está en el código) |
| `Connection refused` | El servidor no está corriendo | Iniciá `server.py` primero |
| Mensajes mezclados en pantalla | El `input()` y el `print()` compiten | Es normal en terminal; en una app real se usa una UI |
| El servidor no reacciona a Ctrl+C | El timeout de `select()` lo bloquea | El timeout de 1.0s lo soluciona (ya está configurado) |

---

## 🔬 Experimentos para Aprender Más

Probá estos cambios para entender mejor cómo funciona todo:

1. **Sacá el `daemon=True`** del hilo receptor en el cliente y fijate qué pasa cuando intentás cerrar el programa.

2. **Cambiá `server_socket.setblocking(False)`** a `True` y tratá de conectar dos clientes al mismo tiempo. ¿Qué ocurre?

3. **Eliminá el `list()`** en `broadcast()` (`for sock in clients.keys()`) y desconectá un cliente mientras otro habla. ¿Qué error aparece?

4. **Sacá el timeout** del `select()` (`select.select(inputs, [], inputs)`) y probá apagar el servidor con Ctrl+C. ¿Qué pasa?

---

## 📚 Conceptos para Seguir Estudiando

- **asyncio** — la alternativa moderna a `select()` en Python
- **TCP vs UDP** — cuándo usar conexión confiable vs velocidad
- **Protocolo de aplicación** — cómo diseñar el "lenguaje" entre cliente y servidor
- **TLS/SSL** — cómo encriptar la comunicación (el chat hoy viaja en texto plano)
- **WebSockets** — sockets para aplicaciones web

---

*Construido con sockets crudos, bugs honestos, y mucho `print()` de debugging.*
