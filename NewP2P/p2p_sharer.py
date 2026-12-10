import socket
import threading
import time
import os

HOST = '127.0.0.1'
CHUNK_SIZE = 64  # Her bir dosya parçası (chunk) 64 byte

class P2PPeer:
    def __init__(self, name, port, total_chunks, initial_chunks=None):
        self.name = name
        self.port = port
        self.total_chunks = total_chunks
        # Sahip olunan parçalar: { chunk_id: bytes_verisi }
        self.chunks = dict(initial_chunks) if initial_chunks else {}
        self.lock = threading.Lock()
        self.running = True

    def start_server(self):
        """Diğer peer'lardan gelen parça (chunk) isteklerini dinleyen TCP sunucusu"""
        def server_loop():
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                s.bind((HOST, self.port))
                s.listen()
                s.settimeout(0.5)
                while self.running:
                    try:
                        conn, _ = s.accept()
                        with conn:
                            req = conn.recv(1024).decode('utf-8').strip()
                            if req.startswith("GET_CHUNK:"):
                                cid = int(req.split(":")[1])
                                with self.lock:
                                    data = self.chunks.get(cid)
                                if data is not None:
                                    conn.sendall(b"OK:" + data)
                                else:
                                    conn.sendall(b"MISSING")
                    except socket.timeout:
                        continue
                    except OSError:
                        break

        t = threading.Thread(target=server_loop, daemon=True)
        t.start()
        print(f"[{self.name}] TCP Port {self.port} üzerinde aktif | Başlangıç parçaları: {sorted(self.chunks.keys())}")

    def request_chunk(self, target_peer, chunk_id):
        """Hedef peer'dan belirli bir parçayı TCP üzerinden ister"""
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(2.0)
                s.connect((HOST, target_peer.port))
                s.sendall(f"GET_CHUNK:{chunk_id}".encode('utf-8'))
                resp = s.recv(4096)
                if resp.startswith(b"OK:"):
                    chunk_data = resp[3:]
                    with self.lock:
                        self.chunks[chunk_id] = chunk_data
                    print(f"  -> [{self.name}] Chunk #{chunk_id} parçasını [{target_peer.name}] üzerinden indirdi ({len(chunk_data)} byte)")
                    return True
        except Exception:
            pass
        return False

    def save_assembled_file(self, output_filename):
        """Tüm parçalar tamamlandığında dosyayı diskte birleştirir"""
        with self.lock:
            if len(self.chunks) < self.total_chunks:
                return False
            full_data = b"".join(self.chunks[i] for i in range(self.total_chunks))
        with open(output_filename, "wb") as f:
            f.write(full_data)
        print(f"[TAMAMLANDI] [{self.name}] tüm parçaları birleştirdi -> {output_filename}")
        return True

def split_file_into_chunks(filename):
    with open(filename, "rb") as f:
        data = f.read()
    chunks = {}
    for i in range(0, len(data), CHUNK_SIZE):
        chunks[i // CHUNK_SIZE] = data[i:i + CHUNK_SIZE]
    return chunks

def run_p2p_simulation():
    # 1. Paylaşılacak örnek kaynak dosyayı oluştur
    source_file = "kvk_networks_note.txt"
    sample_content = (
        "Klaipedos valstybine kolegija - Computer Networks Week 4.\n"
        "Application Layer Protocols: SMTP, DNS, and BitTorrent P2P.\n"
        "This file is split into chunks and shared across 3 peers.\n"
        "P2P architecture distributes load instead of using one server.\n"
    )
    with open(source_file, "w", encoding="utf-8") as f:
        f.write(sample_content)

    all_chunks = split_file_into_chunks(source_file)
    total_chunks = len(all_chunks)
    print(f"=== KAYNAK DOSYA HAZIR: '{source_file}' ({total_chunks} parçaya bölündü) ===\n")

    # 2. 3 Peer düğümünü başlat (Peer 1 Seeder, Peer 2 ve Peer 3 Leecher)
    peer1 = P2PPeer("Peer-1 (Seeder)", 16001, total_chunks, initial_chunks=all_chunks)
    peer2 = P2PPeer("Peer-2", 16002, total_chunks)
    peer3 = P2PPeer("Peer-3", 16003, total_chunks)

    peer1.start_server()
    peer2.start_server()
    peer3.start_server()
    time.sleep(0.5)

    print("\n--- AŞAMA 1: Peer-2 ilk parçaları Peer-1'den çekiyor ---")
    peer2.request_chunk(peer1, 0)
    peer2.request_chunk(peer1, 1)
    time.sleep(0.3)

    print("\n--- AŞAMA 2: Peer-3 hem Peer-2'den (P2P paylaşım) hem Peer-1'den parça çekiyor ---")
    peer3.request_chunk(peer2, 0)  # Peer-2'den alıyor!
    peer3.request_chunk(peer2, 1)  # Peer-2'den alıyor!
    peer3.request_chunk(peer1, 2)  # Peer-1'den alıyor!
    peer3.request_chunk(peer1, 3)  # Peer-1'den alıyor!
    time.sleep(0.3)

    print("\n--- AŞAMA 3: Peer-2 eksik parçalarını Peer-3'ten tamamlıyor (Swarm Mantığı) ---")
    peer2.request_chunk(peer3, 2)  # Peer-3'ten alıyor!
    peer2.request_chunk(peer3, 3)  # Peer-3'ten alıyor!

    print("\n--- DOSYA BİRLEŞTİRME VE DOĞRULAMA ---")
    peer2.save_assembled_file("peer2_downloaded.txt")
    peer3.save_assembled_file("peer3_downloaded.txt")

    peer1.running = False
    peer2.running = False
    peer3.running = False

if __name__ == "__main__":
    run_p2p_simulation()