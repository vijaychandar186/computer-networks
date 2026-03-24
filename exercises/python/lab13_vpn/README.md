# Lab 13 – Implementation of VPN (Virtual Private Network)

## Objective
Understand VPN concepts, tunneling, and configure a site-to-site VPN using Cisco Packet Tracer.

---

## What is a VPN?

A VPN creates an **encrypted, private tunnel** over a public network (like the Internet), allowing remote users or branch offices to securely communicate as if they were on the same private network.

```
Branch Office                  Internet                  HQ
192.168.2.0/24 ──► [Router A] ════════════ [Router B] ──► 192.168.1.0/24
                    (encrypted tunnel)
```

---

## Types of VPN

| Type | Use Case |
|---|---|
| **Site-to-Site VPN** | Connect two office networks permanently over the internet |
| **Remote Access VPN** | Individual user connects to corporate network (e.g. OpenVPN, Cisco AnyConnect) |
| **SSL/TLS VPN** | Browser-based, no client software needed |
| **MPLS VPN** | Carrier-grade, managed by ISP |

---

## Core VPN Protocols

### IPsec (Internet Protocol Security)
- Operates at **Layer 3** (Network layer)
- Two modes:
  - **Transport mode**: encrypts only the payload
  - **Tunnel mode**: encrypts the entire original IP packet (wraps it in a new IP header)
- Components:
  - **AH (Authentication Header)**: integrity and authentication, no encryption
  - **ESP (Encapsulating Security Payload)**: encryption + integrity
- Key exchange: **IKE (Internet Key Exchange)** — IKEv1 or IKEv2

### GRE (Generic Routing Encapsulation)
- Tunnels packets of one protocol inside another
- No encryption by itself; combined with IPsec for security

### SSL/TLS VPN
- Uses HTTPS port (443) — passes through most firewalls
- OpenVPN uses SSL/TLS

---

## IPsec VPN – Two Phases

### Phase 1 – IKE SA (Management Tunnel)
Establishes a secure channel for key exchange.
Parameters to match on both routers:
- Encryption algorithm (e.g., AES-128)
- Hash algorithm (e.g., SHA-1)
- Diffie-Hellman group (e.g., Group 2)
- Authentication method (pre-shared key or certificates)
- Lifetime (default: 86400 seconds)

### Phase 2 – IPsec SA (Data Tunnel)
Establishes the actual data tunnel.
Parameters:
- Encryption (e.g., AES-256)
- Hash (e.g., SHA-256)
- Transform set
- Lifetime (default: 3600 seconds)

---

## Cisco Packet Tracer – Site-to-Site IPsec VPN

### Topology
```
PC-A (192.168.1.2) ── RouterA (10.0.0.1) ──Internet── (10.0.0.2) RouterB ── PC-B (192.168.2.2)
```

### Router A Configuration

```
! Step 1 – IKE Phase 1 Policy
RouterA(config)# crypto isakmp policy 10
RouterA(config-isakmp)# encryption aes
RouterA(config-isakmp)# hash sha
RouterA(config-isakmp)# authentication pre-share
RouterA(config-isakmp)# group 2
RouterA(config-isakmp)# lifetime 86400

! Step 2 – Pre-shared Key
RouterA(config)# crypto isakmp key VPN_SECRET address 10.0.0.2

! Step 3 – IPsec Transform Set (Phase 2)
RouterA(config)# crypto ipsec transform-set MY_SET esp-aes esp-sha-hmac

! Step 4 – Crypto ACL (interesting traffic)
RouterA(config)# access-list 100 permit ip 192.168.1.0 0.0.0.255 192.168.2.0 0.0.0.255

! Step 5 – Crypto Map
RouterA(config)# crypto map MY_MAP 10 ipsec-isakmp
RouterA(config-crypto-map)# set peer 10.0.0.2
RouterA(config-crypto-map)# set transform-set MY_SET
RouterA(config-crypto-map)# match address 100

! Step 6 – Apply to outside interface
RouterA(config)# interface serial 0/0/0
RouterA(config-if)# crypto map MY_MAP
```

Apply the **mirror configuration** on Router B (swapping IPs).

### Verify
```
RouterA# show crypto isakmp sa
RouterA# show crypto ipsec sa
RouterA# ping 192.168.2.2 source 192.168.1.2
```

Expected:
```
dst             src             state     conn-id  slot  status
10.0.0.2        10.0.0.1        QM_IDLE        1     0  ACTIVE
```

---

## How VPN Tunneling Works (Packet Flow)

1. PC-A sends packet to PC-B (192.168.1.2 → 192.168.2.2)
2. RouterA matches the packet against the crypto ACL
3. RouterA **encrypts** the packet and adds a new IP header (10.0.0.1 → 10.0.0.2)
4. Encrypted packet traverses the Internet
5. RouterB **decrypts** the packet, recovers original (192.168.1.2 → 192.168.2.2)
6. RouterB forwards to PC-B

---

## Key Differences: VPN vs NAT

| Feature | NAT | VPN |
|---|---|---|
| Purpose | IP address translation | Secure private tunnel |
| Encryption | None | Yes (IPsec, TLS) |
| Visibility | Hides internal IPs | Hides all traffic content |
| Layer | Layer 3/4 | Layer 3 (IPsec) or Layer 4 (TLS) |
