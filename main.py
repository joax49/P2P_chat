import socket
import threading

#host = socket.gethostbyname(socket.gethostbyname())
host = '192.168.1.3'
port = 1726

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

server.bind((host, port))

server.listen()

def connect_to_host(peer_ip_address, peer_port):
    client.connect((peer_ip_address, peer_port))
    
    while True:
        received_message = client.recv(1024).decode('utf-8')
        print(f"{peer_ip_address}: {received_message}")

is_connected = False

while True:
    if(is_connected == False):
        print(f"Your IP address is: {host}")
        
        try:
            peer_address = input("Enter the IP address of your peer to start the connection: ")
            
            connection_thread = threading.Thread(target=connect_to_host, daemon=True, args=(peer_address, port))
            connection_thread.start()
            
            communication_socket, address = server.accept()
            print(f"Connected to {address}")
            is_connected = True
        
        except:
            print("Connection failed")
            continue

    else:
        message = input("")
        
        if message == "break":
            communication_socket.close()
            print(f"Connection with {address} ended!")
            break
        
        else:
            communication_socket.send(message.encode('utf-8'))