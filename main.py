import socket
#membuat socket
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind(('127.0.0.1' ,12345))
server_socket.listen()
print ("server menunggu koneksi...")

while True:
    client_socket, addr = server_socket.accept()
    print(f"koneksi diterima dari {addr}")
    client_socket.send(b"Hello from server!")
    client_socket.close()