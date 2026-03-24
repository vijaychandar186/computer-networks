"""
Lab 08 – File Transfer Protocol Client (TCP)

Commands:
  list                  – list files on the server
  download <filename>   – download a file from the server
  upload <filename>     – upload a local file to the server
  quit                  – close connection

Files are transferred in chunks to handle large files correctly.
"""

import socket
import os

HOST = '127.0.0.1'
PORT = 5005

# Directory where client stores downloaded files / uploads from
CLIENT_DIR = os.path.join(os.path.dirname(__file__), 'client_files')
BUFFER_SIZE = 4096
SEPARATOR = "<SEP>"


def upload_file(sock, filepath):
    """Send a local file to the server."""
    filename = os.path.basename(filepath)
    filesize = os.path.getsize(filepath)

    # Send UPLOAD command and wait for server READY
    sock.sendall(f"UPLOAD {filename}".encode())
    ack = sock.recv(16)
    if ack != b"READY":
        print(f"[Client] Server not ready: {ack.decode()}")
        return

    # Send size header
    sock.sendall(f"SIZE{SEPARATOR}{filesize}".encode())
    server_ack = sock.recv(16)
    if server_ack != b"READY":
        print(f"[Client] Server error: {server_ack.decode()}")
        return

    sent = 0
    with open(filepath, 'rb') as f:
        while True:
            chunk = f.read(BUFFER_SIZE)
            if not chunk:
                break
            sock.sendall(chunk)
            sent += len(chunk)

    # Wait for server confirmation
    result = sock.recv(16)
    print(f"[Client] Upload done. Server: {result.decode()} ({sent} bytes sent)")


def download_file(sock, filename):
    """Download a file from the server."""
    sock.sendall(f"DOWNLOAD {filename}".encode())
    header = sock.recv(1024).decode()

    if header.startswith("ERROR"):
        print(f"[Client] {header}")
        return

    parts = header.split(SEPARATOR)
    # parts: ["OK", filename, filesize]
    remote_name = parts[1]
    filesize = int(parts[2])

    # Tell server we're ready
    sock.sendall(b"READY")

    os.makedirs(CLIENT_DIR, exist_ok=True)
    savepath = os.path.join(CLIENT_DIR, remote_name)
    received = 0
    with open(savepath, 'wb') as f:
        while received < filesize:
            chunk = sock.recv(min(BUFFER_SIZE, filesize - received))
            if not chunk:
                break
            f.write(chunk)
            received += len(chunk)
    print(f"[Client] Downloaded '{remote_name}' ({received} bytes) -> {savepath}")


def main():
    os.makedirs(CLIENT_DIR, exist_ok=True)

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((HOST, PORT))
    print(f"[FTP Client] Connected to {HOST}:{PORT}")
    print("Commands: list | download <file> | upload <file> | quit\n")

    while True:
        command = input("[Client] > ").strip()
        if not command:
            continue

        parts = command.split(maxsplit=1)
        cmd = parts[0].lower()

        if cmd == 'quit':
            sock.sendall(b"QUIT")
            resp = sock.recv(16)
            print(f"[Client] Server: {resp.decode()}")
            break

        elif cmd == 'list':
            sock.sendall(b"LIST")
            data = sock.recv(4096).decode()
            print("[Client] Files on server:")
            print(data)

        elif cmd == 'download':
            if len(parts) < 2:
                print("[Client] Usage: download <filename>")
                continue
            download_file(sock, parts[1])

        elif cmd == 'upload':
            if len(parts) < 2:
                print("[Client] Usage: upload <filepath>")
                continue
            filepath = parts[1]
            if not os.path.isfile(filepath):
                print(f"[Client] File not found: {filepath}")
                continue
            upload_file(sock, filepath)

        else:
            print("[Client] Unknown command. Use: list | download | upload | quit")

    sock.close()
    print("[Client] Disconnected.")


if __name__ == '__main__':
    main()
