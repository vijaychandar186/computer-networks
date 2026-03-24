# Lab 11 – Study of IPv6 Addressing & Subnetting

## Objective
Understand the IPv6 addressing scheme, address types, notation, and subnetting.

---

## Why IPv6?

IPv4 uses 32-bit addresses → ~4.3 billion addresses (exhausted).
IPv6 uses 128-bit addresses → 3.4 × 10³⁸ addresses.

---

## IPv6 Address Format

- 128 bits, written as **8 groups of 4 hex digits** separated by colons.

```
2001:0db8:85a3:0000:0000:8a2e:0370:7334
```

### Simplification Rules

1. **Leading zeros** in each group can be omitted:
   `0db8` → `db8`,   `0000` → `0`

2. **One run of consecutive all-zero groups** can be replaced with `::` (only once):
   `2001:db8:85a3:0:0:8a2e:370:7334`
   → `2001:db8:85a3::8a2e:370:7334`

Examples:
```
Full:       fe80:0000:0000:0000:0202:b3ff:fe1e:8329
Compressed: fe80::202:b3ff:fe1e:8329

Full:       0000:0000:0000:0000:0000:0000:0000:0001
Compressed: ::1   (loopback)

All zeros:  0000:0000:0000:0000:0000:0000:0000:0000
Compressed: ::    (unspecified address)
```

---

## IPv6 Address Types

| Type | Prefix | Description |
|---|---|---|
| Unicast – Global | `2000::/3` | Globally routable (like IPv4 public IPs) |
| Unicast – Link-Local | `fe80::/10` | Valid only on the local link (auto-configured) |
| Unicast – Loopback | `::1/128` | Loopback (equivalent to 127.0.0.1) |
| Unicast – Unspecified | `::/128` | "Any" address (not routable) |
| Multicast | `ff00::/8` | One-to-many delivery |
| Anycast | (global unicast range) | Sent to nearest of multiple interfaces |

> **Note:** IPv6 has **no broadcast**. Broadcast is replaced by multicast.

### Special Multicast Addresses
| Address | Scope |
|---|---|
| `ff02::1` | All nodes on the link |
| `ff02::2` | All routers on the link |
| `ff02::5` | OSPF routers |

---

## Subnetting in IPv6

IPv6 uses **prefix notation** (CIDR), same as IPv4.

`2001:db8::/32`  means the first 32 bits are the network prefix.

### Standard Allocation Sizes
| Prefix | Usage |
|---|---|
| `/32` | ISP allocation |
| `/48` | Organization (site) |
| `/64` | Single subnet (standard) |
| `/128` | Single host |

### A `/64` subnet is standard for a LAN
- First 64 bits = Network Prefix
- Last 64 bits = Interface Identifier (often auto-configured via EUI-64 or SLAAC)

### Example: Subnetting a /48 into /64s

Given: `2001:db8:abcd::/48`
- Subnet bits available: 64 − 48 = **16 bits** → up to **65536 subnets**

| Subnet | Address Range |
|---|---|
| Subnet 0 | `2001:db8:abcd:0000::/64` |
| Subnet 1 | `2001:db8:abcd:0001::/64` |
| Subnet 2 | `2001:db8:abcd:0002::/64` |
| ... | ... |
| Subnet 65535 | `2001:db8:abcd:ffff::/64` |

---

## EUI-64 Interface Identifier

IPv6 can auto-generate the Interface ID (last 64 bits) from a 48-bit MAC address:

1. Split MAC in half: `AA:BB:CC` | `DD:EE:FF`
2. Insert `FF:FE` in the middle: `AA:BB:CC:FF:FE:DD:EE:FF`
3. Flip bit 7 (Universal/Local bit) of the first byte:
   - `AA` = `10101010` → flip bit 7 → `10101000` = `A8`
4. Result: `A8BB:CCFF:FEDD:EEFF`

Example:
- MAC: `00:1A:2B:3C:4D:5E`
- EUI-64: `021A:2BFF:FE3C:4D5E`
- Link-local: `fe80::021A:2BFF:FE3C:4D5E`

---

## SLAAC – Stateless Address Autoconfiguration

IPv6 hosts can self-configure without DHCP:
1. Generate link-local address (`fe80::/10` + EUI-64)
2. Perform **Duplicate Address Detection (DAD)**
3. Router sends Router Advertisement (RA) with the network prefix
4. Host combines prefix + Interface ID → global unicast address

---

## Packet Tracer Steps

1. Open Cisco Packet Tracer
2. Add 2 PCs and a Router
3. Configure Router interface:
   ```
   Router(config)# interface gigabitEthernet 0/0
   Router(config-if)# ipv6 address 2001:db8:1::1/64
   Router(config-if)# ipv6 enable
   Router(config-if)# no shutdown
   ```
4. Configure PC IPv6 (Auto or static: `2001:db8:1::2/64`, Gateway: `2001:db8:1::1`)
5. Enable IPv6 routing:
   ```
   Router(config)# ipv6 unicast-routing
   ```
6. Test with `ping 2001:db8:1::2` from router

---

## Python: Working with IPv6

```python
import socket
import ipaddress

# Create IPv6 address object
addr = ipaddress.IPv6Address("2001:db8::1")
net  = ipaddress.IPv6Network("2001:db8::/32")

print(addr.compressed)      # 2001:db8::1
print(addr.exploded)        # 2001:0db8:0000:0000:0000:0000:0000:0001
print(net.num_addresses)    # number of addresses in the network

# TCP server on IPv6
server = socket.socket(socket.AF_INET6, socket.SOCK_STREAM)
server.bind(("::1", 9999, 0, 0))   # loopback IPv6
server.listen(5)
```
