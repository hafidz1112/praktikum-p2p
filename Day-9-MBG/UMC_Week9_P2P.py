import socket
import threading
import time

# ==========================================
# KONFIGURASI NODE P2P
# ==========================================
MY_IP = "0.0.0.0"       # Dengarkan di semua interface jaringan
MY_PORT = 5001

# Daftar IP Peer lain (Sesuaikan dengan IP Node B dan Node C di jaringanmu)
# Jangan masukkan IP sendiri ke dalam daftar ini.
PEERS = [
    ("194.5.128.55", 5001), 
    ("194.5.129.83", 5001),
    ("194.0.215.50", 5001)
] 

# Database lokal
local_files = []
# Counter untuk Percobaan 3
search_message_count = 0

# ==========================================
# FUNGSI SERVER (Mendengarkan Request)
# ==========================================
def listen_for_requests():
    global search_message_count
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((MY_IP, MY_PORT))
    server.listen(5)
    
    while True:
        client_socket, addr = server.accept()
        try:
            data = client_socket.recv(1024).decode('utf-8')
            if data.startswith("SEARCH:"):
                filename = data.split(":", 1)[1]
                
                # Modifikasi untuk Percobaan 3: Menghitung traffic
                search_message_count += 1
                print(f"\n[REQUEST] Peer {addr[0]} mencari file: {filename}")
                print(f"[TRAFFIC INFO] Total pesan SEARCH diterima node ini: {search_message_count}")
                
                # Cek ketersediaan file
                if filename in local_files:
                    client_socket.send("FOUND".encode('utf-8'))
                else:
                    client_socket.send("NOT_FOUND".encode('utf-8'))
        except Exception:
            pass
        finally:
            client_socket.close()

# ==========================================
# FUNGSI CLIENT (Mengirim Request)
# ==========================================
def search_file(filename):
    print(f"\nMemulai pencarian '{filename}' ke {len(PEERS)} peer...")
    
    # Looping ke semua peer (Memenuhi Percobaan 1)
    for peer_ip, peer_port in PEERS:
        try:
            c = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            
            # Kunci untuk Percobaan 2: Fault Tolerance
            c.settimeout(2) 
            
            c.connect((peer_ip, peer_port))
            c.send(f"SEARCH:{filename}".encode('utf-8'))
            
            response = c.recv(1024).decode('utf-8')
            print(f"[RESPONSE] Dari {peer_ip}:{peer_port} -> {response}")
            c.close()
            
        except (socket.timeout, ConnectionRefusedError):
            # Memenuhi Percobaan 2: Jika node mati, tidak crash
            print(f"[ERROR] Timeout/Gagal menghubungi Node {peer_ip}:{peer_port}")
        except Exception as e:
            print(f"[ERROR] Kesalahan tak terduga pada {peer_ip}: {str(e)}")

# ==========================================
# MENU UTAMA
# ==========================================
def main():
    # Menjalankan fungsi server di thread terpisah (Latar belakang)
    listener_thread = threading.Thread(target=listen_for_requests, daemon=True)
    listener_thread.start()

    time.sleep(0.5) # Jeda sedikit agar server siap sebelum menu muncul

    while True:
        print("\n--- P2P MENU ---")
        print("1. Search File")
        print("2. Register File")
        print("3. Exit")
        pilihan = input("Pilihan Anda: ")

        if pilihan == '1':
            nama_file = input("Masukkan nama file yang dicari: ")
            search_file(nama_file)
        elif pilihan == '2':
            nama_file = input("Masukkan nama file untuk diregister: ")
            if nama_file not in local_files:
                local_files.append(nama_file)
                print(f"[SUCCESS] File '{nama_file}' didaftarkan.")
            else:
                print("[INFO] File sudah terdaftar.")
        elif pilihan == '3':
            print("Mematikan node P2P...")
            break
        else:
            print("Pilihan tidak valid.")

if __name__ == "__main__":
    main()