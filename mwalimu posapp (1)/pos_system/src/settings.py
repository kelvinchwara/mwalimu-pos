import customtkinter as ctk
from tkinter import messagebox, filedialog
import json
import os
import shutil
from datetime import datetime
import sqlite3

class Settings(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent)
        
        self.app = app
        self.db = app.db
        self.config = app.config
        
        # Configure grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # Create UI components
        self.create_header()
        self.create_content()
        
        # Load settings
        self.load_settings()
    
    def create_header(self):
        """Create settings header"""
        header_frame = ctk.CTkFrame(self)
        header_frame.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="Settings",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(side="left", padx=20, pady=15)
    
    def create_content(self):
        """Create settings content with tabs"""
        # Create scrollable frame
        scroll_frame = ctk.CTkScrollableFrame(self, height=500)
        scroll_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))
        
        # General Settings
        self.create_general_settings(scroll_frame)
        
        # Business Settings
        self.create_business_settings(scroll_frame)
        
        # Receipt Settings
        self.create_receipt_settings(scroll_frame)
        
        # Backup & Restore
        self.create_backup_settings(scroll_frame)
        
        # System Settings
        self.create_system_settings(scroll_frame)
    
    def create_general_settings(self, parent):
        """Create general settings section"""
        section_frame = ctk.CTkFrame(parent)
        section_frame.pack(fill="x", padx=10, pady=10)
        
        # Section title
        title_label = ctk.CTkLabel(
            section_frame,
            text="🏢 General Settings",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title_label.pack(pady=(15, 20))
        
        # App title
        title_frame = ctk.CTkFrame(section_frame)
        title_frame.pack(fill="x", padx=20, pady=(0, 15))
        
        title_label = ctk.CTkLabel(title_frame, text="Application Title:")
        title_label.pack(side="left", padx=(20, 10), pady=15)
        
        self.app_title_entry = ctk.CTkEntry(
            title_frame,
            placeholder_text="Enter application title",
            width=300
        )
        self.app_title_entry.pack(side="left", padx=(0, 20), pady=15)
        
        # Low stock threshold
        stock_frame = ctk.CTkFrame(section_frame)
        stock_frame.pack(fill="x", padx=20, pady=(0, 15))
        
        stock_label = ctk.CTkLabel(stock_frame, text="Low Stock Threshold:")
        stock_label.pack(side="left", padx=(20, 10), pady=15)
        
        self.stock_threshold_entry = ctk.CTkEntry(
            stock_frame,
            placeholder_text="Enter threshold",
            width=300
        )
        self.stock_threshold_entry.pack(side="left", padx=(0, 20), pady=15)
        
        # Credit due days
        credit_frame = ctk.CTkFrame(section_frame)
        credit_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        credit_label = ctk.CTkLabel(credit_frame, text="Credit Due Days:")
        credit_label.pack(side="left", padx=(20, 10), pady=15)
        
        self.credit_days_entry = ctk.CTkEntry(
            credit_frame,
            placeholder_text="Enter days",
            width=300
        )
        self.credit_days_entry.pack(side="left", padx=(0, 20), pady=15)
    
    def create_business_settings(self, parent):
        """Create business settings section"""
        section_frame = ctk.CTkFrame(parent)
        section_frame.pack(fill="x", padx=10, pady=10)
        
        # Section title
        title_label = ctk.CTkLabel(
            section_frame,
            text="🏪 Business Information",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title_label.pack(pady=(15, 20))
        
        # Company name
        name_frame = ctk.CTkFrame(section_frame)
        name_frame.pack(fill="x", padx=20, pady=(0, 15))
        
        name_label = ctk.CTkLabel(name_frame, text="Company Name:")
        name_label.pack(side="left", padx=(20, 10), pady=15)
        
        self.company_name_entry = ctk.CTkEntry(
            name_frame,
            placeholder_text="Enter company name",
            width=300
        )
        self.company_name_entry.pack(side="left", padx=(0, 20), pady=15)
        
        # Company address
        address_frame = ctk.CTkFrame(section_frame)
        address_frame.pack(fill="x", padx=20, pady=(0, 15))
        
        address_label = ctk.CTkLabel(address_frame, text="Company Address:")
        address_label.pack(side="left", padx=(20, 10), pady=15)
        
        self.company_address_entry = ctk.CTkEntry(
            address_frame,
            placeholder_text="Enter company address",
            width=300
        )
        self.company_address_entry.pack(side="left", padx=(0, 20), pady=15)
        
        # Company phone
        phone_frame = ctk.CTkFrame(section_frame)
        phone_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        phone_label = ctk.CTkLabel(phone_frame, text="Company Phone:")
        phone_label.pack(side="left", padx=(20, 10), pady=15)
        
        self.company_phone_entry = ctk.CTkEntry(
            phone_frame,
            placeholder_text="Enter company phone",
            width=300
        )
        self.company_phone_entry.pack(side="left", padx=(0, 20), pady=15)
    
    def create_receipt_settings(self, parent):
        """Create receipt settings section"""
        section_frame = ctk.CTkFrame(parent)
        section_frame.pack(fill="x", padx=10, pady=10)
        
        # Section title
        title_label = ctk.CTkLabel(
            section_frame,
            text="🧾 Receipt Settings",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title_label.pack(pady=(15, 20))
        
        # Receipt header
        header_frame = ctk.CTkFrame(section_frame)
        header_frame.pack(fill="x", padx=20, pady=(0, 15))
        
        header_label = ctk.CTkLabel(header_frame, text="Receipt Header:")
        header_label.pack(side="left", padx=(20, 10), pady=15)
        
        self.receipt_header_entry = ctk.CTkEntry(
            header_frame,
            placeholder_text="Enter receipt header",
            width=300
        )
        self.receipt_header_entry.pack(side="left", padx=(0, 20), pady=15)
        
        # Receipt footer
        footer_frame = ctk.CTkFrame(section_frame)
        footer_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        footer_label = ctk.CTkLabel(footer_frame, text="Receipt Footer:")
        footer_label.pack(side="left", padx=(20, 10), pady=15)
        
        self.receipt_footer_entry = ctk.CTkEntry(
            footer_frame,
            placeholder_text="Enter receipt footer",
            width=300
        )
        self.receipt_footer_entry.pack(side="left", padx=(0, 20), pady=15)
    
    def create_backup_settings(self, parent):
        """Create backup and restore settings section"""
        section_frame = ctk.CTkFrame(parent)
        section_frame.pack(fill="x", padx=10, pady=10)
        
        # Section title
        title_label = ctk.CTkLabel(
            section_frame,
            text="💾 Backup & Restore",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title_label.pack(pady=(15, 20))
        
        # Backup button
        backup_frame = ctk.CTkFrame(section_frame)
        backup_frame.pack(fill="x", padx=20, pady=(0, 15))
        
        backup_btn = ctk.CTkButton(
            backup_frame,
            text="📥 Create Backup",
            command=self.create_backup,
            width=150
        )
        backup_btn.pack(side="left", padx=(20, 10), pady=15)
        
        backup_label = ctk.CTkLabel(
            backup_frame,
            text="Create a backup of your database",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        backup_label.pack(side="left", padx=(10, 20), pady=15)
        
        # Restore button
        restore_frame = ctk.CTkFrame(section_frame)
        restore_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        restore_btn = ctk.CTkButton(
            restore_frame,
            text="📤 Restore Backup",
            command=self.restore_backup,
            width=150
        )
        restore_btn.pack(side="left", padx=(20, 10), pady=15)
        
        restore_label = ctk.CTkLabel(
            restore_frame,
            text="Restore database from backup file",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        restore_label.pack(side="left", padx=(10, 20), pady=15)
    
    def create_system_settings(self, parent):
        """Create system settings section"""
        section_frame = ctk.CTkFrame(parent)
        section_frame.pack(fill="x", padx=10, pady=10)
        
        # Section title
        title_label = ctk.CTkLabel(
            section_frame,
            text="⚙️ System Settings",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title_label.pack(pady=(15, 20))
        
        # Save button
        save_btn = ctk.CTkButton(
            section_frame,
            text="💾 Save All Settings",
            command=self.save_settings,
            width=200,
            height=40,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        save_btn.pack(pady=(10, 20))
    
    def load_settings(self):
        """Load settings from database"""
        settings = self.db.load_settings()
        
        # Load general settings
        self.app_title_entry.insert(0, settings.get('app_title', 'SmartPOS'))
        self.stock_threshold_entry.insert(0, settings.get('low_stock_threshold', '10'))
        self.credit_days_entry.insert(0, settings.get('credit_due_days', '14'))
        
        # Load business settings
        self.company_name_entry.insert(0, settings.get('company_name', ''))
        self.company_address_entry.insert(0, settings.get('company_address', ''))
        self.company_phone_entry.insert(0, settings.get('company_phone', ''))
        
        # Load receipt settings
        self.receipt_header_entry.insert(0, settings.get('receipt_header', 'THANK YOU FOR SHOPPING WITH US'))
        self.receipt_footer_entry.insert(0, settings.get('receipt_footer', 'Please come again!'))
    
    def save_settings(self):
        """Save settings to database"""
        try:
            settings = {
                'app_title': self.app_title_entry.get(),
                'low_stock_threshold': self.stock_threshold_entry.get(),
                'credit_due_days': self.credit_days_entry.get(),
                'company_name': self.company_name_entry.get(),
                'company_address': self.company_address_entry.get(),
                'company_phone': self.company_phone_entry.get(),
                'receipt_header': self.receipt_header_entry.get(),
                'receipt_footer': self.receipt_footer_entry.get()
            }
            
            # Save to database
            self.db.save_settings(settings)
            
            # Update app title if changed
            new_title = settings['app_title']
            if hasattr(self.app, 'update_title'):
                self.app.update_title(new_title)
            
            messagebox.showinfo("Success", "Settings saved successfully!")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save settings: {str(e)}")
    
    def create_backup(self):
        """Create database backup"""
        try:
            # Choose backup location
            backup_dir = filedialog.askdirectory(
                title="Select Backup Location",
                initialdir=os.path.expanduser('~')
            )
            
            if not backup_dir:
                return
            
            # Create backup filename
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_filename = f"pos_backup_{timestamp}.db"
            backup_path = os.path.join(backup_dir, backup_filename)
            
            # Copy database file
            db_path = self.db.get_db_path()
            shutil.copy2(db_path, backup_path)
            
            messagebox.showinfo("Success", f"Backup created successfully!\nLocation: {backup_path}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create backup: {str(e)}")
    
    def restore_backup(self):
        """Restore database from backup"""
        if not messagebox.askyesno(
            "Confirm Restore",
            "Restoring from backup will replace all current data.\nThis action cannot be undone.\n\nDo you want to continue?"
        ):
            return
        
        try:
            # Choose backup file
            backup_path = filedialog.askopenfilename(
                title="Select Backup File",
                filetypes=[("Database files", "*.db"), ("All files", "*.*")]
            )
            
            if not backup_path:
                return
            
            # Close current database connection
            # (In a real implementation, you'd need to handle connection management)
            
            # Backup current database
            db_path = self.db.get_db_path()
            current_backup = db_path.replace('.db', '_before_restore.db')
            shutil.copy2(db_path, current_backup)
            
            # Restore from backup
            shutil.copy2(backup_path, db_path)
            
            # Reinitialize database
            self.db.init_database()
            
            messagebox.showinfo(
                "Success", 
                f"Database restored successfully!\nPrevious database backed up as: {current_backup}"
            )
            
            # Refresh application data
            if hasattr(self.app, 'refresh_data'):
                self.app.refresh_data()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to restore backup: {str(e)}")
    
    def refresh_data(self):
        """Refresh data"""
        self.load_settings()