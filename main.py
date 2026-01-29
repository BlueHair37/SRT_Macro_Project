import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import json
import os
import threading
import sys
from srt_macro import SRTMacro

CONFIG_FILE = 'config.json'

class SRTGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("SRT Ticket Macro")
        self.root.geometry("450x650")
        self.root.resizable(False, False)
        
        # Style
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        self.macro = None
        self.load_config()
        
        # --- UI Layout ---
        main_frame = ttk.Frame(root, padding="20")
        main_frame.pack(fill="both", expand=True)

        # Title
        ttk.Label(main_frame, text="SRT Auto-Booking", font=("Helvetica", 16, "bold")).pack(pady=(0, 20))

        # Login Info Frame
        login_frame = ttk.LabelFrame(main_frame, text="Login Information", padding="10")
        login_frame.pack(fill="x", pady=5)
        
        ttk.Label(login_frame, text="SRT ID (Member No.):").grid(row=0, column=0, sticky="w", pady=2)
        self.entry_id = ttk.Entry(login_frame)
        self.entry_id.grid(row=0, column=1, sticky="ew", padx=5, pady=2)
        
        ttk.Label(login_frame, text="Password:").grid(row=1, column=0, sticky="w", pady=2)
        self.entry_pw = ttk.Entry(login_frame, show="*")
        self.entry_pw.grid(row=1, column=1, sticky="ew", padx=5, pady=2)
        
        login_frame.columnconfigure(1, weight=1)

        # Station Info Frame
        station_frame = ttk.LabelFrame(main_frame, text="Trip Information", padding="10")
        station_frame.pack(fill="x", pady=10)
        
        stations = ["수서", "동탄", "평택지제", "천안아산", "오송", "대전", "김천(구미)", "대구", "경주", "울산", "부산", "광주송정", "목포", "여수EXPO"]
        
        ttk.Label(station_frame, text="Departure:").grid(row=0, column=0, sticky="w", pady=2)
        self.combo_dep = ttk.Combobox(station_frame, values=stations, state="normal")
        self.combo_dep.grid(row=0, column=1, sticky="ew", padx=5, pady=2)
        
        ttk.Label(station_frame, text="Arrival:").grid(row=0, column=2, sticky="w", pady=2)
        self.combo_arr = ttk.Combobox(station_frame, values=stations, state="normal")
        self.combo_arr.grid(row=0, column=3, sticky="ew", padx=5, pady=2)
        
        station_frame.columnconfigure(1, weight=1)
        station_frame.columnconfigure(3, weight=1)
        
        # Setup Initial Values
        self.entry_id.insert(0, self.config.get('user_id', ''))
        self.entry_pw.insert(0, self.config.get('user_pw', ''))
        self.combo_dep.set(self.config.get('dep_stn', '수서'))
        self.combo_arr.set(self.config.get('arr_stn', '부산'))

        # Options
        option_frame = ttk.Frame(main_frame)
        option_frame.pack(fill="x", pady=5)
        
        self.var_standing = tk.BooleanVar(value=self.config.get('include_standing', False))
        ttk.Checkbutton(option_frame, text="Include Standing/Reserved (입석+좌석)", variable=self.var_standing).pack(side="left")

        # Action Buttons
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill="x", pady=15)
        
        ttk.Button(btn_frame, text="1. Login & Open Browser", command=self.start_login).pack(fill="x", pady=2)
        ttk.Label(btn_frame, text="* Select Date/Time in Browser manually *", foreground="red", font=("Helvetica", 9)).pack(pady=2)
        ttk.Button(btn_frame, text="2. Start Search Loop", command=self.start_loop).pack(fill="x", pady=5)
        
        control_frame = ttk.Frame(main_frame)
        control_frame.pack(fill="x", pady=5)
        
        ttk.Button(control_frame, text="Stop", command=self.stop_macro).pack(side="left", expand=True, fill="x", padx=(0, 5))
        ttk.Button(control_frame, text="Test Sound", command=self.test_sound).pack(side="right", expand=True, fill="x", padx=(5, 0))

        # Log Area
        log_frame = ttk.LabelFrame(main_frame, text="Log", padding="5")
        log_frame.pack(fill="both", expand=True, pady=(5, 0))
        
        self.log_area = scrolledtext.ScrolledText(log_frame, height=10, state='disabled')
        self.log_area.pack(fill="both", expand=True)
        
    def load_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                    self.config = json.load(f)
            except:
                self.config = {}
        else:
            self.config = {}

    def save_config(self):
        self.config['user_id'] = self.entry_id.get().strip()
        self.config['user_pw'] = self.entry_pw.get().strip()
        self.config['dep_stn'] = self.combo_dep.get().strip()
        self.config['arr_stn'] = self.combo_arr.get().strip()
        self.config['include_standing'] = self.var_standing.get()
        
        try:
            with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
        except Exception as e:
            self.log(f"Config Save Failed: {e}")

    def log(self, message):
        self.log_area.config(state='normal')
        self.log_area.insert(tk.END, message + "\n")
        self.log_area.see(tk.END)
        self.log_area.config(state='disabled')

    def start_login(self):
        self.save_config()
        
        user_id = self.entry_id.get().strip()
        user_pw = self.entry_pw.get().strip()
        dep = self.combo_dep.get().strip()
        arr = self.combo_arr.get().strip()
        
        if not user_id or not user_pw:
            messagebox.showerror("Error", "Please enter ID and Password.")
            return

        if not dep or not arr:
            messagebox.showerror("Error", "Please select Departure and Arrival stations.")
            return

        def run():
            try:
                self.macro = SRTMacro(user_id, user_pw, log_callback=self.log)
                self.macro.login()
                self.macro.go_to_search(dep, arr)
                self.log("Ready! Set Date/Time in browser, then click 'Start Search Loop'.")
            except Exception as e:
                self.log(f"Error: {e}")
                import traceback
                traceback.print_exc()

        threading.Thread(target=run, daemon=True).start()

    def start_loop(self):
        if not self.macro or not self.macro.driver:
            messagebox.showerror("Error", "Please login first.")
            return
            
        is_standing = self.var_standing.get()
        self.save_config()
        
        threading.Thread(target=self.macro.start_search_loop, args=(is_standing,), daemon=True).start()

    def stop_macro(self):
        if self.macro:
            self.macro.stop()
        else:
            self.log("Macro not running.")

    def test_sound(self):
        self.log("Playing test sound...")
        if sys.platform == "darwin":
            os.system('afplay alert.aiff')
        else:
            # Simple beep for others if afplay not available (though windows uses winsound usually)
            print("\a") 
            # If we had the sound resource path properly handled we could play it cross platform using playsound or similar, 
            # but sticking to os.system for simplicity as per existing code style.
            
            # For Windows, we might want to try powershell or verify what's available.
            # But the user is on Mac, so this is fine.
            pass

if __name__ == "__main__":
    root = tk.Tk()
    app = SRTGUI(root)
    root.mainloop()
