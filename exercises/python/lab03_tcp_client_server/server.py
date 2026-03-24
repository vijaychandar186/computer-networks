"""
Lab 03 – Simple TCP/IP Server
- Listens for one client connection
- Receives a message from the client
- Sends a response back
- Repeats until client sends 'quit'
"""

import socket

HOST = '127.0.0.1'
PORT = 5000


def main():
    server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # Allow reuse of address immediately after server stops
    server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    server_sock.bind((HOST, PORT))
    server_sock.listen(1)
    print(f"[Server] Listening on {HOST}:{PORT} ...")

    conn, addr = server_sock.accept()
    print(f"[Server] Connected by {addr}")

    while True:
        data = conn.recv(1024)
        if not data:
            print("[Server] Client disconnected.")
            break

        message = data.decode()
        print(f"[Server] Received: {message}")

        if message.lower() == 'quit':
            print("[Server] Client requested quit. Closing.")
            conn.sendall("Goodbye!".encode())
            break

        response = input("[Server] Enter response: ")
        conn.sendall(response.encode())

    conn.close()
    server_sock.close()


if __name__ == '__main__':
    main()
