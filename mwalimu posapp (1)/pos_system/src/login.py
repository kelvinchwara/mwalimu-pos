import customtkinter as ctk
from tkinter import messagebox
import hashlib
from database import Database

class LoginWindow(ctk.CTkToplevel):
    def __init__(self, parent, app):
        super().__init__(parent)
        
        self.app = app
        self.db = Database()
        
        # Window settings
        self.title("SmartPOS - Login")
        
        # Set window size before trying to maximize
        self.update_idletasks()
        
        # Use windowed zoomed state so the window keeps decorations (minimize/maximize)
        # and remains resizable. Fallback to an adaptive size if zoom isn't supported.
        try:
            self.state('zoomed')
            self.resizable(True, True)
        except Exception:
            sw = self.winfo_screenwidth()
            sh = self.winfo_screenheight()
            lw = max(420, int(sw * 0.5))
            lh = max(560, int(sh * 0.6))
            # center the window
            x = (sw // 2) - (lw // 2)
            y = (sh // 2) - (lh // 2)
            self.geometry(f"{lw}x{lh}+{x}+{y}")
            self.resizable(True, True)
        
        # Center the window
        self.transient(parent)
        self.grab_set()
        
        # Create login form after geometry is set
        self.after(100, self.create_widgets)
    
    def create_widgets(self):
        """Create login form widgets"""
        # Main frame (fills the toplevel)
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True)

        # Update to get actual screen width
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        card_width = min(760, max(520, int(sw * 0.45)))

        # Card container with subtle contrast
        container = ctk.CTkFrame(main_frame, corner_radius=10, fg_color="#2f2f2f", width=card_width, height=560)
        container.place(relx=0.5, rely=0.5, anchor="center")

        # Top logo / badge
        badge = ctk.CTkLabel(
            container, 
            text="", 
            width=72, 
            height=72, 
            corner_radius=36, 
            fg_color="#0b74d1"
        )
        badge.place(relx=0.5, rely=0.16, anchor="center")
        
        badge_text = ctk.CTkLabel(
            container, 
            text="SP", 
            font=ctk.CTkFont(size=20, weight="bold"), 
            text_color="white", 
            fg_color="transparent"
        )
        badge_text.place(relx=0.5, rely=0.16, anchor="center")

        # Inner content frame (below badge)
        inner = ctk.CTkFrame(container, fg_color="transparent")
        inner.place(relx=0.5, rely=0.42, anchor="n", relwidth=0.88)

        # Title
        title_label = ctk.CTkLabel(
            inner,
            text="SmartPOS",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title_label.pack(pady=(5, 1))

        # Subtitle
        subtitle_label = ctk.CTkLabel(
            inner,
            text="Point of Sale System",
            font=ctk.CTkFont(size=11),
            text_color="#bdbdbd"
        )
        subtitle_label.pack(pady=(0, 8))

        # Username
        username_label = ctk.CTkLabel(
            inner, 
            text="Username:", 
            font=ctk.CTkFont(size=11),
            anchor="w"
        )
        username_label.pack(anchor="w", pady=(4, 2))

        self.username_entry = ctk.CTkEntry(
            inner, 
            placeholder_text="Enter your username", 
            height=36
        )
        self.username_entry.pack(fill="x", pady=(0, 5))

        # Password
        password_label = ctk.CTkLabel(
            inner, 
            text="Password:", 
            font=ctk.CTkFont(size=11),
            anchor="w"
        )
        password_label.pack(anchor="w", pady=(4, 2))

        self.password_entry = ctk.CTkEntry(
            inner, 
            placeholder_text="Enter your password", 
            show="*", 
            height=36
        )
        self.password_entry.pack(fill="x", pady=(0, 8))

        # Login button
        self.login_button = ctk.CTkButton(
            inner, 
            text="Login", 
            command=self.login, 
            height=42, 
            corner_radius=8, 
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.login_button.pack(fill="x", pady=(4, 4))

        
        # Bind Enter key and focus
        self.password_entry.bind("<Return>", lambda e: self.login())
        self.username_entry.bind("<Return>", lambda e: self.password_entry.focus())
        
        # Set focus after widgets are created
        self.after(200, lambda: self.username_entry.focus())
    
    def login(self):
        """Handle login attempt"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if not username or not password:
            messagebox.showerror("Error", "Please enter both username and password")
            return
        
        # Hash the password
        password_hash = self.hash_password(password)
        
        # Check credentials
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, username, role, full_name, email, phone, is_active
            FROM users 
            WHERE username = ? AND password = ?
        ''', (username, password_hash))
        
        user = cursor.fetchone()
        conn.close()
        
        if user and user['is_active']:
            # Update last login
            self.update_last_login(user['id'])
            
            # Create user data dictionary
            user_data = {
                'id': user['id'],
                'username': user['username'],
                'role': user['role'],
                'full_name': user['full_name'],
                'email': user['email'],
                'phone': user['phone']
            }
            
            # Successful login
            self.app.login_success(user_data)
            self.destroy()
        else:
            messagebox.showerror("Login Failed", "Invalid username or password")
            self.password_entry.delete(0, 'end')
            self.password_entry.focus()
    
    def hash_password(self, password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def update_last_login(self, user_id):
        """Update user's last login time"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE users 
            SET last_login = CURRENT_TIMESTAMP 
            WHERE id = ?
        ''', (user_id,))
        
        conn.commit()
        conn.close()
