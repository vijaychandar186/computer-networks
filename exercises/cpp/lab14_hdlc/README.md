# Lab 14 – Communication Using HDLC (High-Level Data Link Control)

## Objective
Understand HDLC framing, its use in serial WAN links, and configure it in Cisco Packet Tracer.

---

## What is HDLC?

HDLC is a **bit-oriented, synchronous Data Link Layer (Layer 2) protocol** used primarily on **serial WAN links** (point-to-point connections between routers).

- Standardized by ISO (ISO 3309)
- Cisco uses a **proprietary extension** of HDLC (adds a Type field for multi-protocol support)
- Default encapsulation on Cisco serial interfaces

---

## HDLC Frame Structure

```
┌────────┬─────────┬─────────┬───────────────┬────────┬────────┐
│  Flag  │ Address │ Control │     Data       │  FCS   │  Flag  │
│ 1 byte │ 1 byte  │ 1 byte  │  variable      │ 2 bytes│ 1 byte │
└────────┴─────────┴─────────┴───────────────┴────────┴────────┘
```

| Field | Value / Description |
|---|---|
| **Flag** | `01111110` (0x7E) — marks start and end of frame |
| **Address** | Destination address (often `0xFF` for broadcast on point-to-point) |
| **Control** | Frame type: I-frame (data), S-frame (supervisory), U-frame (unnumbered) |
| **Data** | Payload (variable length) |
| **FCS** | Frame Check Sequence — CRC-16 or CRC-32 for error detection |

### Bit Stuffing
To prevent the flag pattern `01111110` from appearing in the data:
- After 5 consecutive `1` bits, a `0` is inserted (stuffed) by the sender
- Receiver removes the stuffed `0` after every 5 consecutive `1` bits

---

## HDLC Frame Types

| Type | Name | Purpose |
|---|---|---|
| **I-frame** | Information | Carries user data; uses sequence numbers for flow control |
| **S-frame** | Supervisory | Acknowledgement (RR, RNR, REJ) — no data |
| **U-frame** | Unnumbered | Connection control (SABM, DISC, UA, DM) |

### S-frame Subtypes
| Code | Name | Meaning |
|---|---|---|
| RR | Receive Ready | ACK, ready to receive more |
| RNR | Receive Not Ready | ACK but busy (stop sending) |
| REJ | Reject | Negative ACK, go-back-N retransmit |
| SREJ | Selective Reject | Selective retransmit |

---

## HDLC Modes of Operation

| Mode | Description |
|---|---|
| **NRM** (Normal Response Mode) | Primary station controls; secondary only responds when polled |
| **ARM** (Asynchronous Response Mode) | Secondary can initiate without being polled |
| **ABM** (Asynchronous Balanced Mode) | Both stations are equal; used by PPP/LAPB |

---

## Cisco HDLC vs Standard HDLC

Cisco's HDLC adds a proprietary **2-byte Type field** after the Address field to identify the Layer 3 protocol (IP, IPX, etc.). This means Cisco HDLC frames are **not interoperable** with other vendors' HDLC.

To interconnect Cisco with non-Cisco routers on a serial link, use **PPP** instead.

---

## Packet Tracer Configuration

### Topology
```
Router A ──[Serial 0/0/0]────────[Serial 0/0/0]── Router B
(DCE end sets clock rate)
```

### Router A (DCE side – provides clock)
```
RouterA(config)# interface serial 0/0/0
RouterA(config-if)# ip address 10.0.0.1 255.255.255.252
RouterA(config-if)# encapsulation hdlc
RouterA(config-if)# clock rate 64000
RouterA(config-if)# no shutdown
```

### Router B (DTE side)
```
RouterB(config)# interface serial 0/0/0
RouterB(config-if)# ip address 10.0.0.2 255.255.255.252
RouterB(config-if)# encapsulation hdlc
RouterB(config-if)# no shutdown
```

> `encapsulation hdlc` is the **default** on Cisco serial interfaces, so this command is usually not required unless switching back from PPP.

### Verify
```
RouterA# show interfaces serial 0/0/0
```
Look for:
```
Serial0/0/0 is up, line protocol is up
  Encapsulation HDLC, ...
```

### Ping Test
```
RouterA# ping 10.0.0.2
```

---

## HDLC vs PPP Comparison

| Feature | HDLC (Cisco) | PPP |
|---|---|---|
| Standard | Proprietary (Cisco) | Open (RFC 1661) |
| Authentication | No | Yes (PAP / CHAP) |
| Multi-protocol | Limited (Cisco type field) | Yes (NCP per protocol) |
| Compression | No | Yes (optional) |
| Error detection | FCS | FCS |
| Interoperability | Cisco-only | All vendors |
| Multilink | No | Yes (MLPPP) |

---

## Summary

- HDLC is the **default serial encapsulation** on Cisco routers
- Efficient and simple for point-to-point links between Cisco devices
- Use PPP when connecting to non-Cisco equipment or when authentication is needed
