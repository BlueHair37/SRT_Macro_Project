import os
import sys
import shutil

def build():
    # Define file names
    app_name = "SRT_Macro"
    main_script = "main.py"
    
    # Check if PyInstaller is installed
    if os.system("pyinstaller --version") != 0:
        print("PyInstaller not found. Installing...")
        os.system("pip install pyinstaller")
        
    # Build Command
    # --noconsole: Hide terminal (GUI app)
    # --onefile: Single executable (slower startup but easier distribution) or --onedir
    # --add-data: Include alert.aiff
    # --name: Name of output
    
    sep = ";" if sys.platform.startswith("win") else ":"
    add_data = f"alert.aiff{sep}."
    
    cmd = [
        "pyinstaller",
        "--noconsole",
        "--clean",
        "--onefile",
        f"--add-data={add_data}",
        f"--name={app_name}",
        main_script
    ]
    
    print("Running build command:", " ".join(cmd))
    os.system(" ".join(cmd))
    
    print("\nBuild complete. Check 'dist' folder.")

if __name__ == "__main__":
    build()
