# kode server fix

import socket
import threading
import tkinter as tk
from tkinter.scrolledtext import ScrolledText
from tkinter import messagebox

# Konfigurasi server
server_ip = '192.168.31.89'  # Sesuaikan dengan IP server
server_port = 12345  # Port yang sama dengan client

class ServerApp:
    def __init__(self, root):  # Perbaiki __init__ (bukan _init_)
        self.root = root
        self.root.title("Socket Server Talk")
        self.root.configure(bg="lightblue")

        # Area untuk log pesan
        self.log_area = ScrolledText(root, wrap=tk.WORD, state='disabled', height=20, width=50)
        self.log_area.grid(row=0, column=0, columnspan=2, padx=10, pady=10)

        # Input pesan
        self.message_entry = tk.Entry(root, width=40)
        self.message_entry.grid(row=1, column=0, padx=10, pady=10)

        # Tombol Kirim
        self.send_button = tk.Button(root, text="Kirim", command=self.send_message, state='disabled')
        self.send_button.grid(row=1, column=1, padx=10, pady=10)

        # Tombol Start Server
        self.start_button = tk.Button(root, text="Mulai Server", command=self.start_server)
        self.start_button.grid(row=2, column=0, columnspan=2, pady=10)

        # Tombol Shutdown Server
        self.shutdown_button = tk.Button(root, text="Matikan Server", command=self.shutdown_server, state='disabled')
        self.shutdown_button.grid(row=3, column=0, columnspan=2, pady=10)

        # Tombol Bersihkan
        self.clear_button = tk.Button(root, text="Bersihkan", command=self.clear_chat)
        self.clear_button.grid(row=4, column=0, columnspan=2, pady=10)

        self.server_socket = None
        self.client_socket = None
        self.client_address = None
        self.running = False

        # Menentukan tag untuk penataan posisi pesan
        self.log_area.tag_configure('server', justify='right', foreground='green')
        self.log_area.tag_configure('client', justify='left', foreground='blue')

    def log_message(self, message, is_client=False):
        """ Menampilkan pesan di area log dengan posisi yang benar (server/client). """
        self.log_area.config(state='normal')

        # Pilih tag berdasarkan pengirim pesan
        if is_client:
            self.log_area.insert(tk.END, f"{message}\n", 'client')  # Pesan client di kanan
        else:
            self.log_area.insert(tk.END, f"{message}\n", 'server')  # Pesan server di kiri

        self.log_area.yview(tk.END)
        self.log_area.config(state='disabled')

    def start_server(self):
        """ Memulai server untuk menerima koneksi dari klien. """
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.bind((server_ip, server_port))  # Menggunakan IP server lokal
            self.server_socket.listen(5)
            self.running = True
            self.log_message(f"Server berjalan di {server_ip}:{server_port}", is_client=False)
            
            self.start_button.config(state='disabled')  # Menonaktifkan tombol Start
            self.shutdown_button.config(state='normal')  # Mengaktifkan tombol Shutdown
            self.send_button.config(state='normal')  # Mengaktifkan tombol Kirim

            # Mulai thread untuk menerima koneksi
            threading.Thread(target=self.accept_connection, daemon=True).start()
        except Exception as e:
            messagebox.showerror("Error", f"Gagal memulai server: {e}")

    def accept_connection(self):
        """ Menunggu koneksi klien. """
        self.log_message("Menunggu koneksi dari klien...", is_client=False)
        try:
            self.client_socket, self.client_address = self.server_socket.accept()
            self.log_message(f"Klien terhubung: {self.client_address}", is_client=False)

            # Mulai thread untuk menerima pesan dari klien
            threading.Thread(target=self.receive_messages, daemon=True).start()
        except Exception as e:
            self.log_message(f"Error menerima koneksi: {e}", is_client=False)
            self.stop_server()

    def receive_messages(self):
        """ Menerima pesan dari klien. """
        try:
            while self.running:
                message = self.client_socket.recv(1024).decode()

                # Jika tidak ada pesan atau klien mengirim "exit", putuskan koneksi
                if not message or message.lower() == "exit":
                    self.log_message("Klien telah memutus koneksi.", is_client=False)
                    break

                self.log_message(f"Client: {message}", is_client=True)

        except socket.error as e:
            # Cek jika errornya adalah WinError 10054 (terputus oleh remote host)
            if e.errno == 10054:
                self.log_message("Klien telah memutuskan koneksi secara paksa.", is_client=False)
            else:
                self.log_message(f"Error menerima pesan: {e}", is_client=False)
        finally:
            self.stop_server()

    def send_message(self):
        """ Mengirim pesan ke klien. """
        if self.client_socket:
            message = self.message_entry.get()
            if message:
                try:
                    self.client_socket.send(message.encode())
                    self.log_message(f"Server: {message}", is_client=False)
                    self.message_entry.delete(0, tk.END)
                    if message.lower() == "exit":
                        self.log_message("Server telah memutus koneksi.", is_client=False)
                        self.stop_server()
                except Exception as e:
                    self.log_message(f"Error mengirim pesan: {e}", is_client=False)

    def shutdown_server(self):
        """ Mematikan server dan menutup koneksi. """
        self.log_message("Server dimatikan secara manual.", is_client=False)
        self.stop_server()

    def stop_server(self):
        """ Menutup koneksi dan menghentikan server. """
        self.running = False
        try:
            # Menutup koneksi klien jika ada
            if self.client_socket:
                try:
                    self.client_socket.close()
                except Exception as e:
                    pass  # Abaikan error jika klien sudah terputus
            # Menutup socket server
            if self.server_socket:
                try:
                    self.server_socket.close()
                except Exception as e:
                    pass  # Abaikan error jika server sudah tertutup
        except Exception as e:
            self.log_message(f"Error menutup koneksi: {e}", is_client=False)

        self.start_button.config(state='normal')  # Mengaktifkan tombol Start
        self.shutdown_button.config(state='disabled')  # Menonaktifkan tombol Shutdown
        self.send_button.config(state='disabled')  # Menonaktifkan tombol Kirim
        self.log_message("Server ditutup.", is_client=False)

    def clear_chat(self):
        """ Membersihkan area log chat. """
        self.log_area.config(state='normal')
        self.log_area.delete(1.0, tk.END)  # Menghapus semua teks dalam log area
        self.log_area.config(state='disabled')

# Menjalankan aplikasi
if __name__ == "__main__":  # Perbaiki penulisan __name__ == "__main__"
    root = tk.Tk()
    app = ServerApp(root)
    root.mainloop()
