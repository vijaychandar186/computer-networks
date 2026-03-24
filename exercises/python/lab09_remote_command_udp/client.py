"""
Lab 09 – Remote Command Execution Client (UDP)

- Sends shell commands to the remote server over UDP
- Prints the output returned by the server
- Type 'quit' to shut the server down and exit

Usage: Run server.py first, then run this client.
"""

import socket

HOST = '127.0.0.1'
PORT = 5006
BUFFER_SIZE = 65535


def main():
    client_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    # Set a timeout so recvfrom doesn't block forever
    client_sock.settimeout(15)

    print(f"[Remote Cmd Client] Connected to {HOST}:{PORT}")
    print("[Client] Type a shell command to execute on the server. 'quit' to exit.\n")

    while True:
        command = input("[Client] Command: ").strip()
        if not command:
            continue

        client_sock.sendto(command.encode(), (HOST, PORT))

        try:
            data, _ = client_sock.recvfrom(BUFFER_SIZE)
            print("[Server Output]:")
            print(data.decode())
            print("-" * 40)
        except socket.timeout:
            print("[Client] No response from server (timeout).")

        if command.lower() == 'quit':
            break

    client_sock.close()
    print("[Client] Done.")


if __name__ == '__main__':
    main()
