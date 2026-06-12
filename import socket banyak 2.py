import socket
import threading
import tkinter as tk
from tkinter import messagebox, Scrollbar

# Konfigurasi server
server_ip = '192.168.31.89'  # Sesuaikan dengan IP server
server_port = 12345  # Port yang sama dengan server

class MultiClientApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Socket Multi-Client")
        self.root.configure(bg="#04B4FC")

        # Frame utama untuk chat
        self.chat_frame = tk.Frame(root, bg="white")
        self.chat_frame.grid(row=0, column=0, columnspan=2, padx=10, pady=10)

        # Canvas untuk chat bubble
        self.chat_canvas = tk.Canvas(self.chat_frame, bg="white", width=480, height=400, scrollregion=(0, 0, 480, 1000))
        self.chat_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Scrollbar
        self.scrollbar = Scrollbar(self.chat_frame, command=self.chat_canvas.yview)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.chat_canvas.config(yscrollcommand=self.scrollbar.set)

        # Input pesan
        self.message_entry = tk.Entry(root, width=40)
        self.message_entry.grid(row=1, column=0, padx=10, pady=10)

        # Tombol Kirim
        self.send_button = tk.Button(root, text="Kirim", command=self.send_message, state='disabled')
        self.send_button.grid(row=1, column=1, padx=10, pady=10)

        # Tombol Hubungkan
        self.connect_button = tk.Button(root, text="Hubungkan ke Server", command=self.connect_to_server)
        self.connect_button.grid(row=2, column=0, columnspan=2, pady=10)

        # Tombol Putuskan Koneksi
        self.disconnect_button = tk.Button(root, text="Putuskan Koneksi", command=self.disconnect_from_server, state='disabled')
        self.disconnect_button.grid(row=3, column=0, columnspan=2, pady=10)

        self.client_socket = None
        self.running = False

        self.bubble_y = 10  # Posisi awal Y untuk chat bubble

    def draw_bubble(self, message, is_server):
        """Menggambar chat bubble pada canvas."""
        x1, y1 = 10, self.bubble_y
        x2, y2 = 400, self.bubble_y + 40

        if is_server:
            x1, x2 = 100, 470  # Bubble server di sebelah kanan
            fill_color = "#C1E1FF"
            anchor = "e"
        else:
            fill_color = "#FFDDC1"
            anchor = "w"

        self.chat_canvas.create_rectangle(x1, y1, x2, y2, fill=fill_color, outline="black", width=1)
        self.chat_canvas.create_text(x1 + 10 if not is_server else x2 - 10, y1 + 20, 
                                      text=message, anchor=anchor, fill="black", font=("Arial", 10))

        self.bubble_y += 50  # Geser Y untuk bubble berikutnya
        self.chat_canvas.config(scrollregion=(0, 0, 480, self.bubble_y))
        self.chat_canvas.yview_moveto(1)

    def log_info(self, message):
        """Menampilkan informasi status tanpa memasukkannya ke dalam chat bubble."""
        self.chat_canvas.create_text(10, self.bubble_y, 
                                     text=message, anchor="w", fill="gray", font=("Arial", 10))
        self.bubble_y += 20
        self.chat_canvas.config(scrollregion=(0, 0, 480, self.bubble_y))
        self.chat_canvas.yview_moveto(1)

    def connect_to_server(self):
        try:
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.connect((server_ip, server_port))
            self.running = True
            self.log_info("Terhubung ke server.")

            self.connect_button.config(state='disabled')
            self.disconnect_button.config(state='normal')
            self.send_button.config(state='normal')

            # Mulai thread untuk menerima pesan
            threading.Thread(target=self.receive_messages, daemon=True).start()
        except Exception as e:
            messagebox.showerror("Error", f"Gagal terhubung ke server: {e}")

    def receive_messages(self):
        try:
            while self.running:
                message = self.client_socket.recv(1024).decode()
                if not message or message.lower() == "exit":
                    self.log_info("Server telah memutus koneksi.")
                    break
                self.draw_bubble(f"Server: {message}", is_server=True)
        except Exception as e:
            self.log_info(f"Error menerima pesan: {e}")
        finally:
            self.disconnect_from_server()

    def send_message(self):
        if self.client_socket:
            message = self.message_entry.get()
            if message:
                try:
                    self.client_socket.send(message.encode())
                    self.draw_bubble(f"Klien: {message}", is_server=False)
                    self.message_entry.delete(0, tk.END)
                    if message.lower() == "exit":
                        self.log_info("Klien telah memutus koneksi.")
                        self.disconnect_from_server()
                except Exception as e:
                    self.log_info(f"Error mengirim pesan: {e}")

    def disconnect_from_server(self):
        self.running = False
        self.send_button.config(state='disabled')
        if self.client_socket:
            try:
                self.client_socket.close()
            except Exception as e:
                self.log_info(f"Error menutup koneksi: {e}")
        self.connect_button.config(state='normal')
        self.disconnect_button.config(state='disabled')
        self.log_info("Koneksi diputus.")

# Menjalankan aplikasi
if __name__ == "__main__":
    root = tk.Tk()
    app = MultiClientApp(root)
    root.mainloop()
