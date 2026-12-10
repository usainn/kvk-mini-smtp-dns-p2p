import socket
import time

HOST = '127.0.0.1'
PORT = 15353
CACHE_TTL = 15  # Önbellek geçerlilik süresi (saniye)

# Yerel DNS Kayıt Tablosu (Local Lookup Table - A Records)
DNS_RECORDS = {
    "mail.kvk.lt": "127.0.0.1",
    "student.kvk.lt": "192.168.1.10",
    "www.kvk.lt": "193.219.155.10",
    "p2p.tracker.local": "127.0.0.1",
    "google.com": "142.250.185.78",
    "github.com": "140.82.121.4"
}

# Önbellek yapısı: { "domain": (ip_adresi, son_kullanma_zamani) }
dns_cache = {}

def resolve_domain(domain):
    domain = domain.strip().lower()
    now = time.time()

    # 1. Önbellek Kontrolü (Cache Check)
    if domain in dns_cache:
        ip, expire_time = dns_cache[domain]
        if now < expire_time:
            remaining = int(expire_time - now)
            return f"200 OK | {domain} -> {ip} [CACHE HIT - TTL: {remaining}s]"
        else:
            print(f"[CACHE] Süresi dolan kayıt silindi: {domain}")
            del dns_cache[domain]

    # 2. Yerel Tablo Kontrolü (Local Lookup Table)
    if domain in DNS_RECORDS:
        ip = DNS_RECORDS[domain]
        dns_cache[domain] = (ip, now + CACHE_TTL)
        return f"200 OK | {domain} -> {ip} [CACHE MISS - Loaded from Local Table, TTL: {CACHE_TTL}s]"

    # 3. Kayıt Bulunamadı
    return f"404 NXDOMAIN | '{domain}' alan adi bulunamadi."

def start_dns_server():
    # UDP soketi (SOCK_DGRAM) kullanıyoruz
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.bind((HOST, PORT))
        print(f"[DNS SERVER] Mini DNS Sunucusu UDP {HOST}:{PORT} üzerinde dinliyor...")
        print(f"[DNS SERVER] Kayıtlı alan adları: {', '.join(DNS_RECORDS.keys())}\n")

        while True:
            data, addr = s.recvfrom(1024)
            query = data.decode('utf-8', errors='replace').strip()
            print(f"[QUERY] {addr} adresinden sorgu geldi: '{query}'")

            if query.upper() == "CACHE":
                active = [f"{k}->{v[0]}" for k, v in dns_cache.items() if time.time() < v[1]]
                response = "ACTIVE CACHE: " + (", ".join(active) if active else "Bos")
            else:
                response = resolve_domain(query)

            print(f"[RESPONSE] {response}\n")
            s.sendto(response.encode('utf-8'), addr)

if __name__ == "__main__":
    start_dns_server()