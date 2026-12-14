import customtkinter as ctk
import random
import tkinter as tk
import os
import sys

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class SplashScreen(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.overrideredirect(True)
        self.geometry("500x300")
        self.configure(bg="black")
        
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - 250
        y = (self.winfo_screenheight() // 2) - 150
        self.geometry(f"+{x}+{y}")
        
        self.canvas = tk.Canvas(self, width=500, height=300, bg="black", highlightthickness=0)
        self.canvas.pack()
        
        self.font_size = 14
        self.columns = 500 // self.font_size
        self.drops = [0 for _ in range(self.columns)]
        
        logo_loaded = False
        logo_path = resource_path("logo.jpg")
        
        if os.path.exists(logo_path):
            try:
                from PIL import Image, ImageTk
                load = Image.open(logo_path)
                load = load.resize((150, 150), Image.Resampling.LANCZOS)
                render = ImageTk.PhotoImage(load)
                self.canvas.create_image(250, 80, image=render)
                self.img = render
                logo_loaded = True
            except Exception:
                pass 
                
        if not logo_loaded:
            self.canvas.create_text(250, 80, text="FS CIPHER CORE", fill="#00ff00", font=("Consolas", 36, "bold"))
            
        self.sub_label = self.canvas.create_text(250, 170, text="Initializing Encrypted Environment...", fill="#00cc00", font=("Consolas", 12))
        
        self.progress_canvas = tk.Canvas(self, width=300, height=20, bg="black", highlightthickness=1, highlightbackground="#00ff00")
        self.canvas.create_window(250, 220, window=self.progress_canvas)
        self.progress_bar = self.progress_canvas.create_rectangle(0, 0, 0, 20, fill="#00ff00")
        
        self.progress_val = 0
        self.animate_loading()
        self.draw_matrix()
        
    def animate_loading(self):
        try:
            # YAHAN 300 KO 600 KAR DIYA HAI (AB 6 SECOND LAGEGA)
            if self.progress_val < 600:
                self.progress_val += 5
                self.progress_canvas.coords(self.progress_bar, 0, 0, self.progress_val, 20)
                self.after(50, self.animate_loading)
            else:
                self.master.deiconify()
                self.destroy()
        except Exception:
            pass
            
    def draw_matrix(self):
        try:
            if not self.winfo_exists():
                return
            for i in range(len(self.drops)):
                char = random.choice("01")
                x = i * self.font_size
                y = self.drops[i] * self.font_size
                
                if y < 140 or y > 240:
                    color = "#00ff00" if random.random() > 0.8 else "#003300"
                    
                    # YAHAN MAGIC HAI: tags="matrix" LAGAYA HAI
                    self.canvas.create_text(x, y, text=char, fill=color, font=("Consolas", self.font_size), tags="matrix")
                
                if y > 300 and random.random() > 0.975:
                    self.drops[i] = 0
                self.drops[i] += 1
                
            # YEH LINE SABSE IMPORTANT HAI: YE SABKO PEECHE (BACKGROUND) BHAYEGA
            self.canvas.tag_lower("matrix")
            
            self.after(80, self.draw_matrix)
        except Exception:
            pass