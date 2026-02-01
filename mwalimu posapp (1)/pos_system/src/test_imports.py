"""Test script to verify all imports work correctly"""
import sys
import os

def test_import(module_name):
    try:
        __import__(module_name)
        print(f"✓ {module_name}")
        return True
    except ImportError as e:
        print(f"✗ {module_name}: {e}")
        return False

def main():
    print("Testing SmartPOS imports...\n")
    
    modules_to_test = [
        'customtkinter',
        'matplotlib',
        'matplotlib.pyplot',
        'matplotlib.backends.backend_tkagg',
        'matplotlib.figure',
        'pandas',
        'numpy',
        'PIL',
        'PIL.Image',
        'qrcode',
        'barcode',
        'reportlab',
        'reportlab.pdfgen.canvas',
        'reportlab.lib.pagesizes',
        'sqlite3',
        'hashlib',
        'datetime',
        'json',
        'os',
        'shutil',
        'pathlib',
        'tkinter',
        'tkinter.messagebox',
        'tkinter.simpledialog',
        'tkinter.filedialog',
        'tkinter.ttk'
    ]
    
    success_count = 0
    total_count = len(modules_to_test)
    
    for module in modules_to_test:
        if test_import(module):
            success_count += 1
    
    print(f"\n\nResults: {success_count}/{total_count} modules imported successfully")
    
    if success_count == total_count:
        print("All imports successful! ✓")
        return True
    else:
        print("Some imports failed! ✗")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)