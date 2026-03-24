"""
Lab 05 – Day-Time Client
- Connects to the concurrent day-time server
- Sends requests: 'date', 'time', or 'datetime'
- Multiple instances of this client can run simultaneously
"""

import socket

HOST = '127.0.0.1'
PORT = 5002


def main():
    client_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_sock.connect((HOST, PORT))
    print(f"[Client] Connected to {HOST}:{PORT}")
    print("[Client] Commands: date | time | datetime | quit")

    while True:
        request = input("[Client] Enter request: ").strip()
        if not request:
            continue

        client_sock.sendall(request.encode())
        response = client_sock.recv(1024).decode()
        print(f"[Client] Server response: {response}")

        if request.lower() == 'quit':
            break

    client_sock.close()
    print("[Client] Connection closed.")


if __name__ == '__main__':
    main()
