# Lab 15 – Communication Using PPP (Point-to-Point Protocol)

## Objective
Understand PPP, its sub-protocols, authentication methods, and configure PPP with CHAP/PAP in Cisco Packet Tracer.

---

## What is PPP?

PPP (Point-to-Point Protocol, RFC 1661) is an open-standard **Data Link Layer protocol** for serial WAN links. It replaced SLIP and is preferred over Cisco HDLC for multi-vendor environments.

PPP is used on:
- Serial leased lines
- DSL (PPPoE – PPP over Ethernet)
- Dial-up connections
- VPN tunnels (L2TP, PPTP)

---

## PPP Architecture – Sub-protocols

PPP is a **suite of three components**:

```
┌─────────────────────────────────────────────┐
│          Network Layer Protocols            │
│      IP, IPX, AppleTalk, etc.               │
└────────────────┬────────────────────────────┘
                 │
┌────────────────▼────────────────────────────┐
│        NCP (Network Control Protocol)       │
│  IPCP (for IP), IPXCP, etc.                 │
│  Negotiates Layer 3 protocol parameters     │
└────────────────┬────────────────────────────┘
                 │
┌────────────────▼────────────────────────────┐
│        LCP (Link Control Protocol)          │
│  Establishes, configures, tests the link    │
│  Authentication, compression, error detect  │
└────────────────┬────────────────────────────┘
                 │
┌────────────────▼────────────────────────────┐
│          Physical Layer (Serial)            │
└─────────────────────────────────────────────┘
```

---

## PPP Link Establishment Phases

1. **Dead** – No physical connection
2. **Establish** – LCP opens and negotiates link parameters
3. **Authenticate** – PAP or CHAP (optional)
4. **Network** – NCP negotiates Layer 3 (e.g., IPCP assigns IP addresses)
5. **Open** – Data can flow
6. **Terminate** – LCP closes the link

---

## PPP Authentication

### PAP (Password Authentication Protocol)
- **Two-way handshake**
- Credentials sent in **plaintext** — not secure
- Process:
  1. Peer sends username + password in clear text
  2. Authenticator accepts or rejects

### CHAP (Challenge Handshake Authentication Protocol) — Preferred
- **Three-way handshake**
- Password is **never sent** over the link
- Uses MD5 hash
- Process:
  1. Authenticator sends a random **Challenge**
  2. Peer computes `MD5(challenge + password)` and sends the hash
  3. Authenticator performs same computation and compares
  4. Accept or Reject

```
  RouterA                    RouterB
     |                          |
     |  ← Challenge (random) ←  |
     |  → Response (MD5 hash) → |
     |  ← Success / Failure  ←  |
```

---

## PPP Frame Structure

```
┌────────┬─────────┬─────────┬──────────┬──────────────┬────────┬────────┐
│  Flag  │ Address │ Control │ Protocol │    Data       │  FCS   │  Flag  │
│ 0x7E   │  0xFF   │  0x03   │ 2 bytes  │  variable     │ 2 bytes│ 0x7E   │
└────────┴─────────┴─────────┴──────────┴──────────────┴────────┴────────┘
```

| Protocol Field Value | Meaning |
|---|---|
| `0x0021` | IP datagram |
| `0xC021` | LCP |
| `0xC023` | PAP |
| `0xC223` | CHAP |
| `0x8021` | IPCP |

---

## Packet Tracer Configuration

### Topology
```
RouterA ──[Serial 0/0/0]────────[Serial 0/0/0]── RouterB
```

### Configure PPP with CHAP

#### Router A
```
RouterA(config)# username RouterB password SECRET123

RouterA(config)# interface serial 0/0/0
RouterA(config-if)# ip address 10.0.0.1 255.255.255.252
RouterA(config-if)# encapsulation ppp
RouterA(config-if)# ppp authentication chap
RouterA(config-if)# clock rate 64000
RouterA(config-if)# no shutdown
```

#### Router B
```
RouterB(config)# username RouterA password SECRET123

RouterB(config)# interface serial 0/0/0
RouterB(config-if)# ip address 10.0.0.2 255.255.255.252
RouterB(config-if)# encapsulation ppp
RouterB(config-if)# ppp authentication chap
RouterB(config-if)# no shutdown
```

> **Important:** The `username` on each router must match the **hostname of the other router**, and the passwords must be **identical** on both sides.

### Configure PPP with PAP (alternative)
```
RouterA(config)# username RouterB password SECRET123
RouterA(config-if)# encapsulation ppp
RouterA(config-if)# ppp authentication pap
RouterA(config-if)# ppp pap sent-username RouterA password SECRET123
```

### Verify
```
RouterA# show interfaces serial 0/0/0
```
Look for:
```
Serial0/0/0 is up, line protocol is up
  Encapsulation PPP, LCP Open
  Open: IPCP, CDPCP
```

```
RouterA# debug ppp authentication
RouterA# ping 10.0.0.2
```

---

## PPP vs HDLC Summary

| Feature | PPP | HDLC (Cisco) |
|---|---|---|
| Standard | Open (RFC 1661) | Cisco proprietary |
| Authentication | PAP / CHAP | None |
| Multi-protocol | Yes (NCP) | Limited |
| Compression | Yes | No |
| Error recovery | Yes (LCP magic number) | Basic FCS |
| Interoperability | All vendors | Cisco only |
| Overhead | Slightly more | Less |

---

## PPPoE (PPP over Ethernet)

Used by DSL ISPs. PPP frames are encapsulated inside Ethernet frames:
- **Discovery phase** – client finds the server (PADI, PADO, PADR, PADS)
- **Session phase** – normal PPP over the established session
- Allows ISP to authenticate subscribers (CHAP) on a shared Ethernet medium
