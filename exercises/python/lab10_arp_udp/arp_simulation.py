"""
Lab 10 – ARP Implementation Using UDP (Simulation)

ARP (Address Resolution Protocol) resolves an IP address to a MAC address.

Real ARP works at Layer 2 using broadcast frames.
This simulation models the same logic using UDP sockets:
  - A central ARP server holds the IP→MAC table
  - Nodes query the server with an IP address
  - The server replies with the corresponding MAC address
  - If unknown, the server replies with "NOT FOUND" (like an ARP miss)

Run: python arp_simulation.py server   (start ARP server)
     python arp_simulation.py query     (query the ARP table)
     python arp_simulation.py add       (add a new IP→MAC mapping)
"""

import socket
import sys

HOST = '127.0.0.1'
PORT = 5007

# -------------------------
# Protocol tokens
# -------------------------
CMD_QUERY  = "ARP_REQUEST"
CMD_ADD    = "ARP_ADD"
CMD_LIST   = "ARP_LIST"
CMD_QUIT   = "ARP_QUIT"
SEP        = "|"


# =========================================================
# ARP Server
# =========================================================

def run_server():
    """
    ARP server: maintains an IP → MAC table.
    Responds to ARP requests over UDP.
    """
    # Pre-populated ARP cache (simulating known hosts on the network)
    arp_table = {
        "192.168.1.1":  "AA:BB:CC:DD:EE:01",
        "192.168.1.2":  "AA:BB:CC:DD:EE:02",
        "192.168.1.3":  "AA:BB:CC:DD:EE:03",
        "10.0.0.1":     "11:22:33:44:55:01",
        "10.0.0.2":     "11:22:33:44:55:02",
    }

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((HOST, PORT))
    print(f"[ARP Server] Running on {HOST}:{PORT}")
    print(f"[ARP Server] ARP table has {len(arp_table)} entries.\n")

    while True:
        data, addr = sock.recvfrom(1024)
        message = data.decode().strip()
        print(f"[ARP Server] Request from {addr}: {message}")

        parts = message.split(SEP)
        cmd = parts[0]

        if cmd == CMD_QUERY:
            # parts: [CMD_QUERY, ip_address]
            if len(parts) < 2:
                sock.sendto(b"ERROR: Malformed request", addr)
                continue
            target_ip = parts[1]
            mac = arp_table.get(target_ip)
            if mac:
                response = f"ARP_REPLY{SEP}{target_ip}{SEP}{mac}"
                print(f"[ARP Server] {target_ip} -> {mac}")
            else:
                response = f"ARP_NOT_FOUND{SEP}{target_ip}"
                print(f"[ARP Server] {target_ip} -> NOT FOUND")
            sock.sendto(response.encode(), addr)

        elif cmd == CMD_ADD:
            # parts: [CMD_ADD, ip_address, mac_address]
            if len(parts) < 3:
                sock.sendto(b"ERROR: Usage: ARP_ADD|<ip>|<mac>", addr)
                continue
            ip, mac = parts[1], parts[2]
            arp_table[ip] = mac
            response = f"ARP_ADDED{SEP}{ip}{SEP}{mac}"
            sock.sendto(response.encode(), addr)
            print(f"[ARP Server] Added: {ip} -> {mac}")

        elif cmd == CMD_LIST:
            if arp_table:
                lines = [f"{ip:<18} {mac}" for ip, mac in arp_table.items()]
                response = "ARP_TABLE\n" + "\n".join(lines)
            else:
                response = "ARP_TABLE\n(empty)"
            sock.sendto(response.encode(), addr)

        elif cmd == CMD_QUIT:
            sock.sendto(b"ARP_SERVER_CLOSING", addr)
            print("[ARP Server] Quit received. Shutting down.")
            break

        else:
            sock.sendto(b"ERROR: Unknown command", addr)

    sock.close()


# =========================================================
# ARP Client / Node
# =========================================================

def run_client():
    """
    Interactive ARP client.
    Simulates a host querying the ARP server to resolve IP addresses.
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(5)

    print(f"[ARP Client] Connected to ARP server at {HOST}:{PORT}")
    print("Commands:")
    print("  query <ip>         – resolve IP to MAC address")
    print("  add <ip> <mac>     – add entry to ARP table")
    print("  list               – show the full ARP table")
    print("  quit               – exit\n")

    while True:
        user_input = input("[ARP] > ").strip()
        if not user_input:
            continue

        parts = user_input.split()
        cmd = parts[0].lower()

        if cmd == 'query':
            if len(parts) < 2:
                print("Usage: query <ip>")
                continue
            target_ip = parts[1]
            message = f"{CMD_QUERY}{SEP}{target_ip}"
            sock.sendto(message.encode(), (HOST, PORT))
            try:
                data, _ = sock.recvfrom(1024)
                response = data.decode()
                fields = response.split(SEP)
                if fields[0] == "ARP_REPLY":
                    print(f"  {fields[1]}  ->  {fields[2]}  (resolved)")
                elif fields[0] == "ARP_NOT_FOUND":
                    print(f"  {fields[1]}  ->  ??? (not in ARP table)")
                else:
                    print(f"  {response}")
            except socket.timeout:
                print("  Timeout: no response from ARP server.")

        elif cmd == 'add':
            if len(parts) < 3:
                print("Usage: add <ip> <mac>")
                continue
            ip, mac = parts[1], parts[2]
            message = f"{CMD_ADD}{SEP}{ip}{SEP}{mac}"
            sock.sendto(message.encode(), (HOST, PORT))
            try:
                data, _ = sock.recvfrom(1024)
                print(f"  {data.decode()}")
            except socket.timeout:
                print("  Timeout.")

        elif cmd == 'list':
            sock.sendto(CMD_LIST.encode(), (HOST, PORT))
            try:
                data, _ = sock.recvfrom(4096)
                print(data.decode())
            except socket.timeout:
                print("  Timeout.")

        elif cmd == 'quit':
            sock.sendto(CMD_QUIT.encode(), (HOST, PORT))
            try:
                data, _ = sock.recvfrom(1024)
                print(data.decode())
            except socket.timeout:
                pass
            break

        else:
            print("Unknown command. Use: query | add | list | quit")

    sock.close()
    print("[ARP Client] Done.")


# =========================================================
# Entry point
# =========================================================

def main():
    if len(sys.argv) < 2:
        print("Usage: python arp_simulation.py <server|query|add|list>")
        print("  server  – start the ARP server")
        print("  query   – start interactive ARP client")
        sys.exit(1)

    mode = sys.argv[1].lower()
    if mode == 'server':
        run_server()
    elif mode in ('query', 'client', 'add', 'list'):
        run_client()
    else:
        print(f"Unknown mode: {mode}")
        sys.exit(1)


if __name__ == '__main__':
    main()
