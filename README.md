# Mini Email (SMTP) + DNS + P2P System

**Course:** Computer Networks – Week 4 (Application Layer)  
**Instructor:** Assoc. Prof. Mehmet Akif Cifci  
**Institution:** Klaipėdos valstybinė kolegija (KVK)  
**Student:** Hüseyin Üçer (232503218)  

## Project Overview
This repository contains Python socket implementations of three foundational Application Layer protocols built without external dependencies:

1. **Milestone 1 — Mini SMTP (`milestone1_smtp/`):** Stateful client/server email transfer over TCP (`127.0.0.1:2525`) supporting `HELO`, `MAIL FROM`, `RCPT TO`, `DATA`, `.`, and `QUIT`, storing delivered emails in `mailbox/`.
2. **Milestone 2 — Mini DNS (`milestone2_dns/`):** UDP hostname resolver (`127.0.0.1:15353`) with a local A-record lookup table, 15-second TTL in-memory caching (`CACHE HIT` / `CACHE MISS`), and `404 NXDOMAIN` handling.
3. **Milestone 3 — Mini P2P (`milestone3_p2p/`):** Multi-threaded BitTorrent-like file sharer spawning three TCP peer nodes (`127.0.0.1:16001–16003`) that split a file into 64-byte chunks and perform cross-peer swarm exchange.

## How to Run

### Milestone 1: Mini SMTP
Open two terminals inside `milestone1_smtp/`:
```bash
# Terminal 1 (Server)
python smtp_server.py

# Terminal 2 (Client)
python smtp_client.py
```

### Milestone 2: Mini DNS
Open two terminals inside `milestone2_dns/`:
```bash
# Terminal 1 (Server)
python dns_server.py

# Terminal 2 (Client)
python dns_client.py
```

### Milestone 3: Mini P2P
Open one terminal inside `milestone3_p2p/`:
```bash
python p2p_sharer.py
```
