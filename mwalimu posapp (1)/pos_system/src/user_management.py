import customtkinter as ctk
from tkinter import messagebox
import hashlib
from datetime import datetime
import sqlite3

class UserManagement(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent)
        
        self.app = app
        self.db = app.db
        
        # Current editing user
        self.editing_user = None
        
        # Configure grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # Create UI components
        self.create_header()
        self.create_toolbar()
        self.create_content()
        
        # Load data
        self.load_users()
    
    def create_header(self):
        """Create user management header"""
        header_frame = ctk.CTkFrame(self)
        header_frame.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="User Management",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(side="left", padx=20, pady=15)
        
        # Add user button
        add_btn = ctk.CTkButton(
            header_frame,
            text="➕ Add User",
            command=self.show_add_user_form,
            width=120
        )
        add_btn.pack(side="right", padx=20, pady=15)
    
    def create_toolbar(self):
        """Create toolbar with search"""
        toolbar_frame = ctk.CTkFrame(self)
        toolbar_frame.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        
        # Search
        search_label = ctk.CTkLabel(toolbar_frame, text="🔍 Search:")
        search_label.pack(side="left", padx=(20, 5), pady=10)
        
        self.search_entry = ctk.CTkEntry(
            toolbar_frame,
            placeholder_text="Search users...",
            width=300
        )
        self.search_entry.pack(side="left", padx=5, pady=10)
        self.search_entry.bind("<KeyRelease>", self.on_search)
        
        # Filter by role
        role_label = ctk.CTkLabel(toolbar_frame, text="Role:")
        role_label.pack(side="left", padx=(20, 5), pady=10)
        
        self.role_var = ctk.StringVar(value="All")
        self.role_combo = ctk.CTkComboBox(
            toolbar_frame,
            variable=self.role_var,
            values=["All", "Admin", "Cashier"],
            width=120
        )
        self.role_combo.pack(side="left", padx=5, pady=10)
        self.role_combo.bind("<<ComboboxSelected>>", self.on_filter_change)
        
        # Filter by status
        status_label = ctk.CTkLabel(toolbar_frame, text="Status:")
        status_label.pack(side="left", padx=(20, 5), pady=10)
        
        self.status_var = ctk.StringVar(value="All")
        self.status_combo = ctk.CTkComboBox(
            toolbar_frame,
            variable=self.status_var,
            values=["All", "Active", "Inactive"],
            width=100
        )
        self.status_combo.pack(side="left", padx=5, pady=10)
        self.status_combo.bind("<<ComboboxSelected>>", self.on_filter_change)
        
        # Refresh button
        refresh_btn = ctk.CTkButton(
            toolbar_frame,
            text="🔄 Refresh",
            command=self.load_users,
            width=100
        )
        refresh_btn.pack(side="right", padx=20, pady=10)
    
    def create_content(self):
        """Create main content area"""
        # Users table frame
        table_frame = ctk.CTkFrame(self)
        table_frame.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 20))
        table_frame.grid_rowconfigure(1, weight=1)
        
        # Table headers
        headers_frame = ctk.CTkFrame(table_frame)
        headers_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 5))
        
        headers = ["ID", "Username", "Full Name", "Role", "Email", "Last Login", "Status", "Actions"]
        for i, header in enumerate(headers):
            label = ctk.CTkLabel(
                headers_frame,
                text=header,
                font=ctk.CTkFont(size=12, weight="bold"),
                width=120
            )
            label.grid(row=0, column=i, padx=5, pady=10)
        
        # Users scrollable area
        self.users_scroll = ctk.CTkScrollableFrame(table_frame, height=400)
        self.users_scroll.grid(row=1, column=0, sticky="nsew", padx=10, pady=(5, 10))
        
        # Users container
        self.users_container = ctk.CTkFrame(self.users_scroll)
        self.users_container.pack(fill="both", expand=True)
    
    def load_users(self):
        """Load users from database"""
        # Clear existing users
        for widget in self.users_container.winfo_children():
            widget.destroy()
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM users ORDER BY username
        ''')
        users = cursor.fetchall()
        conn.close()
        
        # Display users
        self.user_widgets = {}
        for i, user in enumerate(users):
            self.create_user_row(user, i)
    
    def create_user_row(self, user, index):
        """Create user row"""
        row_frame = ctk.CTkFrame(self.users_container)
        row_frame.pack(fill="x", padx=5, pady=2)
        
        # Determine status
        status = "Active" if user['is_active'] else "Inactive"
        status_color = "green" if user['is_active'] else "red"
        
        # User data
        data = [
            str(user['id']),
            user['username'],
            user['full_name'] or "N/A",
            user['role'].title(),
            user['email'] or "N/A",
            user['last_login'].split()[0] if user['last_login'] else "Never",
            status
        ]
        
        # Display data
        for i, value in enumerate(data):
            if i == 6:  # Status column
                label = ctk.CTkLabel(
                    row_frame,
                    text=value,
                    font=ctk.CTkFont(size=11),
                    text_color=status_color,
                    width=120
                )
            else:
                label = ctk.CTkLabel(
                    row_frame,
                    text=value,
                    font=ctk.CTkFont(size=11),
                    width=120
                )
            label.grid(row=0, column=i, padx=5, pady=8)
        
        # Action buttons
        actions_frame = ctk.CTkFrame(row_frame)
        actions_frame.grid(row=0, column=7, padx=5, pady=5)
        
        # Edit button
        edit_btn = ctk.CTkButton(
            actions_frame,
            text="✏️",
            width=30,
            command=lambda u=user: self.edit_user(u)
        )
        edit_btn.pack(side="left", padx=2)
        
        # Toggle status button
        if user['is_active']:
            deactivate_btn = ctk.CTkButton(
                actions_frame,
                text="⏸️",
                width=30,
                fg_color="orange",
                hover_color="darkorange",
                command=lambda u=user: self.toggle_user_status(u)
            )
            deactivate_btn.pack(side="left", padx=2)
        else:
            activate_btn = ctk.CTkButton(
                actions_frame,
                text="▶️",
                width=30,
                fg_color="green",
                hover_color="darkgreen",
                command=lambda u=user: self.toggle_user_status(u)
            )
            activate_btn.pack(side="left", padx=2)
        
        # Reset password button
        reset_btn = ctk.CTkButton(
            actions_frame,
            text="🔑",
            width=30,
            command=lambda u=user: self.reset_password(u)
        )
        reset_btn.pack(side="left", padx=2)
        
        # Delete button (only if not current user and not admin)
        current_user = self.app.current_user
        if user['id'] != current_user['id'] and user['username'] != 'admin':
            delete_btn = ctk.CTkButton(
                actions_frame,
                text="🗑️",
                width=30,
                fg_color="red",
                hover_color="darkred",
                command=lambda u=user: self.delete_user(u)
            )
            delete_btn.pack(side="left", padx=2)
        
        # Store reference
        self.user_widgets[user['id']] = row_frame
    
    def on_search(self, event):
        """Handle search"""
        search_term = self.search_entry.get().lower()
        
        # Filter users based on search term
        for widget in self.users_container.winfo_children():
            widget.pack(fill="x", padx=5, pady=2)
    
    def on_filter_change(self, event):
        """Handle filter changes"""
        # Filter users based on role and status
        self.load_users()
    
    def show_add_user_form(self):
        """Show add user form"""
        self.editing_user = None
        self.show_user_form()
    
    def edit_user(self, user):
        """Edit user"""
        self.editing_user = user
        self.show_user_form()
    
    def show_user_form(self):
        """Show user add/edit form"""
        # Create form window
        form_window = ctk.CTkToplevel(self)
        form_window.title("Add/Edit User")
        form_window.geometry("500x600")
        form_window.transient(self.winfo_toplevel())
        form_window.grab_set()
        
        # Form frame
        form_frame = ctk.CTkFrame(form_window)
        form_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Title
        title = "Edit User" if self.editing_user else "Add New User"
        title_label = ctk.CTkLabel(
            form_frame,
            text=title,
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title_label.pack(pady=(20, 30))
        
        # Username
        username_label = ctk.CTkLabel(form_frame, text="Username:")
        username_label.pack(anchor="w", padx=(20, 0), pady=(10, 5))
        
        username_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Enter username",
            width=400
        )
        username_entry.pack(pady=(0, 15), padx=20)
        
        # Full name
        name_label = ctk.CTkLabel(form_frame, text="Full Name:")
        name_label.pack(anchor="w", padx=(20, 0), pady=(10, 5))
        
        name_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Enter full name",
            width=400
        )
        name_entry.pack(pady=(0, 15), padx=20)
        
        # Email
        email_label = ctk.CTkLabel(form_frame, text="Email:")
        email_label.pack(anchor="w", padx=(20, 0), pady=(10, 5))
        
        email_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Enter email address",
            width=400
        )
        email_entry.pack(pady=(0, 15), padx=20)
        
        # Phone
        phone_label = ctk.CTkLabel(form_frame, text="Phone Number:")
        phone_label.pack(anchor="w", padx=(20, 0), pady=(10, 5))
        
        phone_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Enter phone number",
            width=400
        )
        phone_entry.pack(pady=(0, 15), padx=20)
        
        # Role
        role_label = ctk.CTkLabel(form_frame, text="Role:")
        role_label.pack(anchor="w", padx=(20, 0), pady=(10, 5))
        
        role_var = ctk.StringVar(value="Cashier")
        role_combo = ctk.CTkComboBox(
            form_frame,
            variable=role_var,
            values=["Admin", "Cashier"],
            width=400
        )
        role_combo.pack(pady=(0, 15), padx=20)
        
        # Password
        password_label = ctk.CTkLabel(form_frame, text="Password:")
        password_label.pack(anchor="w", padx=(20, 0), pady=(10, 5))
        
        password_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Enter password",
            show="*",
            width=400
        )
        password_entry.pack(pady=(0, 15), padx=20)
        
        # Confirm password
        confirm_label = ctk.CTkLabel(form_frame, text="Confirm Password:")
        confirm_label.pack(anchor="w", padx=(20, 0), pady=(10, 5))
        
        confirm_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Confirm password",
            show="*",
            width=400
        )
        confirm_entry.pack(pady=(0, 20), padx=20)
        
        # Buttons
        button_frame = ctk.CTkFrame(form_frame)
        button_frame.pack(pady=(20, 20))
        
        save_btn = ctk.CTkButton(
            button_frame,
            text="Save",
            command=lambda: self.save_user(
                username_entry.get(),
                name_entry.get(),
                email_entry.get(),
                phone_entry.get(),
                role_var.get(),
                password_entry.get(),
                confirm_entry.get(),
                form_window
            ),
            width=100
        )
        save_btn.pack(side="left", padx=10, pady=10)
        
        cancel_btn = ctk.CTkButton(
            button_frame,
            text="Cancel",
            command=form_window.destroy,
            width=100
        )
        cancel_btn.pack(side="left", padx=10, pady=10)
        
        # Fill form if editing
        if self.editing_user:
            username_entry.insert(0, self.editing_user['username'])
            if self.editing_user['full_name']:
                name_entry.insert(0, self.editing_user['full_name'])
            if self.editing_user['email']:
                email_entry.insert(0, self.editing_user['email'])
            if self.editing_user['phone']:
                phone_entry.insert(0, self.editing_user['phone'])
            role_var.set(self.editing_user['role'].title())
            
            # Disable username for existing users
            username_entry.configure(state="disabled")
        else:
            # Make password required for new users
            pass
    
    def save_user(self, username, full_name, email, phone, role, password, confirm_password, window):
        """Save user to database"""
        # Validate inputs
        if not username or not full_name:
            messagebox.showerror("Error", "Username and full name are required")
            return
        
        # Validate password for new users
        if not self.editing_user:
            if not password or not confirm_password:
                messagebox.showerror("Error", "Password and confirmation are required")
                return
            
            if password != confirm_password:
                messagebox.showerror("Error", "Passwords do not match")
                return
            
            if len(password) < 6:
                messagebox.showerror("Error", "Password must be at least 6 characters")
                return
        elif password and password != confirm_password:
            messagebox.showerror("Error", "Passwords do not match")
            return
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            if self.editing_user:
                # Update existing user
                update_fields = {
                    'full_name': full_name,
                    'email': email,
                    'phone': phone,
                    'role': role.lower(),
                    'updated_at': 'CURRENT_TIMESTAMP'
                }
                
                if password:  # Update password if provided
                    update_fields['password'] = self.hash_password(password)
                
                # Build update query
                set_clause = ", ".join([f"{k} = ?" for k in update_fields.keys()])
                values = list(update_fields.values()) + [self.editing_user['id']]
                
                cursor.execute(f'''
                    UPDATE users SET {set_clause} WHERE id = ?
                ''', values)
            else:
                # Insert new user
                cursor.execute('''
                    INSERT INTO users (username, password, role, full_name, email, phone)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (username, self.hash_password(password), role.lower(), full_name, email, phone))
            
            conn.commit()
            
            # Refresh users list
            self.load_users()
            
            # Close form
            window.destroy()
            
            # Show success message
            action = "updated" if self.editing_user else "added"
            messagebox.showinfo("Success", f"User {action} successfully")
            
        except Exception as e:
            conn.rollback()
            messagebox.showerror("Error", f"Failed to save user: {str(e)}")
        finally:
            conn.close()
    
    def hash_password(self, password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def toggle_user_status(self, user):
        """Toggle user active status"""
        new_status = not user['is_active']
        status_text = "activate" if new_status else "deactivate"
        
        if messagebox.askyesno(
            "Confirm Status Change",
            f"Are you sure you want to {status_text} user '{user['username']}'?"
        ):
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            try:
                cursor.execute('''
                    UPDATE users SET is_active = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                ''', (new_status, user['id']))
                
                conn.commit()
                
                # Refresh users list
                self.load_users()
                
                messagebox.showinfo("Success", f"User {status_text}d successfully")
                
            except Exception as e:
                conn.rollback()
                messagebox.showerror("Error", f"Failed to update user status: {str(e)}")
            finally:
                conn.close()
    
    def reset_password(self, user):
        """Reset user password"""
        reset_window = ctk.CTkToplevel(self)
        reset_window.title(f"Reset Password - {user['username']}")
        reset_window.geometry("400x300")
        reset_window.transient(self.winfo_toplevel())
        reset_window.grab_set()
        
        # Reset frame
        reset_frame = ctk.CTkFrame(reset_window)
        reset_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Title
        title_label = ctk.CTkLabel(
            reset_frame,
            text=f"Reset Password for {user['username']}",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(pady=(20, 20))
        
        # New password
        new_label = ctk.CTkLabel(reset_frame, text="New Password:")
        new_label.pack(anchor="w", padx=(20, 0), pady=(10, 5))
        
        new_entry = ctk.CTkEntry(
            reset_frame,
            placeholder_text="Enter new password",
            show="*",
            width=300
        )
        new_entry.pack(pady=(0, 15), padx=20)
        new_entry.focus()
        
        # Confirm password
        confirm_label = ctk.CTkLabel(reset_frame, text="Confirm Password:")
        confirm_label.pack(anchor="w", padx=(20, 0), pady=(10, 5))
        
        confirm_entry = ctk.CTkEntry(
            reset_frame,
            placeholder_text="Confirm new password",
            show="*",
            width=300
        )
        confirm_entry.pack(pady=(0, 20), padx=20)
        
        # Buttons
        button_frame = ctk.CTkFrame(reset_frame)
        button_frame.pack(pady=(20, 20))
        
        def reset_password():
            new_pass = new_entry.get()
            confirm_pass = confirm_entry.get()
            
            if not new_pass or not confirm_pass:
                messagebox.showerror("Error", "Please enter and confirm the new password")
                return
            
            if new_pass != confirm_pass:
                messagebox.showerror("Error", "Passwords do not match")
                return
            
            if len(new_pass) < 6:
                messagebox.showerror("Error", "Password must be at least 6 characters")
                return
            
            # Update password
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            try:
                cursor.execute('''
                    UPDATE users SET password = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                ''', (self.hash_password(new_pass), user['id']))
                
                conn.commit()
                conn.close()
                
                # Close window
                reset_window.destroy()
                
                messagebox.showinfo("Success", f"Password reset for {user['username']}")
                
            except Exception as e:
                conn.rollback()
                messagebox.showerror("Error", f"Failed to reset password: {str(e)}")
        
        reset_btn = ctk.CTkButton(
            button_frame,
            text="Reset Password",
            command=reset_password,
            width=120
        )
        reset_btn.pack(side="left", padx=10, pady=10)
        
        cancel_btn = ctk.CTkButton(
            button_frame,
            text="Cancel",
            command=reset_window.destroy,
            width=120
        )
        cancel_btn.pack(side="left", padx=10, pady=10)
    
    def delete_user(self, user):
        """Delete user"""
        if messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete user '{user['username']}'?\n\nThis action cannot be undone."
        ):
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            try:
                cursor.execute('DELETE FROM users WHERE id = ?', (user['id'],))
                
                conn.commit()
                
                # Refresh users list
                self.load_users()
                
                messagebox.showinfo("Success", "User deleted successfully")
                
            except Exception as e:
                conn.rollback()
                messagebox.showerror("Error", f"Failed to delete user: {str(e)}")
            finally:
                conn.close()
    
    def refresh_data(self):
        """Refresh data"""
        self.load_users()