# Lab 01 – Study of Necessary Header Files in Socket Programming

## Objective
Understand the standard header files required for socket programming in Linux/UNIX (C) and Python.

---

## C / C++ Header Files

### `<sys/socket.h>`
Core socket API. Provides:
- `socket()` – create a socket
- `bind()` – bind to address/port
- `listen()` – mark socket as passive
- `accept()` – accept incoming connection
- `connect()` – initiate connection
- `send()`, `recv()` – send/receive data
- `sendto()`, `recvfrom()` – for UDP (connectionless)
- `close()` – close socket
- Structures: `struct sockaddr`, `socklen_t`

### `<netinet/in.h>`
Internet address family. Provides:
- `struct sockaddr_in` – IPv4 socket address (sin_family, sin_port, sin_addr)
- `struct sockaddr_in6` – IPv6 socket address
- Constants: `IPPROTO_TCP`, `IPPROTO_UDP`
- `htons()`, `htonl()` – host-to-network byte order
- `ntohs()`, `ntohl()` – network-to-host byte order

### `<arpa/inet.h>`
IP address conversion. Provides:
- `inet_pton()` – text IP → binary (IPv4 and IPv6)
- `inet_ntop()` – binary → text IP
- `inet_addr()` – IPv4 string → 32-bit integer (legacy)

### `<netdb.h>`
Network database / hostname resolution. Provides:
- `getaddrinfo()` – protocol-independent address lookup
- `freeaddrinfo()` – free memory from getaddrinfo
- `gethostbyname()` – resolve hostname (legacy)
- `struct hostent`, `struct addrinfo`

### `<unistd.h>`
POSIX API. Provides:
- `read()`, `write()` – can be used on sockets
- `close()` – close file descriptors (including sockets)
- `fork()` – create child process (used in concurrent servers)

### `<sys/types.h>`
Type definitions used by socket functions:
- `pid_t`, `size_t`, `ssize_t`

### `<errno.h>`
Error codes for failed system calls:
- `errno` – global error variable
- `ECONNREFUSED`, `ETIMEDOUT`, `EADDRINUSE`, etc.

### `<pthread.h>`  *(for multi-threaded servers)*
POSIX threads. Provides:
- `pthread_create()`, `pthread_join()`

---

## Python Equivalents

Python's `socket` module wraps the POSIX socket API.

| C Header | Python Module |
|---|---|
| `<sys/socket.h>` | `import socket` |
| `<netinet/in.h>` | `import socket` (constants like `AF_INET`, `SOCK_STREAM`) |
| `<arpa/inet.h>` | `socket.inet_pton()`, `socket.inet_ntop()` |
| `<netdb.h>` | `socket.getaddrinfo()`, `socket.gethostbyname()` |
| `<pthread.h>` | `import threading` |
| `<unistd.h>` | `import os` |

### Key Python Socket Constants
```python
import socket

# Address families
socket.AF_INET    # IPv4
socket.AF_INET6   # IPv6
socket.AF_UNIX    # Unix domain sockets

# Socket types
socket.SOCK_STREAM   # TCP (connection-oriented, reliable)
socket.SOCK_DGRAM    # UDP (connectionless, unreliable)
socket.SOCK_RAW      # Raw sockets

# Protocols
socket.IPPROTO_TCP
socket.IPPROTO_UDP
```

---

## Socket Address Structures

### IPv4 (`sockaddr_in`)
```c
struct sockaddr_in {
    sa_family_t    sin_family;  // AF_INET
    in_port_t      sin_port;    // port in network byte order
    struct in_addr sin_addr;    // IPv4 address
};
```

### IPv6 (`sockaddr_in6`)
```c
struct sockaddr_in6 {
    sa_family_t     sin6_family;   // AF_INET6
    in_port_t       sin6_port;     // port in network byte order
    uint32_t        sin6_flowinfo; // flow information
    struct in6_addr sin6_addr;     // IPv6 address
    uint32_t        sin6_scope_id; // scope ID
};
```

---

## Summary Table

| Header | Purpose |
|---|---|
| `<sys/socket.h>` | Core socket functions and types |
| `<netinet/in.h>` | Internet address structures and byte-order functions |
| `<arpa/inet.h>` | IP address text/binary conversion |
| `<netdb.h>` | Hostname/service resolution |
| `<unistd.h>` | Low-level I/O and process control |
| `<sys/types.h>` | Primitive type definitions |
| `<errno.h>` | Error code definitions |
| `<pthread.h>` | Threading (for concurrent servers) |
