"""
Lab 07 – Full Duplex Chat Server (TCP)

Full duplex: BOTH sides can send and receive simultaneously.
Two threads run per connection:
  - recv_thread: continuously reads incoming messages
  - send_thread: continuously reads user input and sends it

Type 'quit' to end the chat from either side.
"""

import socket
import threading
import sys

HOST = '127.0.0.1'
PORT = 5004

stop_event = threading.Event()


def recv_thread(conn):
    """Continuously receive messages from the client."""
    conn.settimeout(1.0)   # wake up every second to check stop_event
    while not stop_event.is_set():
        try:
            data = conn.recv(1024)
            if not data:
                print("\n[Server] Client disconnected.")
                stop_event.set()
                break
            msg = data.decode()
            print(f"\n[Client]: {msg}")
            print("[Server] You: ", end='', flush=True)
            if msg.lower() == 'quit':
                print("\n[Server] Client ended the chat.")
                stop_event.set()
                break
        except socket.timeout:
            continue   # check stop_event again
        except OSError:
            break


def send_thread(conn):
    """Continuously read input and send to client."""
    while not stop_event.is_set():
        try:
            msg = input("[Server] You: ")
            if stop_event.is_set():
                break
            conn.sendall(msg.encode())
            if msg.lower() == 'quit':
                print("[Server] Ending chat.")
                stop_event.set()
                break
        except OSError:
            break


def main():
    server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_sock.bind((HOST, PORT))
    server_sock.listen(1)
    print(f"[Full Duplex Server] Listening on {HOST}:{PORT} ...")

    conn, addr = server_sock.accept()
    print(f"[Server] Client connected: {addr}")
    print("[Server] Chat started. Type 'quit' to end.\n")

    t_recv = threading.Thread(target=recv_thread, args=(conn,), daemon=True)
    t_send = threading.Thread(target=send_thread, args=(conn,), daemon=True)

    t_recv.start()
    t_send.start()

    t_recv.join()
    t_send.join()

    conn.close()
    server_sock.close()
    print("[Server] Closed.")


if __name__ == '__main__':
    main()
