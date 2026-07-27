"""
P2P chat over the internet using UDP hole punching.

Requires:
    pip install pystun3 --break-system-packages   (Windows: just `pip install pystun3`)

How it works:
    1. Each peer queries a public STUN server to learn its own PUBLIC (ip, port)
       as seen from the internet -- this is what NAT actually exposes.
    2. Both peers exchange that public (ip, port) with each other out-of-band
       (here: just typed in manually, like your original script).
    3. Both peers start sending UDP packets to each other's public (ip, port)
       at roughly the same time. The outbound packet "opens" a temporary hole
       in each NAT, so the router accepts the reply coming back from the peer,
       even though nobody port-forwarded anything.
    4. Once packets get through both ways, you have a live P2P UDP channel.

Note: this does NOT work against "symmetric" NAT (common in some corporate
networks / mobile carriers), because those assign a different public port
per destination, so the port you learn from STUN won't be the one the peer
needs to hit. Most home routers are fine.
"""

import socket
import threading

try:
    import stun
except ImportError:
    raise SystemExit("Missing dependency. Run: pip install pystun3 --break-system-packages")


LOCAL_PORT = 1726  # pick any free UDP port


def get_public_address(local_port):
    """Ask a public STUN server what our public IP:port looks like."""
    nat_type, external_ip, external_port = stun.get_ip_info(
        source_port=local_port,
        stun_host="stun.l.google.com",
        stun_port=19302,
    )
    return nat_type, external_ip, external_port


def listen(sock):
    """Background thread: print anything the peer sends us."""
    while True:
        try:
            data, addr = sock.recvfrom(1024)
            message = data.decode("utf-8")
            if message == "__punch__":
                # this is just a hole-punch probe packet, ignore it
                continue
            print(f"\n{addr[0]}:{addr[1]} says: {message}")
        except OSError:
            break


def punch_hole(sock, peer_ip, peer_port, attempts=5):
    """Fire a few packets at the peer to open the NAT hole on our side."""
    for _ in range(attempts):
        sock.sendto(b"__punch__", (peer_ip, peer_port))


def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("0.0.0.0", LOCAL_PORT))

    print("Querying STUN server for your public address...")
    nat_type, public_ip, public_port = get_public_address(LOCAL_PORT)
    print(f"NAT type: {nat_type}")
    print(f"Your public address is: {public_ip}:{public_port}")
    print("Share this address with your peer.\n")

    peer_ip = input("Enter your peer's public IP: ").strip()
    peer_port = int(input("Enter your peer's public port: ").strip())

    # Start listening for incoming messages in the background
    listener_thread = threading.Thread(target=listen, args=(sock,), daemon=True)
    listener_thread.start()

    print("Punching hole through NAT...")
    punch_hole(sock, peer_ip, peer_port)
    print(f"Ready. Type messages to send to {peer_ip}:{peer_port} ('break' to quit).\n")

    while True:
        message = input("")
        if message == "break":
            sock.close()
            print("Connection closed.")
            break
        sock.sendto(message.encode("utf-8"), (peer_ip, peer_port))


if __name__ == "__main__":
    main()