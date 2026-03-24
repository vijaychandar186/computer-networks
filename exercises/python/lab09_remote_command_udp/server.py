"""
Lab 09 – Remote Command Execution Server (UDP)

- Listens for commands sent by the client over UDP
- Executes each command in a subprocess shell
- Sends the command output back to the client
- 'quit' command shuts the server down

Security note: This is for educational/lab use only on trusted networks.
"""

import socket
import subprocess

HOST = '127.0.0.1'
PORT = 5006
BUFFER_SIZE = 65535   # max UDP payload size we allow


def run_command(cmd):
    """Execute a shell command and return its combined stdout+stderr output."""
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=10
        )
        output = result.stdout + result.stderr
        return output if output else "(no output)"
    except subprocess.TimeoutExpired:
        return "ERROR: Command timed out."
    except Exception as e:
        return f"ERROR: {e}"


def main():
    server_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server_sock.bind((HOST, PORT))
    print(f"[Remote Cmd Server] Listening on {HOST}:{PORT}")
    print("[Server] Waiting for commands...")

    while True:
        data, addr = server_sock.recvfrom(1024)
        command = data.decode().strip()
        print(f"[Server] Command from {addr}: {command}")

        if command.lower() == 'quit':
            server_sock.sendto(b"Server shutting down.", addr)
            print("[Server] Quit received. Shutting down.")
            break

        output = run_command(command)
        # Truncate if output exceeds UDP buffer
        encoded = output.encode()
        if len(encoded) > BUFFER_SIZE:
            encoded = encoded[:BUFFER_SIZE - 50] + b"\n...(output truncated)"

        server_sock.sendto(encoded, addr)

    server_sock.close()


if __name__ == '__main__':
    main()
