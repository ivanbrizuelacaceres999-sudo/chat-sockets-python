import socket
import threading

# --- Configuración del servidor ---
HOST = '127.0.0.1'
PORT = 12345

# --- Lista global de clientes conectados ---
clientes_conectados = []
clientes_lock = threading.Lock()  # Para evitar errores de concurrencia


def crear_socket_servidor():
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.bind((HOST, PORT))
    servidor.listen()
    print(f"[+] Servidor escuchando en {HOST}:{PORT}")
    return servidor


# --- Función para enviar mensaje a todos los demás clientes ---
def broadcast(mensaje, cliente_emisor):
    with clientes_lock:
        for cliente in clientes_conectados:
            if cliente != cliente_emisor:
                try:
                    cliente.send(mensaje.encode('utf-8'))
                except:
                    # Si falla el envío, cerramos el socket
                    cliente.close()
                    clientes_conectados.remove(cliente)

# -------------------------------------------------------------------------------------------------------
# funcion manejar_cliente(socket_cliente, direccion_cliente):
    # Mostrar mensaje de nueva conexión

def manejar_cliente(socket_cliente, direccion_cliente):
    print("Nueva conexión.")

    with clientes_lock:
        clientes_conectados.append(socket_cliente)

    # with clientes_lock:
        # Agregar el cliente a la lista de clientes conectados

    try:
        while True:
            mensaje = socket_cliente.recv(1024).decode()
            if not mensaje:
                print("Cliente se desconectó")
            
            print(mensaje)
            broadcast(mensaje, socket_cliente)

    except ConnectionResetError:
        print("El cliente cerró la conexión abruptamente.")
    #intenta:
        # Bucle principal de recepción de mensajes
            # Recibir mensaje del cliente y decodificarlo

            # Verificar si el mensaje está vacío 
                # (cliente se desconectó)

            # Mostrar mensaje recibido


            # Llamar a la función broadcast para reenviar el mensaje

    # excepto ConnectionResetError:
        # El cliente cerró la conexión abruptamente
    finally:
        with clientes_lock:
            if socket_cliente in clientes_conectados:
                clientes_conectados.remove(socket_cliente)
        
        socket_cliente.close()
        print(f"El cliente {direccion_cliente} se desconectó.")

    # finalmente:
        # with clientes_lock:
            # si el socket del cliente esta en la lista de conectados
                # eliminar de la lista de clientes

        # Cerrar el socket del cliente

        # Informar que el cliente se desconectó
# -----------------------------------------------------------------------------------------------------------


# --- Función principal para iniciar el servidor ---
def iniciar_servidor():
    servidor = crear_socket_servidor()

    while True:
        socket_cliente, direccion = servidor.accept()
        hilo = threading.Thread(target=manejar_cliente, args=(socket_cliente, direccion))
        hilo.start()

# --- Punto de entrada ---
if __name__ == "__main__":
    iniciar_servidor()
    