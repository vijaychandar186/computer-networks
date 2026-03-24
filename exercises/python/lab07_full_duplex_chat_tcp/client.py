"""
Lab 07 – Full Duplex Chat Client (TCP)

Full duplex: BOTH sides can send and receive simultaneously.
Two threads:
  - recv_thread: continuously reads messages from server
  - send_thread: continuously reads user input and sends it

Type 'quit' to end the chat.
"""

import socket
import threading

HOST = '127.0.0.1'
PORT = 5004

stop_event = threading.Event()


def recv_thread(sock):
    """Continuously receive messages from the server."""
    sock.settimeout(1.0)   # wake up every second to check stop_event
    while not stop_event.is_set():
        try:
            data = sock.recv(1024)
            if not data:
                print("\n[Client] Server disconnected.")
                stop_event.set()
                break
            msg = data.decode()
            print(f"\n[Server]: {msg}")
            print("[Client] You: ", end='', flush=True)
            if msg.lower() == 'quit':
                print("\n[Client] Server ended the chat.")
                stop_event.set()
                break
        except socket.timeout:
            continue   # check stop_event again
        except OSError:
            break


def send_thread(sock):
    """Continuously read input and send to server."""
    while not stop_event.is_set():
        try:
            msg = input("[Client] You: ")
            if stop_event.is_set():
                break
            sock.sendall(msg.encode())
            if msg.lower() == 'quit':
                print("[Client] Ending chat.")
                stop_event.set()
                break
        except OSError:
            break


def main():
    client_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_sock.connect((HOST, PORT))
    print(f"[Full Duplex Client] Connected to {HOST}:{PORT}")
    print("[Client] Chat started. Type 'quit' to end.\n")

    t_recv = threading.Thread(target=recv_thread, args=(client_sock,), daemon=True)
    t_send = threading.Thread(target=send_thread, args=(client_sock,), daemon=True)

    t_recv.start()
    t_send.start()

    t_recv.join()
    t_send.join()

    client_sock.close()
    print("[Client] Closed.")


if __name__ == '__main__':
    main()
