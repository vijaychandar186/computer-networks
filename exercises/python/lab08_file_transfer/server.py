"""
Lab 08 – File Transfer Protocol Server (TCP)

Supports two operations initiated by the client:
  UPLOAD <filename>  – client sends a file to the server
  DOWNLOAD <filename> – server sends a file to the client
  LIST               – server lists files in its directory
  QUIT               – close connection

Files are transferred in chunks to handle large files correctly.
"""

import socket
import os

HOST = '127.0.0.1'
PORT = 5005

# Directory where server stores/serves files
SERVER_DIR = os.path.join(os.path.dirname(__file__), 'server_files')
BUFFER_SIZE = 4096
SEPARATOR = "<SEP>"


def send_file(conn, filepath):
    """Send a file to the client."""
    filesize = os.path.getsize(filepath)
    filename = os.path.basename(filepath)
    # Send header: filename and size
    conn.sendall(f"OK{SEPARATOR}{filename}{SEPARATOR}{filesize}".encode())
    # Wait for client acknowledgement
    ack = conn.recv(16)
    if ack != b"READY":
        return

    sent = 0
    with open(filepath, 'rb') as f:
        while True:
            chunk = f.read(BUFFER_SIZE)
            if not chunk:
                break
            conn.sendall(chunk)
            sent += len(chunk)
    print(f"[Server] Sent '{filename}' ({sent} bytes)")


def recv_file(conn, filename):
    """Receive a file from the client."""
    # Client sends: filesize
    header = conn.recv(1024).decode()
    if not header.startswith("SIZE"):
        conn.sendall("ERROR".encode())
        return
    filesize = int(header.split(SEPARATOR)[1])
    conn.sendall(b"READY")

    filepath = os.path.join(SERVER_DIR, filename)
    received = 0
    with open(filepath, 'wb') as f:
        while received < filesize:
            chunk = conn.recv(min(BUFFER_SIZE, filesize - received))
            if not chunk:
                break
            f.write(chunk)
            received += len(chunk)
    print(f"[Server] Received '{filename}' ({received} bytes) -> {filepath}")
    conn.sendall(b"DONE")


def main():
    os.makedirs(SERVER_DIR, exist_ok=True)

    server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_sock.bind((HOST, PORT))
    server_sock.listen(1)
    print(f"[FTP Server] Listening on {HOST}:{PORT}")
    print(f"[FTP Server] Serving files from: {SERVER_DIR}")

    conn, addr = server_sock.accept()
    print(f"[Server] Client connected: {addr}")

    while True:
        try:
            command = conn.recv(1024).decode().strip()
        except ConnectionResetError:
            break
        if not command:
            break

        print(f"[Server] Command: {command}")
        parts = command.split(maxsplit=1)
        cmd = parts[0].upper()

        if cmd == 'QUIT':
            conn.sendall(b"BYE")
            break

        elif cmd == 'LIST':
            files = os.listdir(SERVER_DIR)
            listing = '\n'.join(files) if files else "(empty)"
            conn.sendall(listing.encode())

        elif cmd == 'DOWNLOAD':
            if len(parts) < 2:
                conn.sendall(b"ERROR: No filename specified")
                continue
            filename = parts[1]
            filepath = os.path.join(SERVER_DIR, filename)
            if not os.path.isfile(filepath):
                conn.sendall(f"ERROR{SEPARATOR}File not found".encode())
            else:
                send_file(conn, filepath)

        elif cmd == 'UPLOAD':
            if len(parts) < 2:
                conn.sendall(b"ERROR: No filename specified")
                continue
            filename = parts[1]
            conn.sendall(b"READY")
            recv_file(conn, filename)

        else:
            conn.sendall(b"ERROR: Unknown command")

    conn.close()
    server_sock.close()
    print("[Server] Closed.")


if __name__ == '__main__':
    main()
