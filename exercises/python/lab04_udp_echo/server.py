"""
Lab 04 – UDP Echo Server
- Receives a datagram from the client
- Echoes the exact same data back to the sender
- 'quit' message causes the server to stop
"""

import socket

HOST = '127.0.0.1'
PORT = 5001


def main():
    server_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server_sock.bind((HOST, PORT))
    print(f"[UDP Echo Server] Listening on {HOST}:{PORT} ...")

    while True:
        data, addr = server_sock.recvfrom(1024)
        message = data.decode()
        print(f"[Server] Received from {addr}: {message}")

        # Echo the message back unchanged
        server_sock.sendto(data, addr)
        print(f"[Server] Echoed back: {message}")

        if message.lower() == 'quit':
            print("[Server] Quit signal received. Shutting down.")
            break

    server_sock.close()


if __name__ == '__main__':
    main()
