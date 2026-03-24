# Lab 12 – Implementation of NAT (Network Address Translation)

## Objective
Understand NAT, its types, and configure it on a Cisco router using Packet Tracer.

---

## What is NAT?

NAT translates private (internal) IP addresses to a public (external) IP address before packets leave the network. This allows multiple devices on a private LAN to share a single public IP.

```
Private LAN                     Router (NAT)               Internet
192.168.1.10  ──┐                                          ┌── Web Server
192.168.1.11  ──┤──► [NAT] ──► 203.0.113.5 ──► Internet ──┤
192.168.1.12  ──┘                                          └── ...
```

---

## Key Terms

| Term | Meaning |
|---|---|
| Inside Local | Private IP of the internal host |
| Inside Global | Public IP representing the internal host (assigned by ISP) |
| Outside Local | IP of external host as seen from inside (usually same as Outside Global) |
| Outside Global | Actual IP of the external host |

---

## Types of NAT

### 1. Static NAT
- One-to-one mapping: one private IP ↔ one public IP
- Used for servers that need a fixed public address (e.g., web server)

```
192.168.1.10  ←→  203.0.113.10  (permanent, one-to-one)
```

### 2. Dynamic NAT
- Pool of public IPs mapped to private IPs dynamically
- When a session ends, the public IP returns to the pool

### 3. PAT (Port Address Translation) / NAT Overload
- **Most common** – many private IPs share ONE public IP
- Differentiates connections using **port numbers**
- Also called "IP masquerading"

```
192.168.1.10:1025 ──► 203.0.113.5:10001
192.168.1.11:1025 ──► 203.0.113.5:10002
192.168.1.12:3000 ──► 203.0.113.5:10003
```

---

## Cisco Packet Tracer Configuration

### Topology
```
PC0 (192.168.1.2) ──── Router ──── PC1 / Server (8.8.8.8)
                 inside   outside
```

### Step 1 – Configure Inside Interface
```
Router(config)# interface gigabitEthernet 0/0
Router(config-if)# ip address 192.168.1.1 255.255.255.0
Router(config-if)# ip nat inside
Router(config-if)# no shutdown
```

### Step 2 – Configure Outside Interface
```
Router(config)# interface gigabitEthernet 0/1
Router(config-if)# ip address 203.0.113.1 255.255.255.0
Router(config-if)# ip nat outside
Router(config-if)# no shutdown
```

### Step 3a – Static NAT
```
Router(config)# ip nat inside source static 192.168.1.2 203.0.113.10
```

### Step 3b – PAT (NAT Overload)
```
Router(config)# access-list 1 permit 192.168.1.0 0.0.0.255
Router(config)# ip nat inside source list 1 interface gigabitEthernet 0/1 overload
```

### Step 4 – Verify
```
Router# show ip nat translations
Router# show ip nat statistics
```

Expected output of `show ip nat translations`:
```
Pro  Inside global       Inside local        Outside local       Outside global
tcp  203.0.113.1:10001   192.168.1.2:1025    8.8.8.8:80          8.8.8.8:80
```

---

## Advantages of NAT
- Conserves public IP addresses
- Hides internal network topology (security through obscurity)
- Allows LAN redesign without affecting external addresses

## Disadvantages of NAT
- Breaks end-to-end connectivity (peer-to-peer complications)
- Increases latency (translation overhead)
- Complicates some protocols (FTP, SIP, IPsec)
- Not needed in IPv6 (sufficient address space)

---

## NAT Table Entry Lifecycle

1. Host sends packet → NAT creates entry mapping (private IP:port) ↔ (public IP:port)
2. Reply arrives → NAT looks up entry, translates back to private address
3. Entry times out after inactivity → removed from table
