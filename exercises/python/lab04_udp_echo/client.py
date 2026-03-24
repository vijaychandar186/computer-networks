"""
Lab 04 – UDP Echo Client
- Sends a message to the UDP echo server
- Receives and prints the echoed reply
- Type 'quit' to end the session
"""

import socket

HOST = '127.0.0.1'
PORT = 5001


def main():
    client_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    print(f"[UDP Echo Client] Ready. Sending to {HOST}:{PORT}")

    while True:
        message = input("[Client] Enter message: ")
        client_sock.sendto(message.encode(), (HOST, PORT))

        # Wait for echo
        data, addr = client_sock.recvfrom(1024)
        print(f"[Client] Echo received: {data.decode()}")

        if message.lower() == 'quit':
            break

    client_sock.close()
    print("[Client] Done.")


if __name__ == '__main__':
    main()
