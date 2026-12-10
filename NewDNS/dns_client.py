import socket
import time

HOST = '127.0.0.1'
PORT = 15353

def query_dns(sock, domain):
    print(f"C: Sorgulanıyor -> {domain}")
    sock.sendto(domain.encode('utf-8'), (HOST, PORT))
    data, _ = sock.recvfrom(1024)
    print(f"S: {data.decode('utf-8')}\n")

def run_client():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.settimeout(3.0)

        print("--- OTOMATİK CACHE TESTİ BAŞLIYOR ---\n")
        # 1. İlk sorgu: Önbellekte yok (CACHE MISS)
        query_dns(s, "www.kvk.lt")
        
        # 2. İkinci sorgu: Az önce önbelleğe alındığı için anında döner (CACHE HIT)
        time.sleep(1)
        query_dns(s, "www.kvk.lt")

        # 3. Olmayan bir alan adı sorgusu (NXDOMAIN)
        query_dns(s, "bilinmeyen-site.lt")

        print("--- MANUEL SORGU MODU (Çıkmak için 'exit', önbellek için 'CACHE' yaz) ---")
        while True:
            domain = input("Alan adı girin (örn: mail.kvk.lt): ").strip()
            if not domain:
                continue
            if domain.lower() == 'exit':
                break
            query_dns(s, domain)

if __name__ == "__main__":
    run_client()