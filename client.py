"""
=============================================================
  CLIENTE DE CHAT - "El Protocolo Mundial"
=============================================================
  El cliente tiene DOS tareas al mismo tiempo:
    1. Escuchar mensajes que llegan del servidor
    2. Leer lo que el usuario escribe y enviarlo

  ¿Cómo hacemos dos cosas "a la vez" en Python?
  ─────────────────────────────────────────────
  Con threading: creamos un hilo (thread) separado que corre
  en paralelo al hilo principal.

  → Hilo principal:  lee input del usuario → envía al servidor
  → Hilo secundario: escucha mensajes del servidor → los imprime

  Sin esto, si esperamos el input del usuario, nos perdemos
  los mensajes que llegan. El chat quedaría roto.
=============================================================
"""

import socket# soket es una biblioteca que nos permite crear una conexion de red
#entre cliente y servidores , es decir nos permite enviar y recibir datos a traves de la red local 
#o internet.Es la base para construir apliaciones de red como chats, servidores web , etc
#en este caso solo los q estan conectados al wifi local pueden usarlo porque corre de forma local

import threading
import time
import sys

# ── Configuración ──────────────────────────────────────────
HOST = "127.0.0.1"   # IP del servidor (mismo equipo = localhost) como sabemos q es la IP local ?
#sabemos q es la IP local 
PORT = 55555          # Debe coincidir con el del servidor
BUFFER_SIZE = 1024    # Bytes máximos por mensaje
MAX_RETRIES = 3       # Intentos de reconexión si el servidor no responde
RETRY_DELAY = 2       # Segundos entre intentos


# ── Pedir nickname antes de conectar ───────────────────────
print("=" * 45)
print("   💬 CHAT - Cliente de Terminal")
print("=" * 45)

nickname = ""
while not nickname or len(nickname) > 20:
    nickname = input("Tu nickname (máx 20 chars): ").strip()
    if not nickname:
        print("❌ El nickname no puede estar vacío.")
    elif len(nickname) > 20:
        print("❌ Demasiado largo. Máximo 20 caracteres.")


# ── Crear socket del cliente ───────────────────────────────
# Mismas flags que el servidor: IPv4 + TCP
client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)


# ── Conectar al servidor con reintentos ────────────────────
"""
¿Por qué reintentos?
→ El servidor puede estar iniciándose, la red puede tener un
  pico de latencia, o simplemente el timing es malo.
  En lugar de fallar inmediatamente, damos varias chances.
"""
connected = False
for attempt in range(1, MAX_RETRIES + 1):
    try:
        print(f"\n[CLIENTE] Intento {attempt}/{MAX_RETRIES} — conectando a {HOST}:{PORT}...")
        client_socket.connect((HOST, PORT))
        connected = True
        print(f"[CLIENTE] ✅ ¡Conectado al servidor!")
        break
    except ConnectionRefusedError:
        # El servidor no está corriendo o el puerto está cerrado
        print(f"[CLIENTE] ❌ Conexión rechazada. ¿Está corriendo el servidor?")
        if attempt < MAX_RETRIES:
            print(f"[CLIENTE] ⏳ Reintentando en {RETRY_DELAY} segundos...")
            time.sleep(RETRY_DELAY)
    except Exception as e:
        print(f"[CLIENTE] ❌ Error inesperado: {e}")
        break

if not connected:
    print("\n[CLIENTE] 🚫 No se pudo conectar. Verificá que el servidor esté activo.")
    sys.exit(1)  # Salimos con código de error


# ── Hilo receptor: escucha mensajes del servidor ───────────

def receive_messages():
    """
    Esta función corre en un hilo separado (thread).
    Su único trabajo: recibir datos del servidor e imprimirlos.

    ¿Por qué es un hilo separado?
    → Porque recv() es BLOQUEANTE: el programa se detiene
      hasta que llegan datos. Si lo pusiéramos en el hilo
      principal, no podríamos escribir mensajes al mismo tiempo.
    """
    while True:
        try:
            data = client_socket.recv(BUFFER_SIZE)

            if not data:
                # El servidor cerró la conexión
                print("\n[CLIENTE] 🔌 El servidor cerró la conexión.")
                client_socket.close()
                sys.exit(0)

            message = data.decode("utf-8")

            # El servidor nos pide el nickname como primer paso del "handshake"
            if message == "NICK":
                client_socket.sendall(nickname.encode("utf-8"))
            else:
                # Usamos \r para "limpiar" la línea actual antes de imprimir.
                # Esto evita que el mensaje del servidor quede mezclado
                # con lo que el usuario está escribiendo.
                print(f"\r{message}")

        except ConnectionResetError:
            print("\n[CLIENTE] 💥 El servidor se cayó inesperadamente.")
            client_socket.close()
            sys.exit(1)
        except OSError:
            # El socket fue cerrado (probablemente por el hilo principal al salir)
            break
        except Exception as e:
            print(f"\n[CLIENTE] ⚠️  Error en recepción: {e}")
            break


# ── Hilo principal: envía mensajes del usuario ─────────────

def send_messages():
    """
    Corre en el hilo principal.
    Lee lo que el usuario escribe y lo manda al servidor.

    input() es bloqueante también, pero como ya tenemos el hilo
    receptor corriendo en paralelo, esto no es un problema.
    """
    print("\n[CLIENTE] Empezá a escribir. '/salir' para desconectarte.\n")

    while True:
        try:
            message = input()   # Espera que el usuario presione Enter

            if message.strip() == "/salir":
                print("[CLIENTE] 👋 Hasta luego.")
                client_socket.close()
                sys.exit(0)

            if message.strip():  # No enviamos mensajes vacíos
                client_socket.sendall(message.encode("utf-8"))

        except (EOFError, KeyboardInterrupt):
            # EOFError: el usuario cerró stdin (Ctrl+D en Linux/Mac)
            # KeyboardInterrupt: Ctrl+C
            print("\n[CLIENTE] 🔴 Saliendo...")
            client_socket.close()
            sys.exit(0)
        except OSError:
            # Socket cerrado desde otro lado
            print("\n[CLIENTE] 🔌 Conexión perdida.")
            break
        except Exception as e:
            print(f"[CLIENTE] ⚠️  Error enviando: {e}")
            break


# ── Arrancar el hilo receptor ──────────────────────────────
"""
daemon=True: cuando el hilo principal termina, este hilo
también se cierra automáticamente. Sin esto, el programa
podría quedarse "colgado" esperando que el hilo receptor pare.
"""
recv_thread = threading.Thread(target=receive_messages, daemon=True)
recv_thread.start()

# El hilo principal se convierte en el "sender"
send_messages()
