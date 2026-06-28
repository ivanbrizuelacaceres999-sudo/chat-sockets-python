''' COMPLETA LA FUNCION FALTANTE '''

import socket
import threading

# --- Configuración del servidor ---
HOST = '127.0.0.1'
PORT = 12345

# --- Lista global de clientes conectados ---
clientes_conectados = []
clientes_lock = threading.Lock()  # Para evitar errores de concurrencia


#-----------------------------------------------------------------------
# funcion crear_socket_servidor():
    # Crear un socket TCP
    # servidor = '' # Usar socket.socket con los argumentos correctos

    # Asociar el socket a la dirección y puerto del servidor
    # Usar bind() con HOST y PORT

    # Escuchar conexiones entrantes

    # Imprimir "Servidor escuchando en {HOST}:{PORT}"

    # Devolver el socket creado 
    
#-----------------------------------------------------------------------


def crear_socket_servidor():
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.bind((HOST,PORT))
    servidor.listen()
    print(f"servidor escuchando en {HOST}:{PORT}")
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

# --- Función para manejar a un cliente ---
def manejar_cliente(socket_cliente, direccion_cliente):
    print(f"[+] Nueva conexión desde {direccion_cliente}")

    with clientes_lock:
        clientes_conectados.append(socket_cliente)

    try:
        while True:
            mensaje = socket_cliente.recv(1024).decode('utf-8')
            if not mensaje:
                break  # Cliente cerró conexión
            print(f"[{direccion_cliente}] {mensaje}")
            broadcast(f"[{direccion_cliente}] {mensaje}", socket_cliente)
    except ConnectionResetError:
        pass  # Cliente se desconectó forzadamente
    finally:
        with clientes_lock:
            if socket_cliente in clientes_conectados:
                clientes_conectados.remove(socket_cliente)
        socket_cliente.close()
        print(f"[-] Cliente desconectado: {direccion_cliente}")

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