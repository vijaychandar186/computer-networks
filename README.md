# Computer Networks Lab

Lab exercises for the 18CSC302J Computer Networks course.
Implementations in both **Python** and **C++**, with an automated test suite.

---

## Repository Structure

```
computer-networks/
├── exercises/
│   ├── python/                   ← Python implementations
│   │   ├── lab01_socket_header_files/
│   │   ├── lab02_socket_basic_functions/
│   │   ├── lab03_tcp_client_server/
│   │   ├── lab04_udp_echo/
│   │   ├── lab05_concurrent_tcp_daytime/
│   │   ├── lab06_half_duplex_chat_tcp/
│   │   ├── lab07_full_duplex_chat_tcp/
│   │   ├── lab08_file_transfer/
│   │   ├── lab09_remote_command_udp/
│   │   ├── lab10_arp_udp/
│   │   ├── lab11_ipv6_addressing/
│   │   ├── lab12_nat/
│   │   ├── lab13_vpn/
│   │   ├── lab14_hdlc/
│   │   └── lab15_ppp/
│   └── cpp/                      ← C++ implementations (same labs)
│       ├── lab01_socket_header_files/
│       ├── ...
│       └── lab15_ppp/
└── tests/
    └── run_tests.py              ← Automated test suite (Python labs)
```

---

## Labs Overview

| # | Lab | Type | Files |
|---|-----|------|-------|
| 01 | Study of Socket Header Files | Study | `README.md` |
| 02 | Study of Basic Socket Functions | Study | `README.md` |
| 03 | Simple TCP/IP Client-Server | Code | `server.py / server.cpp`, `client.py / client.cpp` |
| 04 | UDP Echo Client-Server | Code | `server.py / server.cpp`, `client.py / client.cpp` |
| 05 | Concurrent TCP Day-Time Server | Code | `server.py / server.cpp`, `client.py / client.cpp` |
| 06 | Half Duplex Chat Using TCP | Code | `server.py / server.cpp`, `client.py / client.cpp` |
| 07 | Full Duplex Chat Using TCP | Code | `server.py / server.cpp`, `client.py / client.cpp` |
| 08 | File Transfer Protocol | Code | `server.py / server.cpp`, `client.py / client.cpp` |
| 09 | Remote Command Execution (UDP) | Code | `server.py / server.cpp`, `client.py / client.cpp` |
| 10 | ARP Simulation Using UDP | Code | `arp_simulation.py / arp_simulation.cpp` |
| 11 | IPv6 Addressing & Subnetting | Study | `README.md` |
| 12 | NAT Implementation | Study/Packet Tracer | `README.md` |
| 13 | VPN Implementation | Study/Packet Tracer | `README.md` |
| 14 | Communication Using HDLC | Study/Packet Tracer | `README.md` |
| 15 | Communication Using PPP | Study/Packet Tracer | `README.md` |

---

## Running the Python Labs

Each lab has a `server.py` and `client.py` (or a single script for lab 10).
Run the server in one terminal, then the client in another.

```bash
# Example: Lab 03 – Simple TCP
cd exercises/python/lab03_tcp_client_server
python3 server.py          # terminal 1
python3 client.py          # terminal 2

# Lab 10 – ARP Simulation
cd exercises/python/lab10_arp_udp
python3 arp_simulation.py server    # terminal 1
python3 arp_simulation.py query     # terminal 2
```

### Port assignments

| Lab | Protocol | Port |
|-----|----------|------|
| 03 | TCP | 5000 |
| 04 | UDP | 5001 |
| 05 | TCP | 5002 |
| 06 | TCP | 5003 |
| 07 | TCP | 5004 |
| 08 | TCP | 5005 |
| 09 | UDP | 5006 |
| 10 | UDP | 5007 |

---

## Running the C++ Labs

Each C++ lab is self-contained. Compile and run:

```bash
# Example: Lab 03
cd exercises/cpp/lab03_tcp_client_server
g++ -o server server.cpp && ./server       # terminal 1
g++ -o client client.cpp && ./client       # terminal 2

# Labs using threads (05, 07):
g++ -o server server.cpp -lpthread && ./server

# Lab 10 – ARP Simulation
cd exercises/cpp/lab10_arp_udp
g++ -o arp_simulation arp_simulation.cpp
./arp_simulation server    # terminal 1
./arp_simulation client    # terminal 2
```

---

## Running the Automated Tests

The test suite programmatically starts servers and clients, sends input,
and verifies outputs for all coding labs (03–10).

```bash
# Run all tests
python3 tests/run_tests.py

# Run a specific lab only
python3 tests/run_tests.py --lab 04
```

Tests check:
- Server starts and binds to the correct port
- Client successfully connects / sends messages
- Correct data echoed / returned
- File transfers produce the right output
- Remote commands return expected output
- ARP table queries, additions, and listings work correctly

---

## Prerequisites

- **Python 3.8+** — no external packages required (stdlib only)
- **C++17** — `g++` or `clang++`
- **Cisco Packet Tracer** — for labs 12–15 (NAT, VPN, HDLC, PPP)
