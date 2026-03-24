"""
Lab 06 – Half Duplex Chat Server (TCP)

Half duplex: only ONE side transmits at a time.
Turn order:  Server sends first → Client replies → Server sends → ...
The side that is not sending must wait (receive only).
Type 'quit' to end the chat.
"""

import socket

HOST = '127.0.0.1'
PORT = 5003


def main():
    server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_sock.bind((HOST, PORT))
    server_sock.listen(1)
    print(f"[Half Duplex Server] Listening on {HOST}:{PORT} ...")

    conn, addr = server_sock.accept()
    print(f"[Server] Client connected: {addr}")
    print("[Server] You send first. Type 'quit' to end.\n")

    while True:
        # --- Server's turn to SEND ---
        msg = input("[Server] You: ").strip()
        conn.sendall(msg.encode())

        if msg.lower() == 'quit':
            print("[Server] Ending chat.")
            break

        # --- Server's turn to RECEIVE ---
        data = conn.recv(1024)
        if not data:
            print("[Server] Client disconnected.")
            break

        reply = data.decode()
        print(f"[Server] Client: {reply}")

        if reply.lower() == 'quit':
            print("[Server] Client ended the chat.")
            break

    conn.close()
    server_sock.close()


if __name__ == '__main__':
    main()
