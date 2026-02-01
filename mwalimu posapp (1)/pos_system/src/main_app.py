import customtkinter as ctk
from tkinter import messagebox
from dashboard import Dashboard
from point_of_sale import PointOfSale
from inventory import Inventory
from credits import Credits
from reports import Reports
from settings import Settings
from notifications import Notifications
from customer_management import CustomerManagement
from user_management import UserManagement

class MainApplication:
    def __init__(self, root, app):
        self.root = root
        self.app = app
        self.config = app.config
        self.db = app.db
        self.current_user = app.current_user
        
        # Create main container
        self.create_main_container()
        
        # Create navigation
        self.create_navigation()
        
        # Create content area
        self.create_content_area()
        
        # Load default page
        self.show_page("dashboard")
        
        # Update user info
        self.update_user_info()
    
    def create_main_container(self):
        """Create main container frames"""
        # Main container
        self.main_frame = ctk.CTkFrame(self.root)
        self.main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Configure grid weights
        self.main_frame.grid_columnconfigure(1, weight=1)
        self.main_frame.grid_rowconfigure(0, weight=1)
    
    def create_navigation(self):
        """Create navigation sidebar"""
        # Navigation frame
        self.nav_frame = ctk.CTkFrame(self.main_frame, width=250, border_width=1, border_color="gray70")
        self.nav_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        self.nav_frame.grid_propagate(False)
        
        # App title (editable)
        settings = self.db.load_settings()
        app_title = settings.get('app_title', 'SmartPOS')
        
        self.title_label = ctk.CTkLabel(
            self.nav_frame,
            text=app_title,
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.title_label.pack(pady=(20, 30))
        
        # Navigation buttons
        self.nav_buttons = {}
        
        # Define navigation items
        nav_items = [
            ("dashboard", "📊 Dashboard"),
            ("pos", "💳 Point of Sale"),
            ("inventory", "📦 Inventory"),
            ("credits", "💰 Credits"),
            ("reports", "📈 Reports"),
            ("customers", "👥 Customers"),
            ("users", "👤 Users"),
            ("notifications", "🔔 Notifications"),
            ("settings", "⚙️ Settings"),
            ("logout", "🚪 Logout")
        ]
        
        for key, text in nav_items:
            if key == "logout":
                btn = ctk.CTkButton(
                    self.nav_frame,
                    text=text,
                    command=self.logout,
                    fg_color="transparent",
                    text_color=("gray10", "gray90"),
                    hover_color=("gray70", "gray30"),
                    border_width=1,
                    border_color="gray70"
                )
                btn.pack(side="bottom", fill="x", padx=20, pady=(10, 20))
            else:
                btn = ctk.CTkButton(
                    self.nav_frame,
                    text=text,
                    command=lambda k=key: self.show_page(k),
                    anchor="w",
                    height=40,
                    border_width=1,
                    border_color="white"
                )
                btn.pack(fill="x", padx=20, pady=5)
                self.nav_buttons[key] = btn
        
        # User info at bottom
        self.user_frame = ctk.CTkFrame(self.nav_frame)
        self.user_frame.pack(side="bottom", fill="x", padx=20, pady=(10, 20))
        
        self.user_label = ctk.CTkLabel(
            self.user_frame,
            text="",
            font=ctk.CTkFont(size=12)
        )
        self.user_label.pack(pady=10)
    
    def create_content_area(self):
        """Create content area"""
        # Content frame
        self.content_frame = ctk.CTkFrame(self.main_frame)
        self.content_frame.grid(row=0, column=1, sticky="nsew")
        
        # Current page reference
        self.current_page = None
        self.pages = {}
    
    def show_page(self, page_name):
        """Show specified page"""
        # Hide current page
        if self.current_page:
            self.current_page.pack_forget()
        
        # Create or show page
        if page_name == "dashboard":
            if "dashboard" not in self.pages:
                self.pages["dashboard"] = Dashboard(self.content_frame, self)
            self.current_page = self.pages["dashboard"]
        elif page_name == "pos":
            if "pos" not in self.pages:
                self.pages["pos"] = PointOfSale(self.content_frame, self)
            self.current_page = self.pages["pos"]
        elif page_name == "inventory":
            if "inventory" not in self.pages:
                self.pages["inventory"] = Inventory(self.content_frame, self)
            self.current_page = self.pages["inventory"]
        elif page_name == "credits":
            if "credits" not in self.pages:
                self.pages["credits"] = Credits(self.content_frame, self)
            self.current_page = self.pages["credits"]
        elif page_name == "reports":
            if "reports" not in self.pages:
                self.pages["reports"] = Reports(self.content_frame, self)
            self.current_page = self.pages["reports"]
        elif page_name == "customers":
            if "customers" not in self.pages:
                self.pages["customers"] = CustomerManagement(self.content_frame, self)
            self.current_page = self.pages["customers"]
        elif page_name == "users":
            if "users" not in self.pages:
                self.pages["users"] = UserManagement(self.content_frame, self)
            self.current_page = self.pages["users"]
        elif page_name == "notifications":
            if "notifications" not in self.pages:
                self.pages["notifications"] = Notifications(self.content_frame, self)
            self.current_page = self.pages["notifications"]
        elif page_name == "settings":
            if "settings" not in self.pages:
                self.pages["settings"] = Settings(self.content_frame, self)
            self.current_page = self.pages["settings"]
        
        # Show the page
        if self.current_page:
            self.current_page.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Update button colors
        self.update_nav_buttons(page_name)
    
    def update_nav_buttons(self, active_page):
        """Update navigation button colors"""
        for key, btn in self.nav_buttons.items():
            if key == active_page:
                btn.configure(fg_color=("gray75", "gray25"))
            else:
                btn.configure(fg_color="transparent")
    
    def update_user_info(self):
        """Update user information display"""
        if self.current_user:
            user_text = f"{self.current_user['full_name'] or self.current_user['username']}\n"
            user_text += f"Role: {self.current_user['role'].title()}"
            self.user_label.configure(text=user_text)
    
    def logout(self):
        """Handle logout"""
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.app.logout()
    
    def refresh_data(self):
        """Refresh current page data"""
        if self.current_page and hasattr(self.current_page, 'refresh_data'):
            self.current_page.refresh_data()
    
    def update_title(self, new_title):
        """Update application title"""
        self.title_label.configure(text=new_title)
        # Save to settings
        settings = self.db.load_settings()
        settings['app_title'] = new_title
        self.db.save_settings(settings)