import socket
import threading
import stun
import time

host = '0.0.0.0'
port = 1726

# Query STUN first, using the same port we'll bind our real socket to
nat_type, public_ip, public_port = stun.get_ip_info(source_port=port)

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
sock.bind((host, port))

punch_received = threading.Event()

# Shared, mutable "current known peer address" -- gets corrected automatically
# the moment we actually receive something, in case the STUN-reported port
# doesn't match what the peer's NAT is really using.
peer_addr = {"ip": None, "port": None}


def listen(sock):
    while True:
        try:
            data, addr = sock.recvfrom(1024)
            print(f"[recv] from {addr}: {data}")  # <-- debug line, shows the REAL observed sender address/port

            # Trust the address we actually received from over whatever was typed in/STUN-reported
            peer_addr["ip"], peer_addr["port"] = addr

            message = data.decode("utf-8")

            if message == "__punch__":
                sock.sendto(b"__stop_punch__", addr)
                continue
            elif message == "__stop_punch__":
                punch_received.set()
                continue

            print(f"\n{addr[0]}:{addr[1]} says: {message}")

        except OSError:
            break


def punch_hole(sock, peer_ip, peer_port):
    while not punch_received.is_set():
        sock.sendto(b"__punch__", (peer_ip, peer_port))
        time.sleep(1.0)
        sock.sendto(b"hi", (peer_ip, peer_port))  # manual debug signal, kept intentionally


is_connected = False

while True:
    if not is_connected:
        print(f"Your IP address is: {public_ip}")
        print(f"Your port is: {public_port}")
        print(f"NAT type: {nat_type}")

        try:
            peer_address = input("Enter the IP address of your peer to start the connection: ")
            peer_port = int(input("Enter the port of your peer: "))

            # Seed peer_addr with what we were told, before we've received anything real yet
            peer_addr["ip"], peer_addr["port"] = peer_address, peer_port

            connection_thread = threading.Thread(target=listen, args=(sock,), daemon=True)
            connection_thread.start()

            punch_hole(sock, peer_address, peer_port)
            print(f"Ready. Type messages to send to {peer_addr['ip']}:{peer_addr['port']} ('break' to quit).\n")

            is_connected = True

        except Exception as e:
            print(f"Connection failed: {e}")
            continue

    else:
        message = input("You: ")

        if message == "break":
            sock.close()
            print(f"Connection with {peer_addr['ip']}:{peer_addr['port']} ended!")
            break
        else:
            # Always send to the most recently OBSERVED peer address, not the originally typed-in one
            sock.sendto(message.encode("utf-8"), (peer_addr["ip"], peer_addr["port"]))