"""
Lab 03 – Simple TCP/IP Client
- Connects to the TCP server
- Sends messages entered by the user
- Receives and prints the server's response
- Type 'quit' to end the session
"""

import socket

HOST = '127.0.0.1'
PORT = 5000


def main():
    client_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_sock.connect((HOST, PORT))
    print(f"[Client] Connected to server at {HOST}:{PORT}")

    while True:
        message = input("[Client] Enter message: ")
        client_sock.sendall(message.encode())

        response = client_sock.recv(1024)
        print(f"[Client] Server replied: {response.decode()}")

        if message.lower() == 'quit':
            break

    client_sock.close()
    print("[Client] Connection closed.")


if __name__ == '__main__':
    main()
