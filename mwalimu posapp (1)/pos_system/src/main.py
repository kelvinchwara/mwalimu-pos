import tkinter as tk
from tkinter import messagebox, ttk
import customtkinter as ctk
import sys
import os
from datetime import datetime
from config import Config
from database import Database
from login import LoginWindow
from main_app import MainApplication

class SmartPOS:
    def __init__(self):
        # Set appearance mode and color theme
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        # Initialize configuration and database
        self.config = Config()
        self.db = Database()
        
        # Create root window
        self.root = ctk.CTk()
        self.root.title(self.config.app_name)
        
        # Set initial geometry before attempting to maximize
        self.root.geometry(self.config.window_size)
        self.root.minsize(1000, 600)
        
        # Update to ensure window is created
        self.root.update_idletasks()
        
        # Center window on screen
        self.center_window()
        
        # Handle window closing
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Current user data
        self.current_user = None
        self.main_app = None
        
        # Show login window after a brief delay to ensure root is ready
        self.root.after(100, self.show_login)
    
    def center_window(self):
        """Center the window on the screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width // 2) - (width // 2)
        y = (screen_height // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def show_login(self):
        """Show login window"""
        # Hide main root while login dialog is open
        try:
            self.root.withdraw()
        except Exception:
            pass

        # Ensure the root is updated before creating the login window
        self.root.update_idletasks()

        try:
            login_window = LoginWindow(self.root, self)
            # Ensure the login window is modal and wait until it's closed.
            login_window.grab_set()
            # Make sure login window is on top
            login_window.lift()
            login_window.focus_force()
            
            # Wait for the login window to close before continuing. This avoids
            # the app returning to a withdrawn root with no visible window.
            self.root.wait_window(login_window)
            
            # If user closed login without logging in, exit the app
            if self.current_user is None:
                self.root.destroy()
                sys.exit(0)
                
        except Exception as e:
            # If creating the login window fails, restore the main root so user isn't left with a blank screen
            try:
                self.root.deiconify()
            except Exception:
                pass
            messagebox.showerror("Error", f"Failed to open login window:\n{e}")
            self.root.destroy()
            sys.exit(1)
    
    def login_success(self, user_data):
        """Handle successful login"""
        self.current_user = user_data
        
        # Show main window now that user is authenticated
        try:
            self.root.deiconify()
        except Exception:
            pass

        # Update window to ensure it's ready
        self.root.update_idletasks()

        # Make the main window zoomed (maximized) so the app fills the screen
        # Keep window decorations so minimize/maximize work normally.
        try:
            self.root.state('zoomed')
        except Exception:
            # Fallback for systems that don't support 'zoomed'
            try:
                # Try alternative maximization methods
                self.root.attributes('-zoomed', True)  # Linux
            except Exception:
                try:
                    self.root.state('normal')
                    sw = self.root.winfo_screenwidth()
                    sh = self.root.winfo_screenheight()
                    self.root.geometry(f"{sw}x{sh}+0+0")
                except Exception:
                    pass

        # Delay showing main app to ensure window state is set
        self.root.after(100, self.show_main_app)
    
    def show_main_app(self):
        """Show main application"""
        # Clear the window
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Create main application
        try:
            self.main_app = MainApplication(self.root, self)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load main application:\n{e}")
            self.logout()
    
    def logout(self):
        """Handle logout"""
        if self.main_app:
            # Clean up main app if it exists
            try:
                for widget in self.root.winfo_children():
                    widget.destroy()
                self.main_app = None
            except Exception:
                pass
        
        self.current_user = None
        
        # Reset window to normal state before showing login
        try:
            self.root.state('normal')
            self.root.geometry(self.config.window_size)
            self.center_window()
        except Exception:
            pass
            
        self.show_login()
    
    def on_closing(self):
        """Handle window closing"""
        if messagebox.askyesno("Exit", "Are you sure you want to exit SmartPOS?"):
            try:
                # Clean up database connections
                if hasattr(self, 'db'):
                    # Add any cleanup needed for database
                    pass
                
                self.root.destroy()
            except Exception:
                pass
            finally:
                sys.exit(0)
    
    def run(self):
        """Start the application"""
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            self.on_closing()
        except Exception as e:
            messagebox.showerror("Fatal Error", f"Application error:\n{e}")
            sys.exit(1)

if __name__ == "__main__":
    try:
        app = SmartPOS()
        app.run()
    except Exception as e:
        print(f"Failed to start SmartPOS: {e}", file=sys.stderr)
        sys.exit(1)
