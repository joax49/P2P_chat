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
    
    while True:
        print(client.recv(1024).decode('utf-8'))

connection_thread = threading.Thread(target=connect_to_host, daemon=True, args=('192.168.1.3', port))

start_connection = 0

while True:
    if(start_connection != 1):
        start_connection = int(input("Enter 1 to start the connection: "))
        if(start_connection == 1):
            connection_thread.start()
                                
            communication_socket, address = server.accept()
            print(f"Connected to {address}")
        else:
            continue

    else:
        message = input()
        
        if message == "break":
            communication_socket.close()
            print(f"Connection with {address} ended!")
            break
        
        else:
            communication_socket.send(message.encode('utf-8'))