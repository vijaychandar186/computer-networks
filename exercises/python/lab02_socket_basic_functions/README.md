# Lab 02 – Study of Basic Functions of Socket Programming

## Objective
Understand the fundamental socket API functions, their signatures, parameters, return values, and usage.

---

## Socket Lifecycle

```
SERVER                          CLIENT
  |                               |
socket()                        socket()
  |                               |
bind()                            |
  |                               |
listen()                          |
  |                               |
accept() <----- connect() --------+
  |                               |
recv() <-------- send() ----------+
  |                               |
send() ----------> recv() --------+
  |                               |
close()                         close()
```

---

## Core Functions

### 1. `socket()` – Create a Socket

```python
# Python
s = socket.socket(family, type, proto=0)

# C
int sockfd = socket(int domain, int type, int protocol);
```

| Parameter | Values | Description |
|---|---|---|
| `family` / `domain` | `AF_INET`, `AF_INET6`, `AF_UNIX` | Address family |
| `type` | `SOCK_STREAM`, `SOCK_DGRAM`, `SOCK_RAW` | Socket type |
| `protocol` | `0` (auto), `IPPROTO_TCP`, `IPPROTO_UDP` | Protocol |

- Returns: socket object (Python) / file descriptor (C), or error
- `SOCK_STREAM` → TCP (reliable, ordered, connection-based)
- `SOCK_DGRAM` → UDP (unreliable, connectionless, fast)

---

### 2. `bind()` – Bind to Address and Port

```python
# Python
s.bind((host, port))

# C
int bind(int sockfd, const struct sockaddr *addr, socklen_t addrlen);
```

- Associates socket with a local IP address and port number
- Server must bind before listening
- Use `host = ""` or `"0.0.0.0"` to bind to all interfaces
- Use `port = 0` to let OS assign an available port

---

### 3. `listen()` – Mark Socket as Passive (TCP only)

```python
# Python
s.listen(backlog)

# C
int listen(int sockfd, int backlog);
```

- `backlog`: maximum number of pending connections in the queue
- Typically set to `5` or `socket.SOMAXCONN`
- Converts socket from active to passive (server) state

---

### 4. `accept()` – Accept Incoming Connection (TCP only)

```python
# Python
conn, addr = s.accept()

# C
int newfd = accept(int sockfd, struct sockaddr *addr, socklen_t *addrlen);
```

- Blocks until a client connects
- Returns a **new socket** for the connection and the client's address
- Original socket continues to listen for new connections
- `conn` is used for all send/recv with that specific client

---

### 5. `connect()` – Initiate Connection (TCP) / Set Default Peer (UDP)

```python
# Python
s.connect((host, port))

# C
int connect(int sockfd, const struct sockaddr *addr, socklen_t addrlen);
```

- TCP: performs 3-way handshake with server
- UDP: sets default destination (no handshake); enables use of `send()`/`recv()`

---

### 6. `send()` / `sendall()` – Send Data (TCP)

```python
# Python
bytes_sent = s.send(data)      # may send partial data
s.sendall(data)                 # guarantees all data is sent

# C
ssize_t send(int sockfd, const void *buf, size_t len, int flags);
```

- `data` must be `bytes` type in Python
- `sendall()` loops internally until all bytes are sent
- Returns number of bytes actually sent (for `send()`)

---

### 7. `recv()` – Receive Data (TCP)

```python
# Python
data = s.recv(buffer_size)

# C
ssize_t recv(int sockfd, void *buf, size_t len, int flags);
```

- Blocks until data is available or connection is closed
- `buffer_size`: max bytes to receive at once (typically 1024 or 4096)
- Returns `b""` (empty bytes) when connection is closed by peer

---

### 8. `sendto()` – Send Data (UDP)

```python
# Python
s.sendto(data, (host, port))

# C
ssize_t sendto(int sockfd, const void *buf, size_t len, int flags,
               const struct sockaddr *dest_addr, socklen_t addrlen);
```

- Used with `SOCK_DGRAM` (UDP)
- Each call sends one independent datagram
- Destination address specified per call (no prior connection needed)

---

### 9. `recvfrom()` – Receive Data with Sender Address (UDP)

```python
# Python
data, addr = s.recvfrom(buffer_size)

# C
ssize_t recvfrom(int sockfd, void *buf, size_t len, int flags,
                 struct sockaddr *src_addr, socklen_t *addrlen);
```

- Returns both data and sender's `(ip, port)` address
- Essential for UDP servers to know where to send replies

---

### 10. `close()` – Close the Socket

```python
# Python
s.close()

# C
int close(int sockfd);
```

- Releases socket resources
- For TCP: sends FIN to peer (graceful termination)
- Should always be called after communication ends

---

### 11. `setsockopt()` – Set Socket Options

```python
# Python – reuse address (avoids "Address already in use" error)
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

# C
int setsockopt(int sockfd, int level, int optname,
               const void *optval, socklen_t optlen);
```

Common options:
| Option | Purpose |
|---|---|
| `SO_REUSEADDR` | Reuse local address (useful after restart) |
| `SO_KEEPALIVE` | Enable TCP keep-alive |
| `SO_RCVBUF` | Set receive buffer size |
| `SO_SNDBUF` | Set send buffer size |
| `SO_TIMEOUT` | Set timeout |

---

### 12. `gethostname()` / `gethostbyname()` – Name Resolution

```python
# Python
hostname = socket.gethostname()           # local machine's hostname
ip = socket.gethostbyname(hostname)       # hostname → IP
info = socket.getaddrinfo(host, port)     # protocol-independent lookup
```

---

## Byte Order Functions

Network byte order is **big-endian**. Host may be little-endian.

```python
import socket
import struct

# Python socket module handles this automatically for most calls
# But for raw/manual packing:
struct.pack('!H', port)    # pack port as network byte order unsigned short
struct.unpack('!H', data)  # unpack

# C equivalents:
# htons() – host to network short (16-bit)
# htonl() – host to network long  (32-bit)
# ntohs() – network to host short
# ntohl() – network to host long
```

---

## TCP vs UDP Comparison

| Feature | TCP (`SOCK_STREAM`) | UDP (`SOCK_DGRAM`) |
|---|---|---|
| Connection | Required (3-way handshake) | Not required |
| Reliability | Guaranteed delivery | No guarantee |
| Ordering | In-order delivery | No ordering |
| Error checking | Yes (retransmission) | Checksum only |
| Speed | Slower | Faster |
| Use case | HTTP, FTP, SSH | DNS, video stream, VoIP |
| Functions used | `connect`, `accept`, `send`, `recv` | `sendto`, `recvfrom` |

---

## Quick Reference – Python Socket Template

### TCP Server
```python
import socket
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(('', 9999))
s.listen(5)
conn, addr = s.accept()
data = conn.recv(1024)
conn.sendall(b'Hello')
conn.close()
s.close()
```

### TCP Client
```python
import socket
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.connect(('127.0.0.1', 9999))
s.sendall(b'Hello')
data = s.recv(1024)
s.close()
```

### UDP Server
```python
import socket
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.bind(('', 9999))
data, addr = s.recvfrom(1024)
s.sendto(data, addr)   # echo back
s.close()
```

### UDP Client
```python
import socket
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.sendto(b'Hello', ('127.0.0.1', 9999))
data, addr = s.recvfrom(1024)
s.close()
```
