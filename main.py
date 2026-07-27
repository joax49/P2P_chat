import socket
import threading
import stun
import time

nat_type, public_ip, public_port = stun.get_ip_info()

#host = socket.gethostbyname(socket.gethostbyname())
host = '0.0.0.0'
port = 1726

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((host, port))

def listen(sock):
    while True:
        try:
            data, addr = sock.recvfrom(1024)
            message = data.decode("utf-8")
            if message == "__punch__":
                continue
            print(f"\n{addr[0]}:{addr[1]} says: {message}")
        except OSError:
            break

def punch_hole(sock, peer_ip, peer_port, attempts=20):
    for _ in range(attempts):
        sock.sendto(b"__punch__", (peer_ip, peer_port))
        time.sleep(1.0)

is_connected = False

while True:
    if(is_connected == False):
        print(f"Your IP address is: {public_ip}")
        print(f"Your port is: {public_port}")
        print(f"NAT type: {nat_type}")
        
        try:
            peer_address = input("Enter the IP address of your peer to start the connection: ")
            peer_port = int(input("Enter the port of your peer: "))
            
            connection_thread = threading.Thread(target=listen, daemon=True, args=(sock,))
            connection_thread.start()
            
            punch_hole(sock, peer_address, peer_port)
            print(f"Ready. Type messages to send to {peer_address}:{peer_port} ('break' to quit).\n")

            is_connected = True
        
        except:
            print("Connection failed")
            continue

    else:
        message = input("You: ")
        
        if message == "break":
            sock.close()
            print(f"Connection with {peer_address} ended!")
            break
        
        else:
            sock.sendto(message.encode("utf-8"), (peer_address, peer_port))