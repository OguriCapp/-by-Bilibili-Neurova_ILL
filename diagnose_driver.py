import os
import sys
import ctypes
import subprocess
from ctypes import wintypes

def log(msg):
    print(f"[Diagnosis] {msg}")
    with open("launcher_log.txt", "a", encoding="utf-8") as f:
        f.write(f"[Diagnosis] {msg}\n")

def check_file_exists(path, description):
    exists = os.path.exists(path)
    status = "FOUND" if exists else "MISSING"
    log(f"Checking {description}: {path} -> {status}")
    return exists

def run_diagnosis():
    # Clear previous log
    with open("launcher_log.txt", "w", encoding="utf-8") as f:
        f.write("=== Driver Diagnosis Report ===\n")

    log(f"Python Executable: {sys.executable}")
    log(f"Working Directory: {os.getcwd()}")
    
    # 1. Determine Base Path
    if getattr(sys, 'frozen', False):
        base_path = os.path.dirname(sys.executable)
        log("Mode: Frozen (Packaged)")
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))
        log("Mode: Script (Dev)")
    
    log(f"Base Path: {base_path}")

    # 2. Check Files
    dll_path = os.path.join(base_path, "interception.dll")
    installer_path = os.path.join(base_path, "install-interception.exe")
    
    has_dll = check_file_exists(dll_path, "interception.dll")
    check_file_exists(installer_path, "Installer EXE")

    if not has_dll:
        log("CRITICAL: interception.dll missing. Cannot proceed with DLL load.")
        return

    # 3. Try Loading DLL
    try:
        if hasattr(os, 'add_dll_directory'):
            os.add_dll_directory(base_path)
            log(f"Added DLL directory: {base_path}")
            
        dll = ctypes.cdll.LoadLibrary(dll_path)
        log("DLL LoadLibrary: SUCCESS")
    except Exception as e:
        log(f"CRITICAL: Failed to load DLL: {e}")
        # Try system path load
        try:
            log("Attempting load from system path...")
            dll = ctypes.cdll.LoadLibrary("interception.dll")
            log("System Path LoadLibrary: SUCCESS")
        except Exception as e2:
            log(f"CRITICAL: Failed to load DLL from system path: {e2}")
            return

    # 4. Check Context Creation
    try:
        dll.interception_create_context.restype = ctypes.c_void_p
        dll.interception_destroy_context.argtypes = [ctypes.c_void_p]
        
        context = dll.interception_create_context()
        if context:
            log("Context Creation: SUCCESS (Driver is active)")
            dll.interception_destroy_context(context)
        else:
            log("Context Creation: FAILED (Driver service likely not running)")
    except Exception as e:
         log(f"Error during context check: {e}")

    # 5. Check Service Status (Registry/SC)
    try:
        # Check if legacy interception driver service exists
        # Usually 'interception'
        cmd = ["sc", "query", "interception"]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
             log(f"Service Check Output:\n{result.stdout}")
        else:
             log("Service 'interception' check failed (might be normal if named differently or requires admin).")
             log(f"SC Output: {result.stderr}")
    except Exception as e:
        log(f"Service check failure: {e}")

    log("Diagnosis Complete.")

if __name__ == "__main__":
    try:
        run_diagnosis()
        print("\nDiagnosis saved to launcher_log.txt")
        # Keep window open if double-clicked
        input("Press Enter to close...")
    except Exception as e:
        print(f"Details: {e}")
        input("Error occurred. Press Enter to close...")
