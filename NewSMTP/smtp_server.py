import socket
import os
from datetime import datetime

HOST = '127.0.0.1'
PORT = 2525
MAILBOX_DIR = 'mailbox'

def ensure_mailbox():
    if not os.path.exists(MAILBOX_DIR):
        os.makedirs(MAILBOX_DIR)

def save_email(sender, recipients, data):
    ensure_mailbox()
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    filename = os.path.join(MAILBOX_DIR, f"email_{timestamp}.txt")
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(f"From: {sender}\n")
        f.write(f"To: {', '.join(recipients)}\n")
        f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("-" * 40 + "\n")
        f.write(data)
    print(f"[SERVER] E-posta kaydedildi -> {filename}")

def handle_client(conn, addr):
    print(f"[SERVER] Yeni bağlantı: {addr}")
    conn.sendall(b"220 mini-smtp.kvk.local Simple Mail Transfer Service Ready\r\n")

    sender = None
    recipients = []
    in_data_mode = False
    data_lines = []
    buffer = ""

    while True:
        chunk = conn.recv(1024).decode('utf-8', errors='replace')
        if not chunk:
            break
        buffer += chunk

        while "\n" in buffer:
            line, buffer = buffer.split("\n", 1)
            line = line.rstrip("\r")

            if in_data_mode:
                if line == ".":
                    save_email(sender, recipients, "\n".join(data_lines))
                    in_data_mode = False
                    sender = None
                    recipients = []
                    data_lines = []
                    conn.sendall(b"250 OK: Message accepted for delivery\r\n")
                else:
                    # RFC 5321 dot-stuffing desteği
                    if line.startswith(".."):
                        line = line[1:]
                    data_lines.append(line)
            else:
                upper_line = line.upper()
                print(f"[CLIENT -> SERVER] {line}")

                if upper_line.startswith("HELO"):
                    conn.sendall(b"250 Hello, pleased to meet you\r\n")
                elif upper_line.startswith("MAIL FROM:"):
                    sender = line[10:].strip()
                    recipients = []
                    conn.sendall(b"250 OK\r\n")
                elif upper_line.startswith("RCPT TO:"):
                    if not sender:
                        conn.sendall(b"503 Bad sequence of commands\r\n")
                    else:
                        recipients.append(line[8:].strip())
                        conn.sendall(b"250 OK\r\n")
                elif upper_line == "DATA":
                    if not sender or not recipients:
                        conn.sendall(b"503 Bad sequence of commands\r\n")
                    else:
                        in_data_mode = True
                        conn.sendall(b"354 Start mail input; end with <CRLF>.<CRLF>\r\n")
                elif upper_line == "QUIT":
                    conn.sendall(b"221 Bye\r\n")
                    conn.close()
                    print(f"[SERVER] Bağlantı kapatıldı: {addr}")
                    return
                else:
                    conn.sendall(b"500 Command unrecognized\r\n")

def start_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((HOST, PORT))
        s.listen()
        print(f"[SERVER] Mini SMTP Sunucusu {HOST}:{PORT} üzerinde dinliyor...")
        while True:
            conn, addr = s.accept()
            handle_client(conn, addr)

if __name__ == "__main__":
    start_server()