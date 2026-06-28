'''COMPLETA LA FUNCION FALTANTE '''

import socket
import threading

# --- Configuración del cliente ---
HOST = '127.0.0.1'
PORT = 12345

def crear_socket_cliente():
    """Crea y devuelve un socket TCP conectado al servidor."""
    cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    cliente.connect((HOST, PORT))
    print(f"[+] Conectado al servidor {HOST}:{PORT}")
    return cliente

def recibir_mensajes(socket_cliente):
    """Bucle para recibir mensajes del servidor."""
    while True:
        try:
            mensaje = socket_cliente.recv(1024).decode('utf-8')
            if not mensaje:
                print("[i] Conexión cerrada por el servidor.")
                break
            print(mensaje)
        except:
            print("[!] Error al recibir mensaje. Cerrando conexión.")
            break

# funcion enviar_mensajes(socket_cliente):
def enviar_mensajes(socket_cliente):
    try:
        while True:
            mensaje = input("Mensaje: ")

            if mensaje == "/salir":
                print("Saliendo...")
                break

        socket_cliente.send(mensaje.encode())

    except KeyboardInterrupt:
        print("Se ha interrumpido manualmente.")

#     intentar:
#         implementar un bucle infinito
#             Leer mensaje del entrada del usuario

#             Verificar si el mensaje es "/salir"
#                 mostrar mensaje de cierre
#                 salir del bucle

#             Enviar el mensaje codificado por el socket al servidor

#     excepto si se interrumpe con el teclado (Ctrl+C):
#         mostrar mensaje de interrupción


def iniciar_cliente():
    socket_cliente = crear_socket_cliente()

    # Crear hilo para escuchar mensajes entrantes
    hilo_recepcion = threading.Thread(target=recibir_mensajes, args=(socket_cliente,))
    hilo_recepcion.daemon = True
    hilo_recepcion.start()

    # Enviar mensajes en el hilo principal
    enviar_mensajes(socket_cliente)

    # Cerrar conexión al salir
    socket_cliente.close()
    print("[-] Desconectado del servidor.")

if __name__ == "__main__":
    iniciar_cliente()