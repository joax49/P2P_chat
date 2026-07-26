import socket
import threading

#host = socket.gethostbyname(socket.gethostbyname())
host = '192.168.1.3'
port = 1726

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

server.bind((host, port))

server.listen()

def connect_to_host(host_to_connect, port_to_connect):
    client.connect((host_to_connect, port_to_connect))
    
    client.send("Hello world!".encode('utf-8'))
    print(client.recv(1024).decode('utf-8'))

connection_thread = threading.Thread(target=connect_to_host, daemon=True, args=('192.168.1.3', port))

while True:
    start_connection = int(input("Enter 1 to start the connection: "))
    if(start_connection == 1):
        connection_thread.start()
            
        communication_socket, address = server.accept()
        print(f"Connected to {address}")
        message = communication_socket.recv(1024).decode('utf-8')
        print(f"Message from client is: {message}")
        communication_socket.send("Got your message, thank you!".encode('utf-8'))
        communication_socket.close()
        print(f"Connection with {address} ended!")
        break
    
    else: continue