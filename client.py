import socket
import threading
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
from io import BytesIO
import emoji

class ChatClient:
    def __init__(self):
        self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.root = tk.Tk()
        self.root.title("Chat Login")
        self.username = ""
        self.build_login_screen()

    def build_login_screen(self):
        self.login_frame = tk.Frame(self.root)
        self.login_frame.pack(padx=20, pady=20)

        tk.Label(self.login_frame, text="Username:").grid(row=0, column=0, sticky="w")
        self.username_entry = tk.Entry(self.login_frame)
        self.username_entry.grid(row=0, column=1, pady=5)

        tk.Label(self.login_frame, text="Password:").grid(row=1, column=0, sticky="w")
        self.password_entry = tk.Entry(self.login_frame, show="*")
        self.password_entry.grid(row=1, column=1, pady=5)

        tk.Button(self.login_frame, text="Login", command=self.signin).grid(row=2, column=0, pady=10)
        tk.Button(self.login_frame, text="Sign Up", command=self.signup).grid(row=2, column=1)

    def signin(self):
        self.username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        if not self.username or not password:
            messagebox.showwarning("Input Required", "Username and password are required.")
            return
        try:
            self.client.connect(("192.168.178.213", 55555))
            self.client.send(f"login,{self.username},{password}".encode())
            response = self.client.recv(1024).decode()
            if response == "Login successful":
                self.login_frame.destroy()
                self.build_gui()
                threading.Thread(target=self.receive, daemon=True).start()
            else:
                messagebox.showerror("Login Failed", response)
                self.client.close()
                self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        except Exception as e:
            messagebox.showerror("Connection Error", str(e))

    def signup(self):
        self.username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        if not self.username or not password:
            messagebox.showwarning("Input Required", "Username and password are required.")
            return
        try:
            self.client.connect(("192.168.178.213", 55555))
            self.client.send(f"signup,{self.username},{password}".encode())
            response = self.client.recv(1024).decode()
            if response == "Signup successful":
                messagebox.showinfo("Account Created", "Sign-up successful! Please login.")
                self.client.close()
                self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            else:
                messagebox.showerror("Sign-Up Failed", response)
                self.client.close()
                self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        except Exception as e:
            messagebox.showerror("Connection Error", str(e))

    def build_gui(self):
        self.root.title(f"Chat - {self.username}")
        self.root.geometry("500x550")
        self.root.configure(bg="#F0F0F0")

        self.chat_frame = tk.Frame(self.root, bg="#F0F0F0")
        self.chat_frame.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

        self.text_area = tk.Text(
            self.chat_frame, height=20, bg="white", fg="black",
            wrap=tk.WORD, font=("Segoe UI", 11), bd=2, relief=tk.SUNKEN
        )
        self.text_area.config(state='disabled')
        self.text_area.pack(padx=5, pady=(0, 10), fill=tk.BOTH, expand=True)

        self.text_area.tag_configure("left", justify='left', lmargin1=5, lmargin2=5)
        self.text_area.tag_configure("right", justify='right', rmargin=5)

        bottom_frame = tk.Frame(self.chat_frame, bg="#F0F0F0")
        bottom_frame.pack(fill=tk.X)

        self.msg_entry = tk.Entry(bottom_frame, font=("Segoe UI", 11), width=30, bd=2, relief=tk.GROOVE)
        self.msg_entry.pack(side=tk.LEFT, padx=(0, 5), pady=5, expand=True, fill=tk.X)
        self.msg_entry.bind("<Return>", lambda x: self.send_msg())

        tk.Button(bottom_frame, text="Send", font=("Segoe UI", 10), bg="#4CAF50", fg="white",
                  width=8, command=self.send_msg).pack(side=tk.LEFT, padx=(0, 5))
        tk.Button(bottom_frame, text="📷", font=("Segoe UI", 12), width=3, command=self.send_image).pack(side=tk.LEFT)

    def receive(self):
        while True:
            try:
                message = self.client.recv(1024)
                if message.decode(errors="ignore").endswith("<img>"):
                    sender = message.decode(errors="ignore").replace("<img>", "")
                    img_data = b""
                    while True:
                        chunk = self.client.recv(1024)
                        img_data += chunk
                        if len(chunk) < 1024:
                            break
                    self.display_image(sender, img_data)
                else:
                    self.display_message(message.decode())
            except Exception as e:
                print("Receive error:", e)
                break

    def send_msg(self):
        message = self.msg_entry.get().strip()
        self.msg_entry.delete(0, tk.END)
        if not message:
            return
        full_msg = f"{self.username}: {message}"
        self.client.send(full_msg.encode())
        self.display_message(full_msg)

    def display_message(self, message):
        if ":" not in message:
            sender, msg_text = "", message
        else:
            sender, msg_text = message.split(":", 1)

        is_self = sender.strip() == self.username
        tag_name = "right" if is_self else "left"

        self.text_area.config(state='normal')
        self.text_area.insert(tk.END, f"{sender}: {emoji.emojize(msg_text.strip())}\n", tag_name)
        self.text_area.config(state='disabled')
        self.text_area.see(tk.END)

    def send_image(self):
        path = filedialog.askopenfilename(filetypes=[("Image Files", "*.png *.jpg *.jpeg *.gif")])
        if path:
            with open(path, "rb") as file:
                img_data = file.read()
            self.client.send(f"{self.username}<img>".encode())
            self.client.send(img_data)
            self.display_image(self.username, img_data)

    def display_image(self, sender, img_bytes):
        try:
            img_stream = BytesIO(img_bytes)
            img = Image.open(img_stream)
            img.thumbnail((150, 150))

            is_self = sender.strip() == self.username
            tag = "right" if is_self else "left"

            self.text_area.config(state='normal')
            self.text_area.insert(tk.END, f"{sender} sent an image:\n", tag)
            photo = ImageTk.PhotoImage(img)
            self.text_area.image_create(tk.END, image=photo)
            self.text_area.insert(tk.END, "\n", tag)
            self.text_area.config(state='disabled')
            self.text_area.see(tk.END)

            if not hasattr(self, 'image_refs'):
                self.image_refs = []
            self.image_refs.append(photo)
        except Exception as e:
            print("Image Display Error:", e)

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    ChatClient().run()
