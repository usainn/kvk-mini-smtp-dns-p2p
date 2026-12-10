import socket

HOST = '127.0.0.1'
PORT = 2525

def receive_response(sock):
    response = sock.recv(1024).decode('utf-8')
    print(f"S: {response.strip()}")
    return response

def send_command(sock, cmd):
    print(f"C: {cmd}")
    sock.sendall((cmd + "\r\n").encode('utf-8'))
    return receive_response(sock)

def run_client():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PORT))
        
        # 1. Sunucu karşılama mesajı (220)
        receive_response(s)

        # 2. SMTP El Sıkışma ve Zarf Bilgileri
        send_command(s, "HELO student.kvk.lt")
        send_command(s, "MAIL FROM:<alice@kvk.lt>")
        send_command(s, "RCPT TO:<bob@kvk.lt>")

        # 3. Veri Moduna Geçiş (354)
        send_command(s, "DATA")

        # 4. E-posta Başlıkları ve Gövdesi
        email_lines = [
            "Subject: Computer Networks Week 4 Test",
            "From: alice@kvk.lt",
            "To: bob@kvk.lt",
            "",
            "Merhaba Bob,",
            "Bu mesaj Python socket programlama ile yazilan Mini SMTP istemcisinden gonderildi.",
            "Iyi calismalar!"
        ]

        for line in email_lines:
            # Satır tek nokta ile başlıyorsa SMTP kuralı gereği nokta ekle
            if line.startswith("."):
                line = "." + line
            print(f"C: {line}")
            s.sendall((line + "\r\n").encode('utf-8'))

        # 5. Mesaj Sonu İşareti (250)
        send_command(s, ".")

        # 6. Oturumu Kapatma (221)
        send_command(s, "QUIT")

if __name__ == "__main__":
    run_client()