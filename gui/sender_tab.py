import customtkinter as ctk
from tkinter import filedialog, messagebox
import threading
from core.key_generation import load_public_key
from core.network_utils import SecureSender

class SenderTab(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        
        self.grid_rowconfigure(7, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        
        self.file_path = None
        self.sender = None
        self.is_sending = False
        self.is_connected = False 
        
        self._create_widgets()
        
    def _create_widgets(self):
        
        title = ctk.CTkLabel(self, text="Send File Securely", font=ctk.CTkFont(size=18, weight="bold"))
        title.grid(row=0, column=0, columnspan=2, padx=20, pady=(20, 10), sticky="w")
        
        # Connection Settings
        conn_frame = ctk.CTkFrame(self)
        conn_frame.grid(row=1, column=0, columnspan=2, padx=20, pady=10, sticky="ew")
        conn_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(conn_frame, text="Receiver IP:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.ip_entry = ctk.CTkEntry(conn_frame, placeholder_text="192.168.1.100")
        self.ip_entry.grid(row=0, column=1, padx=10, pady=10, sticky="ew")
        self.ip_entry.insert(0, "127.0.0.1")
        
        ctk.CTkLabel(conn_frame, text="Port:").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        self.port_entry = ctk.CTkEntry(conn_frame, placeholder_text="5000")
        self.port_entry.grid(row=1, column=1, padx=10, pady=10, sticky="ew")
        self.port_entry.insert(0, "5000")
        
        # Connect Button
        self.connect_btn = ctk.CTkButton(conn_frame, text="Connect to Receiver", command=self._check_connection, height=35, fg_color="blue", hover_color="darkblue")
        self.connect_btn.grid(row=2, column=0, columnspan=2, padx=10, pady=10, sticky="ew")
        
        # File Selection
        file_frame = ctk.CTkFrame(self)
        file_frame.grid(row=2, column=0, columnspan=2, padx=20, pady=10, sticky="ew")
        file_frame.grid_columnconfigure(0, weight=1)
        
        self.file_label = ctk.CTkEntry(file_frame, placeholder_text="No file selected", state="disabled")
        self.file_label.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        
        self.browse_btn = ctk.CTkButton(file_frame, text="Browse", command=self._browse_file, width=100, state="disabled")
        self.browse_btn.grid(row=0, column=1, padx=10, pady=10)
        
        # Key Selection
        key_frame = ctk.CTkFrame(self)
        key_frame.grid(row=3, column=0, columnspan=2, padx=20, pady=10, sticky="ew")
        key_frame.grid_columnconfigure(0, weight=1)
        
        self.key_label = ctk.CTkEntry(key_frame, placeholder_text="No key selected", state="disabled")
        self.key_label.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        
        self.key_btn = ctk.CTkButton(key_frame, text="Load Public Key", command=self._load_key, width=150, state="disabled")
        self.key_btn.grid(row=0, column=1, padx=10, pady=10)
        
        self.public_key = None
        
        # Progress
        progress_frame = ctk.CTkFrame(self)
        progress_frame.grid(row=4, column=0, columnspan=2, padx=20, pady=10, sticky="ew")
        progress_frame.grid_columnconfigure(0, weight=1)
        
        self.progress_bar = ctk.CTkProgressBar(progress_frame, height=25)
        self.progress_bar.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        self.progress_bar.set(0)
        
        self.status_label = ctk.CTkLabel(progress_frame, text="First connect to the receiver.", text_color="gray")
        self.status_label.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="w")
        
        # NAYA: Cancel Button (Shuru mein disabled hoga)
        self.cancel_btn = ctk.CTkButton(self, text="Cancel Transfer", command=self._cancel_transfer, height=40, fg_color="red", hover_color="darkred", state="disabled")
        self.cancel_btn.grid(row=5, column=0, columnspan=2, padx=20, pady=(0, 10), sticky="ew")
        
        # Send Button (Disabled initially)
        self.send_btn = ctk.CTkButton(self, text="Send File", command=self._send_file, height=50, font=ctk.CTkFont(size=16, weight="bold"), fg_color="green", hover_color="darkgreen", state="disabled")
        self.send_btn.grid(row=6, column=0, columnspan=2, padx=20, pady=(0, 20), sticky="ew")
        
    def _check_connection(self):
        ip = self.ip_entry.get()
        port = self.port_entry.get()
        if not ip or not port:
            messagebox.showwarning("Warning", "Please enter IP and Port")
            return
            
        self.connect_btn.configure(state="disabled", text="Connecting...")
        self.status_label.configure(text="Checking receiver...", text_color="blue")
        
        def check_thread():
            self.sender = SecureSender(progress_callback=self._update_progress, status_callback=self._update_status)
            success, msg = self.sender.check_connection(ip, port)
            
            self.is_connected = success
            self.after(0, lambda: self.connect_btn.configure(state="normal", text="Connect to Receiver"))
            
            if success:
                self.after(0, lambda: self.status_label.configure(text="Receiver Connected! Select a file.", text_color="green"))
                self.after(0, lambda: self.browse_btn.configure(state="normal"))
                self.after(0, lambda: self.key_btn.configure(state="normal"))
                self.after(0, lambda: self.send_btn.configure(state="normal"))
                # NAYA: Connection success par Cancel button enable karo
                self.after(0, lambda: self.cancel_btn.configure(state="normal"))
            else:
                self.after(0, lambda: self.status_label.configure(text=msg, text_color="red"))
                
        threading.Thread(target=check_thread, daemon=True).start()
        
    def _cancel_transfer(self):
        """NAYA: Jab user cancel kare toh yeh run hoga"""
        if self.sender:
            self.sender.is_cancelled = True # Backend ko signal bhejega
        self.cancel_btn.configure(state="disabled") # Dobara click na ho
        self.status_label.configure(text="Cancelling transfer...", text_color="orange")
        
    def _browse_file(self):
        file_path = filedialog.askopenfilename(title="Select File to Send", filetypes=[("All Files", "*.*")])
        if file_path:
            self.file_path = file_path
            self.file_label.configure(state="normal")
            self.file_label.delete(0, "end")
            self.file_label.insert(0, file_path)
            self.file_label.configure(state="disabled")
            
    def _load_key(self):
        key_path = filedialog.askopenfilename(title="Select Public Key", filetypes=[("PEM Files", "*.pem"), ("All Files", "*.*")])
        if key_path:
            try:
                self.public_key = load_public_key(key_path)
                self.key_label.configure(state="normal")
                self.key_label.delete(0, "end")
                self.key_label.insert(0, key_path)
                self.key_label.configure(state="disabled")
                self.status_label.configure(text="Public key loaded.", text_color="green")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load key: {e}")
                
    def _send_file(self):
        if not self.is_connected:
            messagebox.showwarning("Warning", "Please connect to the receiver first!")
            return
        if not self.file_path:
            messagebox.showwarning("Warning", "Please select a file to send")
            return
        if not self.public_key:
            messagebox.showwarning("Warning", "Please load the receiver's public key")
            return
            
        ip = self.ip_entry.get()
        port = self.port_entry.get()
        
        self.is_sending = True
        self.send_btn.configure(state="disabled", text="Encrypting & Sending...")
        self.cancel_btn.configure(state="normal") # Sending ke dauran cancel enable
        self.progress_bar.set(0)
        
        def send_thread():
            success, message = self.sender.send_file(self.file_path, ip, port, self.public_key)
            self.is_sending = False
            self.send_btn.configure(state="normal", text="Send File")
            self.cancel_btn.configure(state="disabled") # Ho gaya toh cancel disable
            
            if success:
                self._update_status("Transfer complete!", "green")
            else:
                # Agar cancel hua hai toh special message warna error
                if "Cancelled" in message:
                    self._update_status("Transfer Stopped Successfully!", "orange")
                    self.progress_bar.set(0) # Progress wapas zero
                else:
                    self._update_status(f"Failed: {message}", "red")
                
        threading.Thread(target=send_thread, daemon=True).start()
        
    def _update_progress(self, value):
        self.after(0, lambda: self.progress_bar.set(value / 100))
        
    def _update_status(self, message, color="gray"):
        self.after(0, lambda: self.status_label.configure(text=message, text_color=color))