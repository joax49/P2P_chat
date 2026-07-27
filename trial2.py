import socket
import threading
import stun

nat_type, public_ip, public_port = stun.get_ip_info()

port = 1726

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("0.0.0.0", port))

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

def punch_hole(sock, peer_ip, peer_port, attempts=5):
    for _ in range(attempts):
        sock.sendto(b"__punch__", (peer_ip, peer_port))

print(f"Your public IP address is: {public_ip}, port: {public_port}")

peer_ip = input("Enter your peer's public IP: ").strip()
peer_port = int(input("Enter your peer's public port: ").strip())

listener_thread = threading.Thread(target=listen, args=(sock,), daemon=True)
listener_thread.start()

punch_hole(sock, peer_ip, peer_port)
print(f"Ready. Type messages to send to {peer_ip}:{peer_port} ('break' to quit).\n")

while True:
    message = input("You: ")
    if message == "break":
        sock.close()
        print("Connection closed.")
        break
    sock.sendto(message.encode("utf-8"), (peer_ip, peer_port))