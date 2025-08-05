import socket
import threading
import hashlib
import os

HOST = '192.168.178.213'
PORT = 55555
clients = []
usernames = {}

USERS_FILE = 'users.txt'

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def load_users():
    if not os.path.exists(USERS_FILE):
        return {}
    with open(USERS_FILE, 'r') as f:
        lines = f.readlines()
        return {line.split(',')[0]: line.strip().split(',')[1] for line in lines}

def save_user(username, hashed_password):
    with open(USERS_FILE, 'a') as f:
        f.write(f"{username},{hashed_password}\n")

def broadcast(message, sender_socket):
    for client in clients:
        if client != sender_socket:
            try:
                client.send(message)
            except:
                clients.remove(client)

def handle(client):
    while True:
        try:
            message = client.recv(1024)
            if message.decode(errors="ignore").endswith("<img>"):
                broadcast(message, client)
                img_data = b""
                while True:
                    chunk = client.recv(1024)
                    img_data += chunk
                    if len(chunk) < 1024:
                        break
                for c in clients:
                    if c != client:
                        c.send(img_data)
            else:
                broadcast(message, client)
        except:
            if client in clients:
                clients.remove(client)
            break

def authenticate(client):
    try:
        credentials = client.recv(1024).decode()
        action, username, password = credentials.split(',')
        stored_users = load_users()
        if action == "signup":
            if username in stored_users:
                client.send("Username already exists".encode())
                return None
            hashed = hash_password(password)
            save_user(username, hashed)
            client.send("Signup successful".encode())
            return username
        elif action == "login":
            hashed = hash_password(password)
            if username in stored_users and stored_users[username] == hashed:
                client.send("Login successful".encode())
                return username
            else:
                client.send("Invalid credentials".encode())
                return None
    except Exception as e:
        client.send(f"Error: {str(e)}".encode())
        return None

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen()
print(f"Server running on {HOST}:{PORT}")

while True:
    client, address = server.accept()
    print(f"Connected with {str(address)}")

    username = authenticate(client)
    if username:
        clients.append(client)
        usernames[client] = username
        threading.Thread(target=handle, args=(client,)).start()
    else:
        client.close()
