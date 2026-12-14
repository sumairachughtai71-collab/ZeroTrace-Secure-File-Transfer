import customtkinter as ctk
from gui.sender_tab import SenderTab
from gui.receiver_tab import ReceiverTab
from gui.key_manager import KeyManager
import random
import tkinter as tk

class SecureTransferApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # YAHAN NAAM HAI
        self.title("ZeroTrace")
        self.geometry("800x600")
        self.minsize(800, 600)
        
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # -----------------------------------------
        # YEH HAI BACKGROUND MATRIX (POORI SCREEN KE LIYE)
        # -----------------------------------------
        self.bg_canvas = tk.Canvas(self, bg="black", highlightthickness=0)
        self.bg_canvas.place(relx=0, rely=0, relwidth=1, relheight=1)
        
        self.font_size = 14
        self.columns = 800 // self.font_size
        # Drops ko zyada phela kar diye hain takay shuru se hi poora screen dhaka ho
        self.drops = [random.randint(0, 300 // self.font_size) for _ in range(self.columns)]
        
        self._create_header()
        
        self.tabview = ctk.CTkTabview(self, fg_color="transparent") # Tab ka background bhi transparent kiya
        self.tabview.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")
        
        self.sender_tab = self.tabview.add("Send File")
        self.receiver_tab = self.tabview.add("Receive File")
        self.keys_tab = self.tabview.add("Key Manager")
        
        SenderTab(self.sender_tab).pack(fill="both", expand=True)
        ReceiverTab(self.receiver_tab).pack(fill="both", expand=True)
        KeyManager(self.keys_tab).pack(fill="both", expand=True)
        
        # Matrix rain ko start karo
        self._draw_full_matrix()
        
    def _create_header(self):
        # Header frame ko transparent kiya takay matrix peeche se dikhe
        header_frame = ctk.CTkFrame(self, height=60, corner_radius=0, fg_color="transparent")
        header_frame.grid(row=0, column=0, sticky="ew")
        header_frame.grid_rowconfigure(0, weight=1)
        header_frame.grid_columnconfigure(1, weight=1)
        
        # Title
        title_label = ctk.CTkLabel(header_frame, text="ZeroTrace", font=ctk.CTkFont(size=20, weight="bold"), text_color="#00ff00")
        title_label.grid(row=0, column=0, padx=20, pady=10)
        
        self.status_indicator = ctk.CTkLabel(header_frame, text="Ready", text_color="green", font=ctk.CTkFont(size=14))
        self.status_indicator.grid(row=0, column=1, padx=20, pady=10, sticky="e")
        
    def _draw_full_matrix(self):
        """Yeh function poore background par 0 aur 1 girega"""
        try:
            if not self.winfo_exists():
                return
                
            # Pichle frame ka data clear karo naya draw karne se pehle
            self.bg_canvas.delete("all")
            
            # Screen ki current height check karo (agar user window stretch kare toh adjust ho jaye)
            screen_height = self.winfo_height()
            
            for i in range(len(self.drops)):
                char = random.choice("01")
                x = i * self.font_size
                y = self.drops[i] * self.font_size
                
                # Random green shades
                color = "#00ff00" if random.random() > 0.9 else "#003300"
                
                # Matrix draw karo with tag
                self.bg_canvas.create_text(x, y, text=char, fill=color, font=("Consolas", self.font_size), tags="matrix")
                
                # Agar niche pohanchna ho toh wapas upar bhej do
                if y > screen_height and random.random() > 0.975:
                    self.drops[i] = 0
                    
                self.drops[i] += 1
                
            # YEH LINE SABSE IMPORTANT HAI: Matrix ko HAMESHA SABSE PEECHE (Background) RAKHEGA
            # Is se tabs aur buttons hamesha uske oopar nazar ayenge
            self.bg_canvas.tag_lower("matrix")
            
            # 80 millisecond baad naya frame draw karo
            self.after(80, self._draw_full_matrix)
        except Exception:
            pass