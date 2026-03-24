"""
Lab 06 – Half Duplex Chat Client (TCP)

Half duplex: only ONE side transmits at a time.
Turn order:  Server sends first → Client replies → Server sends → ...
Type 'quit' to end the chat.
"""

import socket

HOST = '127.0.0.1'
PORT = 5003


def main():
    client_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_sock.connect((HOST, PORT))
    print(f"[Half Duplex Client] Connected to {HOST}:{PORT}")
    print("[Client] Server sends first. Wait for server message.\n")

    while True:
        # --- Client's turn to RECEIVE ---
        data = client_sock.recv(1024)
        if not data:
            print("[Client] Server disconnected.")
            break

        msg = data.decode()
        print(f"[Client] Server: {msg}")

        if msg.lower() == 'quit':
            print("[Client] Server ended the chat.")
            break

        # --- Client's turn to SEND ---
        reply = input("[Client] You: ").strip()
        client_sock.sendall(reply.encode())

        if reply.lower() == 'quit':
            print("[Client] Ending chat.")
            break

    client_sock.close()


if __name__ == '__main__':
    main()
