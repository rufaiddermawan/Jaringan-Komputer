import socket

# Konfigurasi client
SERVER_HOST = '10.11.10.55'  # Alamat IP server
SERVER_PORT = 12345          # Port yang digunakan server

# Membuat socket
client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

try:
    # Menghubungkan ke server
    client_socket.connect((SERVER_HOST, SERVER_PORT))
    print(f"Terhubung ke server {SERVER_HOST}:{SERVER_PORT}")

    # Mengirim pesan ke server
    while True:
        pesan = input("Masukkan pesan (ketik 'exit' untuk keluar): ")
        if pesan.lower() == 'exit':
            print("Keluar dari program.")
            break

        client_socket.sendall(pesan.encode())  # Mengirim pesan
        balasan = client_socket.recv(1024)    # Menerima balasan
        print(f"Balasan dari server: {balasan.decode()}")

except ConnectionRefusedError:
    print("Tidak dapat terhubung ke server. Pastikan server berjalan.")
except Exception as e:
    print(f"Terjadi kesalahan: {e}")

finally:
    client_socket.close()  # Menutup koneksi