"""
=============================================================
  SERVIDOR DE CHAT - "El Protocolo Mundial"
=============================================================
  Técnica: select() — sin hilos, un solo loop que lo controla todo.

  ¿Cómo funciona select()?
  ─────────────────────────
  select() es una función del sistema operativo que "observa"
  una lista de sockets y nos avisa cuáles tienen datos listos
  para leer, sin bloquearnos esperando uno por uno.

  En vez de un hilo por cliente (threading), usamos UN solo loop
  que pregunta constantemente: "¿alguien tiene algo para mí?"

  Analogía: es como un mozo en un restaurante que mira TODAS
  las mesas a la vez, en lugar de quedarse parado en una sola.
=============================================================
"""

import socket
import select

# ── Configuración del servidor ─────────────────────────────
HOST = "127.0.0.1"   # localhost — solo conexiones locales
PORT = 55555          # puerto elegido (> 1024 = no necesitás permisos de admin)
BUFFER_SIZE = 1024    # bytes máximos que leemos de una vez

# ── Crear el socket del servidor ───────────────────────────
# AF_INET = trabaja con IPv4 (ej: 192.168.1.1)
# SOCK_STREAM = protocolo TCP (conexión confiable, orientada a flujo)
#objeto_creado = módulo.Clase(módulo.CONSTANTE_1, módulo.CONSTANTE_2)
 #     │            │      │       │     │            │       │
#server_socket =  socket.socket( socket.AF_INET,    socket.SOCK_STREAM )


server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

# SO_REUSEADDR: evita el error "Address already in use" si reiniciás el server rápido.
# Sin esto tendriamos que esperar ~2 minutos antes de volver a usar el puerto.
server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
#setsockopt sirve para cambiar el comportamiento interno del socket q vienen definido por defecto en el sistema operativo 



#El flujo completo hasta acá:
#socket.socket(): Creás el aparato telefónico.

#setsockopt(): Le decimos que si se corta la llamada, te deje usar el mismo cable enseguida.

#bind(): Le asignamos un número de teléfono exclusivo (127.0.0.1:55555).

#listen(): Activás la línea y habilitás el contestador automático con 5 lugares en la cola de espera.

server_socket.bind((HOST, PORT))

server_socket.listen(5)


# setblocking(False): El socket no se "congela" esperando datos (modo no-bloqueante).
# Esto es obligatorio para que select() pueda monitorear este socket junto a los demás,
# permitiendo que un solo hilo atienda múltiples peticiones a la vez sin trabarse.
server_socket.setblocking(False)# en false para poder usar select


print(f"[SERVIDOR] 🟢 Escuchando en {HOST}:{PORT} ...")
print("[SERVIDOR] Esperando gente en la red...\n")

# ── Estructuras de datos ───────────────────────────────────

# inputs: lista de sockets que select() va a monitorear.
# Siempre incluye el server_socket (para detectar nuevas conexiones).
inputs = [server_socket]

# clients: diccionario {socket → nickname}
# Nos permite saber quién es quién en todo momento.
clients = {}

# pending: sockets que se conectaron pero todavía no enviaron su nickname.
# Los tenemos separados porque aún no los podemos identificar.
pending = []


# ── Funciones auxiliares ───────────────────────────────────

def broadcast(message: str, sender_socket: socket.socket):
    """
    Envía un mensaje a TODOS los clientes conectados,
    excepto al que lo mandó (sender_socket).

    ¿Por qué excluir al sender?
    → El cliente ya sabe lo que escribió.
      Si se lo mandamos, lo vería duplicado.
    """
    encoded = message.encode("utf-8")

    # list(clients.keys()) crea una copia de las claves.
    # Esto es importante: si borramos un cliente dentro del loop,
    # no tiramos un RuntimeError por modificar el dict mientras iteramos.
    for sock in list(clients.keys()):
        if sock is not sender_socket:
            try:
                sock.sendall(encoded)
            except Exception:
                # Si falla el envío, el cliente probablemente se cayó
                remove_client(sock)


def remove_client(sock: socket.socket):
    """
    Limpia y desconecta un cliente .
    Maneja tanto clientes ya identificados como clientes en pending.
    """
    if sock in clients:
        nickname = clients[sock]
        del clients[sock]           # Lo sacamos del diccionario
        if sock in inputs:
            inputs.remove(sock)     # Ya no lo monitoreamos con select()
        sock.close()                # Cerramos la conexión TCP
        print(f"[SERVIDOR] ❌ {nickname} se desconectó.")
        broadcast(f"\ [{nickname}] abandonó el chat", sock)

    elif sock in pending:
        pending.remove(sock)
        if sock in inputs:
            inputs.remove(sock)
        sock.close()
        print("[SERVIDOR] ❌ Cliente anónimo desconectado antes de enviar nickname.")


# ── Loop principal del servidor ────────────────────────────
print("[SERVIDOR] Loop principal iniciado. Ctrl+C para apagar.\n")

try:
    while True:
        """
        select.select(inputs, outputs, errors, timeout)
        ────────────────────────────────────────────────
        - inputs:  sockets que queremos leer
        - outputs: sockets que queremos escribir (no usamos aquí)
        - errors:  sockets con errores
        - timeout: 1.0 seg → si nadie habla en 1 seg, seguimos igual
                   (sin timeout, el loop se congela esperando para siempre)

        Retorna tres listas:
        - readable:    sockets con datos listos para leer
        - _:           sockets listos para escribir (ignoramos)
        - exceptional: sockets con errores
        """
        readable, _, exceptional = select.select(inputs, [], inputs, 1.0)

        # ── Procesar sockets listos para leer ─────────────
        for sock in readable:

            # CASO 1: El socket activo es el servidor → nueva conexión entrante
            if sock is server_socket:
                client_sock, addr = server_socket.accept()
                client_sock.setblocking(False)   # También non-blocking
                inputs.append(client_sock)       # Lo agregamos al monitoreo
                pending.append(client_sock)      # Esperamos su nickname

                print(f"[SERVIDOR] 🔌 Nueva conexión desde {addr}")

                # Le pedimos el nickname. "NICK" es nuestra señal interna.
                # El cliente sabe que cuando recibe "NICK", debe responder con su nombre.
                client_sock.sendall("NICK".encode("utf-8"))

            # CASO 2: Es un cliente existente — tiene datos para leer
            else:
                try:
                    data = sock.recv(BUFFER_SIZE)

                    if data:
                        message = data.decode("utf-8").strip()

                        # Sub-caso A: El cliente aún no mandó su nickname
                        if sock in pending:
                            nickname = message

                            # Validación básica de nickname
                            if not nickname or len(nickname) > 20:
                                sock.sendall("[ERROR] Nickname inválido (1-20 chars).\n".encode("utf-8"))
                                remove_client(sock)
                                continue

                            clients[sock] = nickname    # Lo registramos
                            pending.remove(sock)        # Ya no es "pendiente"

                            print(f"[SERVIDOR] ✅ '{nickname}' se unió al chat.")
                            broadcast(f"\n🎉 [{nickname}] entró al chat. ¡Bienvenido!", sock)
                            sock.sendall(
                                f"[SERVER] ¡Conectado! Sos [{nickname}]. Ya podés chatear 💬\n"
                                .encode("utf-8")
                            )

                        # Sub-caso B: Es un mensaje normal — hacemos broadcast
                        else:
                            nickname = clients.get(sock, "???")
                            full_message = f"[{nickname}]: {message}"
                            print(full_message)
                            broadcast(full_message, sock)

                    else:
                        # data vacía = el cliente cerró la conexión limpiamente
                        remove_client(sock)

                except ConnectionResetError:
                    # El cliente se cayó sin avisar (ej: cerró la terminal a lo bruto)
                    remove_client(sock)
                except Exception as e:
                    print(f"[SERVIDOR] ⚠️  Error inesperado: {e}")
                    remove_client(sock)

        # ── Procesar sockets con errores ───────────────────
        for sock in exceptional:
            print("[SERVIDOR] ⚠️  Socket con error detectado.")
            remove_client(sock)

except KeyboardInterrupt:
    print("\n[SERVIDOR] 🔴 Apagando servidor...")
    broadcast("[SERVER] El servidor se está apagando.", server_socket)
    for sock in list(clients.keys()):
        sock.close()
    server_socket.close()
    print("[SERVIDOR] ✅ Cerrado limpiamente.")
