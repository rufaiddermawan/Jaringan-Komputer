import socket
client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client_socket.connect(('127.0.0.1', 12345))
data = client_socket.recv(1024)
print("data dari server:", data.decode())
client_socket.close()
