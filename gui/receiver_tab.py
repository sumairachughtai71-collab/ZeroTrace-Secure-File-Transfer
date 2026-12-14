import customtkinter as ctk
from tkinter import filedialog, messagebox
import threading
from core.key_generation import load_private_key
from core.network_utils import SecureReceiver

class ReceiverTab(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self.grid_rowconfigure(5, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.receiver = None
        self.is_listening = False
        self.received_files = []
        self._create_widgets()
        
    def _create_widgets(self):
        title = ctk.CTkLabel(self, text="Receive Files Securely", font=ctk.CTkFont(size=18, weight="bold"))
        title.grid(row=0, column=0, columnspan=2, padx=20, pady=(20, 10), sticky="w")
        
        conn_frame = ctk.CTkFrame(self)
        conn_frame.grid(row=1, column=0, columnspan=2, padx=20, pady=10, sticky="ew")
        conn_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(conn_frame, text="Listen Port:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.port_entry = ctk.CTkEntry(conn_frame, placeholder_text="5000")
        self.port_entry.grid(row=0, column=1, padx=10, pady=10, sticky="ew")
        self.port_entry.insert(0, "5000")
        
        ctk.CTkLabel(conn_frame, text="Save to:").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        save_frame = ctk.CTkFrame(conn_frame)
        save_frame.grid(row=1, column=1, padx=10, pady=10, sticky="ew")
        save_frame.grid_columnconfigure(0, weight=1)
        
        self.save_path_entry = ctk.CTkEntry(save_frame, placeholder_text="received_files")
        self.save_path_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.save_path_entry.insert(0, "received_files")
        
        browse_btn = ctk.CTkButton(save_frame, text="Browse", command=self._browse_folder, width=80)
        browse_btn.grid(row=0, column=1)
        
        key_frame = ctk.CTkFrame(self)
        key_frame.grid(row=2, column=0, columnspan=2, padx=20, pady=10, sticky="ew")
        key_frame.grid_columnconfigure(0, weight=1)
        
        self.key_label = ctk.CTkEntry(key_frame, placeholder_text="No key selected", state="disabled")
        self.key_label.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        key_btn = ctk.CTkButton(key_frame, text="Load Private Key", command=self._load_key, width=150)
        key_btn.grid(row=0, column=1, padx=10, pady=10)
        self.private_key = None
        
        status_frame = ctk.CTkFrame(self)
        status_frame.grid(row=3, column=0, columnspan=2, padx=20, pady=10, sticky="ew")
        status_frame.grid_columnconfigure(0, weight=1)
        
        self.status_indicator = ctk.CTkLabel(status_frame, text="Stopped", text_color="red", font=ctk.CTkFont(size=14, weight="bold"))
        self.status_indicator.grid(row=0, column=0, padx=10, pady=10, sticky="w")
        
        self.progress_bar = ctk.CTkProgressBar(status_frame, height=20)
        self.progress_bar.grid(row=1, column=0, padx=10, pady=(0, 5), sticky="ew")
        self.progress_bar.set(0)
        
        self.status_label = ctk.CTkLabel(status_frame, text="Not listening", text_color="gray")
        self.status_label.grid(row=2, column=0, padx=10, pady=(0, 10), sticky="w")
        
        btn_frame = ctk.CTkFrame(self)
        btn_frame.grid(row=4, column=0, columnspan=2, padx=20, pady=10, sticky="ew")
        btn_frame.grid_columnconfigure(0, weight=1)
        btn_frame.grid_columnconfigure(1, weight=1)
        
        self.start_btn = ctk.CTkButton(btn_frame, text="Start Listening", command=self._start_listening, height=45, font=ctk.CTkFont(size=14, weight="bold"), fg_color="green", hover_color="darkgreen")
        self.start_btn.grid(row=0, column=0, padx=(0, 5), sticky="ew")
        
        self.stop_btn = ctk.CTkButton(btn_frame, text="Stop Listening", command=self._stop_listening, height=45, font=ctk.CTkFont(size=14, weight="bold"), fg_color="red", hover_color="darkred", state="disabled")
        self.stop_btn.grid(row=0, column=1, padx=(5, 0), sticky="ew")
        
        files_frame = ctk.CTkFrame(self)
        files_frame.grid(row=5, column=0, columnspan=2, padx=20, pady=10, sticky="nsew")
        files_frame.grid_rowconfigure(0, weight=1)
        files_frame.grid_columnconfigure(0, weight=1)
        
        self.files_listbox = ctk.CTkTextbox(files_frame, height=150, state="disabled")
        self.files_listbox.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        
    def _browse_folder(self):
        folder_path = filedialog.askdirectory(title="Select Save Folder")
        if folder_path:
            self.save_path_entry.delete(0, "end")
            self.save_path_entry.insert(0, folder_path)
            
    def _load_key(self):
        key_path = filedialog.askopenfilename(title="Select Private Key", filetypes=[("PEM Files", "*.pem"), ("All Files", "*.*")])
        if key_path:
            try:
                self.private_key = load_private_key(key_path)
                self.key_label.configure(state="normal")
                self.key_label.delete(0, "end")
                self.key_label.insert(0, key_path)
                self.key_label.configure(state="disabled")
                self.status_label.configure(text="Private key loaded", text_color="green")
            except Exception as e:
                messagebox.showerror("Error", "Failed to load key")
                
    def _start_listening(self):
        if not self.private_key:
            messagebox.showwarning("Warning", "Please load your private key")
            return
        port = self.port_entry.get()
        output_dir = self.save_path_entry.get()
        if not port or not output_dir:
            messagebox.showwarning("Warning", "Please enter port and save location")
            return
            
        self.is_listening = True
        self.start_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.status_indicator.configure(text="Listening...", text_color="green")
        
        self.receiver = SecureReceiver(progress_callback=self._update_progress, status_callback=self._update_status, file_received_callback=self._file_received)
        thread = threading.Thread(target=self.receiver.start_listening, args=(port, self.private_key, output_dir), daemon=True)
        thread.start()
        
    def _stop_listening(self):
        if self.receiver:
            self.receiver.stop_listening()
        self.is_listening = False
        self.start_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")
        self.status_indicator.configure(text="Stopped", text_color="red")
        self.status_label.configure(text="Stopped listening", text_color="gray")
        
    def _file_received(self, file_path, data_package, status):
        self.files_listbox.configure(state="normal")
        line1 = "File: " + str(data_package['filename']) + "\n"
        line2 = "Location: " + str(file_path) + "\n"
        line3 = "Status: " + str(status) + "\n"
        self.files_listbox.insert("end", line1)
        self.files_listbox.insert("end", line2)
        self.files_listbox.insert("end", line3)
        self.files_listbox.insert("end", "-" * 40 + "\n")
        self.files_listbox.configure(state="disabled")
        
    def _update_progress(self, value):
        self.after(0, lambda: self.progress_bar.set(value / 100))
        
    def _update_status(self, message):
        self.after(0, lambda: self.status_label.configure(text=message))