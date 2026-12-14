import sys
import os

def resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)

sys.path.insert(0, resource_path(''))

import customtkinter as ctk
from gui.splash_screen import SplashScreen
from gui.main_app import SecureTransferApp

def main():
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    
    # 1. Main app ko banaya lekin hide karke rakha
    app = SecureTransferApp()
    app.withdraw()
    
    # 2. Splash screen ko call kiya
    splash = SplashScreen(app)
    
    # 3. Software chalao
    app.mainloop()

if __name__ == "__main__":
    main()