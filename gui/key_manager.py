import customtkinter as ctk
from tkinter import filedialog, messagebox
from core.key_generation import generate_rsa_keys

class KeyManager(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self._create_widgets()
        
    def _create_widgets(self):
        title = ctk.CTkLabel(self, text="RSA Key Pair Manager", font=ctk.CTkFont(size=18, weight="bold"))
        title.pack(pady=20, anchor="w", padx=20)
        
        info_frame = ctk.CTkFrame(self)
        info_frame.pack(fill="x", padx=20, pady=10)
        info_text = "RSA-2048 encryption. Public key: Share. Private key: Keep secret!"
        info_label = ctk.CTkLabel(info_frame, text=info_text, justify="left")
        info_label.pack(padx=10, pady=10, anchor="w")
        
        gen_frame = ctk.CTkFrame(self)
        gen_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        save_frame = ctk.CTkFrame(gen_frame)
        save_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(save_frame, text="Save to:").pack(anchor="w")
        self.save_entry = ctk.CTkEntry(save_frame, placeholder_text="Select folder...")
        self.save_entry.pack(fill="x", pady=5)
        
        browse_btn = ctk.CTkButton(save_frame, text="Browse", command=self._browse_folder, width=80)
        browse_btn.pack(pady=5)
        
        gen_btn = ctk.CTkButton(gen_frame, text="Generate Key Pair", command=self._generate_keys, height=45, fg_color="purple", hover_color="darkpurple")
        gen_btn.pack(fill="x", padx=10, pady=10)
        
        self.log_textbox = ctk.CTkTextbox(gen_frame, height=100, state="disabled")
        self.log_textbox.pack(fill="both", expand=True, padx=10, pady=10)
        
        actions_frame = ctk.CTkFrame(self)
        actions_frame.pack(fill="x", padx=20, pady=10)
        
        btn1 = ctk.CTkButton(actions_frame, text="Export Public Key", command=self._export_public_key, height=40, fg_color="green")
        btn1.pack(fill="x", padx=10, pady=2)
        
        btn2 = ctk.CTkButton(actions_frame, text="Import Public Key", command=self._import_public_key, height=40, fg_color="blue")
        btn2.pack(fill="x", padx=10, pady=2)
        
        btn3 = ctk.CTkButton(actions_frame, text="View Key Info", command=self._view_key_info, height=40, fg_color="orange")
        btn3.pack(fill="x", padx=10, pady=2)
        
        btn4 = ctk.CTkButton(actions_frame, text="Delete Keys", command=self._delete_keys, height=40, fg_color="red")
        btn4.pack(fill="x", padx=10, pady=2)
        
        inst_label = ctk.CTkLabel(actions_frame, text="1. Generate keys 2. Export Public key 3. Keep Private key safe!", justify="left")
        inst_label.pack(padx=10, pady=10, anchor="w")
        
    def _browse_folder(self):
        folder = filedialog.askdirectory(title="Select Save Location")
        if folder:
            self.save_entry.delete(0, "end")
            self.save_entry.insert(0, folder)
            
    def _log(self, message):
        self.log_textbox.configure(state="normal")
        self.log_textbox.insert("end", message + "\n")
        self.log_textbox.configure(state="disabled")
        self.log_textbox.see("end")
        
    def _generate_keys(self):
        save_path = self.save_entry.get()
        if not save_path:
            messagebox.showwarning("Warning", "Please select a save location")
            return
        try:
            import os
            self._log("Generating RSA Key Pair...")
            private_key, public_key = generate_rsa_keys()
            from cryptography.hazmat.primitives import serialization
            private_pem = private_key.private_bytes(encoding=serialization.Encoding.PEM, format=serialization.PrivateFormat.PKCS8, encryption_algorithm=serialization.NoEncryption())
            public_pem = public_key.public_bytes(encoding=serialization.Encoding.PEM, format=serialization.PublicFormat.SubjectPublicKeyInfo)
            priv_path = os.path.join(save_path, "private_key.pem")
            pub_path = os.path.join(save_path, "public_key.pem")
            with open(priv_path, 'wb') as f:
                f.write(private_pem)
            with open(pub_path, 'wb') as f:
                f.write(public_pem)
            self._log("Saved: " + priv_path)
            self._log("Saved: " + pub_path)
            self._log("Complete!")
            messagebox.showinfo("Success", "Key pair generated!")
        except Exception as e:
            self._log("Error: " + str(e))
            messagebox.showerror("Error", str(e))
            
    def _export_public_key(self):
        key_path = filedialog.askopenfilename(title="Select Public Key", filetypes=[("PEM Files", "*.pem")])
        if key_path:
            save_path = filedialog.asksaveasfilename(title="Save Public Key As", defaultextension=".pem", filetypes=[("PEM Files", "*.pem")])
            if save_path:
                import shutil
                shutil.copy(key_path, save_path)
                messagebox.showinfo("Success", "Exported!")
                
    def _import_public_key(self):
        key_path = filedialog.askopenfilename(title="Select Public Key", filetypes=[("PEM Files", "*.pem"), ("All Files", "*.*")])
        if key_path:
            save_path = filedialog.asksaveasfilename(title="Save Public Key", defaultextension=".pem", initialfile="received_public_key.pem", filetypes=[("PEM Files", "*.pem")])
            if save_path:
                import shutil
                shutil.copy(key_path, save_path)
                self._log("Imported: " + save_path)
                messagebox.showinfo("Success", "Imported!")
                
    def _view_key_info(self):
        key_path = filedialog.askopenfilename(title="Select Key File", filetypes=[("PEM Files", "*.pem"), ("All Files", "*.*")])
        if key_path:
            try:
                with open(key_path, 'r') as f:
                    content = f.read()
                is_private = "PRIVATE KEY" in content
                info = "File: " + key_path + "\nType: " + str(is_private) + "\nSize: " + str(len(content)) + " bytes\n\n" + content[:200]
                info_window = ctk.CTkToplevel(self)
                info_window.title("Key Information")
                info_window.geometry("500x400")
                textbox = ctk.CTkTextbox(info_window)
                textbox.pack(fill="both", expand=True, padx=10, pady=10)
                textbox.insert("end", info)
                textbox.configure(state="disabled")
            except Exception as e:
                messagebox.showerror("Error", str(e))
                
    def _delete_keys(self):
        if messagebox.askyesno("Confirm", "Delete keys?"):
            priv_path = filedialog.askopenfilename(title="Select Key to Delete")
            if priv_path:
                try:
                    import os
                    os.remove(priv_path)
                    self._log("Deleted.")
                    messagebox.showinfo("Deleted", "Key deleted")
                except Exception as e:
                    messagebox.showerror("Error", str(e))