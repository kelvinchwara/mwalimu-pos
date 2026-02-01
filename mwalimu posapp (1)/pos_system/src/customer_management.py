import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime
import sqlite3

class CustomerManagement(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent)
        
        self.app = app
        self.db = app.db
        
        # Current editing customer
        self.editing_customer = None
        
        # Configure grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # Create UI components
        self.create_header()
        self.create_toolbar()
        self.create_content()
        
        # Load data
        self.load_customers()
    
    def create_header(self):
        """Create customer management header"""
        header_frame = ctk.CTkFrame(self)
        header_frame.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="Customer Management",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(side="left", padx=20, pady=15)
        
        # Add customer button
        add_btn = ctk.CTkButton(
            header_frame,
            text="➕ Add Customer",
            command=self.show_add_customer_form,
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
            placeholder_text="Search customers...",
            width=300
        )
        self.search_entry.pack(side="left", padx=5, pady=10)
        self.search_entry.bind("<KeyRelease>", self.on_search)
        
        # Filter by loyalty
        loyalty_label = ctk.CTkLabel(toolbar_frame, text="Loyalty:")
        loyalty_label.pack(side="left", padx=(20, 5), pady=10)
        
        self.loyalty_var = ctk.StringVar(value="All")
        self.loyalty_combo = ctk.CTkComboBox(
            toolbar_frame,
            variable=self.loyalty_var,
            values=["All", "Regular", "VIP", "Premium"],
            width=120
        )
        self.loyalty_combo.pack(side="left", padx=5, pady=10)
        self.loyalty_combo.bind("<<ComboboxSelected>>", self.on_filter_change)
        
        # Refresh button
        refresh_btn = ctk.CTkButton(
            toolbar_frame,
            text="🔄 Refresh",
            command=self.load_customers,
            width=100
        )
        refresh_btn.pack(side="right", padx=20, pady=10)
    
    def create_content(self):
        """Create main content area"""
        # Customers table frame
        table_frame = ctk.CTkFrame(self)
        table_frame.grid(row=2, column=0, sticky="nsew", padx=5, pady=(0, 5))
        table_frame.grid_rowconfigure(1, weight=1)
        
        # Table headers
        headers_frame = ctk.CTkFrame(table_frame)
        headers_frame.grid(row=0, column=0, sticky="ew", padx=5, pady=(5, 2))
        
        headers = ["ID", "Name", "Phone", "Total Purchases", "Loyalty Points", "Status", "Actions"]
        for i, header in enumerate(headers):
            label = ctk.CTkLabel(
                headers_frame,
                text=header,
                font=ctk.CTkFont(size=12, weight="bold"),
                width=130
            )
            label.grid(row=0, column=i, padx=5, pady=5)
        
        # Customers scrollable area
        self.customers_scroll = ctk.CTkScrollableFrame(table_frame, height=400)
        self.customers_scroll.grid(row=1, column=0, sticky="nsew", padx=10, pady=(5, 10))
        
        # Customers container
        self.customers_container = ctk.CTkFrame(self.customers_scroll)
        self.customers_container.pack(fill="both", expand=True)
    
    def load_customers(self):
        """Load customers from database"""
        # Clear existing customers
        for widget in self.customers_container.winfo_children():
            widget.destroy()

        conn = self.db.get_connection()
        cursor = conn.cursor()

        # Get customers with calculated total purchases using phone number as unique identifier
        cursor.execute('''
            SELECT
                c.*,
                COALESCE(SUM(s.total_amount), 0) as calculated_total_purchases
            FROM customers c
            LEFT JOIN sales s ON c.id = s.customer_id
            WHERE c.is_active = 1
            GROUP BY c.id, c.name, c.phone, c.email, c.address,
                     c.total_purchases, c.loyalty_points, c.created_at, c.updated_at
            ORDER BY c.name
        ''')
        customers = cursor.fetchall()
        conn.close()

        # Display customers
        self.customer_widgets = {}
        for i, customer in enumerate(customers):
            self.create_customer_row(customer, i)
    
    def create_customer_row(self, customer, index):
        """Create customer row"""
        row_frame = ctk.CTkFrame(self.customers_container)
        row_frame.pack(fill="x", padx=5, pady=2)
        
        # Determine loyalty tier
        loyalty_tier = self.get_loyalty_tier(customer['loyalty_points'])
        tier_color = self.get_tier_color(loyalty_tier)
        
        # Customer data
        data = [
            str(customer['id']),
            customer['name'],
            customer['phone'] or "N/A",
            f"Ksh {customer['calculated_total_purchases']:,.2f}",
            str(customer['loyalty_points']),
            loyalty_tier
        ]
        
        # Display data
        for i, value in enumerate(data):
            if i == 5:  # Loyalty tier column
                label = ctk.CTkLabel(
                    row_frame,
                    text=value,
                    font=ctk.CTkFont(size=11),
                    text_color=tier_color,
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
        actions_frame.grid(row=0, column=6, padx=5, pady=5)
        
        # View details button
        view_btn = ctk.CTkButton(
            actions_frame,
            text="👁️",
            width=30,
            command=lambda c=customer: self.view_customer_details(c)
        )
        view_btn.pack(side="left", padx=2)
        
        # Edit button
        edit_btn = ctk.CTkButton(
            actions_frame,
            text="✏️",
            width=30,
            command=lambda c=customer: self.edit_customer(c)
        )
        edit_btn.pack(side="left", padx=2)
        
        # Reward button
        reward_btn = ctk.CTkButton(
            actions_frame,
            text="🎁",
            width=30,
            command=lambda c=customer: self.give_reward(c)
        )
        reward_btn.pack(side="left", padx=2)
        
        # Delete button
        delete_btn = ctk.CTkButton(
            actions_frame,
            text="🗑️",
            width=30,
            fg_color="red",
            hover_color="darkred",
            command=lambda c=customer: self.delete_customer(c)
        )
        delete_btn.pack(side="left", padx=2)
        
        # Store reference
        self.customer_widgets[customer['id']] = row_frame
    
    def get_loyalty_tier(self, points):
        """Get loyalty tier based on points"""
        if points >= 1000:
            return "Premium"
        elif points >= 500:
            return "VIP"
        elif points >= 100:
            return "Regular"
        else:
            return "Basic"
    
    def get_tier_color(self, tier):
        """Get tier color"""
        colors = {
            "Premium": "gold",
            "VIP": "purple",
            "Regular": "blue",
            "Basic": "gray"
        }
        return colors.get(tier, "white")
    
    def on_search(self, event):
        """Handle search"""
        search_term = self.search_entry.get().lower()
        
        # Filter customers based on search term
        for widget in self.customers_container.winfo_children():
            widget.pack(fill="x", padx=5, pady=2)
    
    def on_filter_change(self, event):
        """Handle filter changes"""
        # Filter customers based on loyalty tier
        self.load_customers()
    
    def show_add_customer_form(self):
        """Show add customer form"""
        self.editing_customer = None
        self.show_customer_form()
    
    def edit_customer(self, customer):
        """Edit customer"""
        self.editing_customer = customer
        self.show_customer_form()
    
    def show_customer_form(self):
        """Show customer add/edit form"""
        # Create form window
        form_window = ctk.CTkToplevel(self)
        form_window.title("Add/Edit Customer")
        form_window.geometry("500x400")
        form_window.transient(self.winfo_toplevel())
        form_window.grab_set()
        
        # Form frame
        form_frame = ctk.CTkFrame(form_window)
        form_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Title
        title = "Edit Customer" if self.editing_customer else "Add New Customer"
        title_label = ctk.CTkLabel(
            form_frame,
            text=title,
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title_label.pack(pady=(20, 30))
        
        # Customer name
        name_label = ctk.CTkLabel(form_frame, text="Customer Name:")
        name_label.pack(anchor="w", padx=(20, 0), pady=(10, 5))
        
        name_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Enter customer name",
            width=400
        )
        name_entry.pack(pady=(0, 15), padx=20)
        
        # Phone number
        phone_label = ctk.CTkLabel(form_frame, text="Phone Number:")
        phone_label.pack(anchor="w", padx=(20, 0), pady=(10, 5))
        
        phone_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Enter phone number",
            width=400
        )
        phone_entry.pack(pady=(0, 15), padx=20)
        
        # Email
        email_label = ctk.CTkLabel(form_frame, text="Email (Optional):")
        email_label.pack(anchor="w", padx=(20, 0), pady=(10, 5))
        
        email_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Enter email address",
            width=400
        )
        email_entry.pack(pady=(0, 15), padx=20)
        
        # Address
        address_label = ctk.CTkLabel(form_frame, text="Address (Optional):")
        address_label.pack(anchor="w", padx=(20, 0), pady=(10, 5))
        
        address_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Enter address",
            width=400
        )
        address_entry.pack(pady=(0, 20), padx=20)
        
        # Buttons
        button_frame = ctk.CTkFrame(form_frame)
        button_frame.pack(pady=(20, 20))
        
        save_btn = ctk.CTkButton(
            button_frame,
            text="Save",
            command=lambda: self.save_customer(
                name_entry.get(),
                phone_entry.get(),
                email_entry.get(),
                address_entry.get(),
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
        if self.editing_customer:
            name_entry.insert(0, self.editing_customer['name'])
            if self.editing_customer['phone']:
                phone_entry.insert(0, self.editing_customer['phone'])
            if self.editing_customer['email']:
                email_entry.insert(0, self.editing_customer['email'])
            if self.editing_customer['address']:
                address_entry.insert(0, self.editing_customer['address'])
    
    def save_customer(self, name, phone, email, address, window):
        """Save customer to database"""
        # Validate inputs
        if not name:
            messagebox.showerror("Error", "Customer name is required")
            return
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            if self.editing_customer:
                # Update existing customer
                cursor.execute('''
                    UPDATE customers SET 
                        name = ?, phone = ?, email = ?, address = ?, 
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                ''', (name, phone, email, address, self.editing_customer['id']))
            else:
                # Insert new customer
                cursor.execute('''
                    INSERT INTO customers (name, phone, email, address)
                    VALUES (?, ?, ?, ?)
                ''', (name, phone, email, address))
            
            conn.commit()
            
            # Refresh customers list
            self.load_customers()
            
            # Close form
            window.destroy()
            
            # Show success message
            action = "updated" if self.editing_customer else "added"
            messagebox.showinfo("Success", f"Customer {action} successfully")
            
        except Exception as e:
            conn.rollback()
            messagebox.showerror("Error", f"Failed to save customer: {str(e)}")
        finally:
            conn.close()
    
    def view_customer_details(self, customer):
        """View customer details"""
        details_window = ctk.CTkToplevel(self)
        details_window.title(f"Customer Details - {customer['name']}")
        details_window.geometry("600x500")
        details_window.transient(self.winfo_toplevel())
        details_window.grab_set()
        
        # Details frame
        details_frame = ctk.CTkFrame(details_window)
        details_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Title
        title_label = ctk.CTkLabel(
            details_frame,
            text=f"Customer Details - {customer['name']}",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title_label.pack(pady=(20, 30))
        
        # Customer information
        info_frame = ctk.CTkFrame(details_frame)
        info_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        info_data = [
            ("Customer ID:", str(customer['id'])),
            ("Name:", customer['name']),
            ("Phone:", customer['phone'] or "N/A"),
            ("Email:", customer['email'] or "N/A"),
            ("Address:", customer['address'] or "N/A"),
            ("Total Purchases:", f"Ksh {customer['calculated_total_purchases']:,.2f}"),
            ("Loyalty Points:", str(customer['loyalty_points'])),
            ("Loyalty Tier:", self.get_loyalty_tier(customer['loyalty_points'])),
            ("Member Since:", customer['created_at'].split()[0])
        ]
        
        for label, value in info_data:
            row_frame = ctk.CTkFrame(info_frame)
            row_frame.pack(fill="x", padx=10, pady=5)
            
            label_widget = ctk.CTkLabel(row_frame, text=label, width=150, anchor="w")
            label_widget.pack(side="left", padx=10, pady=5)
            
            value_widget = ctk.CTkLabel(row_frame, text=value, anchor="w")
            value_widget.pack(side="left", padx=10, pady=5)
        
        # Purchase history label
        history_label = ctk.CTkLabel(
            details_frame,
            text="Recent Purchase History:",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        history_label.pack(anchor="w", padx=20, pady=(10, 5))
        
        # Purchase history
        history_frame = ctk.CTkScrollableFrame(details_frame, height=150)
        history_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Load purchase history
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT s.*, COUNT(si.id) as item_count
            FROM sales s
            LEFT JOIN sale_items si ON s.id = si.sale_id
            WHERE s.customer_id = ?
            GROUP BY s.id
            ORDER BY s.sale_date DESC
            LIMIT 10
        ''', (customer['id'],))
        purchases = cursor.fetchall()
        conn.close()
        
        if purchases:
            for purchase in purchases:
                purchase_frame = ctk.CTkFrame(history_frame)
                purchase_frame.pack(fill="x", padx=10, pady=5)
                
                date_label = ctk.CTkLabel(
                    purchase_frame,
                    text=purchase['sale_date'],
                    width=150,
                    anchor="w"
                )
                date_label.pack(side="left", padx=10, pady=5)
                
                receipt_label = ctk.CTkLabel(
                    purchase_frame,
                    text=purchase['receipt_number'] or "N/A",
                    width=150,
                    anchor="w"
                )
                receipt_label.pack(side="left", padx=10, pady=5)
                
                amount_label = ctk.CTkLabel(
                    purchase_frame,
            text=f"Ksh {purchase['total_amount']:.2f}",
                    width=100,
                    anchor="w"
                )
                amount_label.pack(side="left", padx=10, pady=5)
                
                items_label = ctk.CTkLabel(
                    purchase_frame,
                    text=f"{purchase['item_count']} items",
                    width=80,
                    anchor="w"
                )
                items_label.pack(side="left", padx=10, pady=5)
        else:
            no_history_label = ctk.CTkLabel(
                history_frame,
                text="No purchase history found",
                font=ctk.CTkFont(size=12),
                text_color="gray"
            )
            no_history_label.pack(pady=20)
        
        # Close button
        close_btn = ctk.CTkButton(
            details_frame,
            text="Close",
            command=details_window.destroy,
            width=100
        )
        close_btn.pack(pady=20)
    
    def give_reward(self, customer):
        """Give reward to customer"""
        reward_window = ctk.CTkToplevel(self)
        reward_window.title(f"Reward Customer - {customer['name']}")
        reward_window.geometry("400x300")
        reward_window.transient(self.winfo_toplevel())
        reward_window.grab_set()
        
        # Reward frame
        reward_frame = ctk.CTkFrame(reward_window)
        reward_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Title
        title_label = ctk.CTkLabel(
            reward_frame,
            text=f"Reward {customer['name']}",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(pady=(20, 20))
        
        # Current points
        points_label = ctk.CTkLabel(
            reward_frame,
            text=f"Current Loyalty Points: {customer['loyalty_points']}",
            font=ctk.CTkFont(size=14)
        )
        points_label.pack(pady=(0, 20))
        
        # Points to add
        add_label = ctk.CTkLabel(reward_frame, text="Points to Add:")
        add_label.pack(anchor="w", padx=(20, 0), pady=(10, 5))
        
        points_entry = ctk.CTkEntry(
            reward_frame,
            placeholder_text="Enter points",
            width=300
        )
        points_entry.pack(pady=(0, 20), padx=20)
        points_entry.focus()
        
        # Reason
        reason_label = ctk.CTkLabel(reward_frame, text="Reason (Optional):")
        reason_label.pack(anchor="w", padx=(20, 0), pady=(10, 5))
        
        reason_text = ctk.CTkTextbox(reward_frame, height=60, width=300)
        reason_text.pack(pady=(0, 20), padx=20)
        
        # Buttons
        button_frame = ctk.CTkFrame(reward_frame)
        button_frame.pack(pady=(20, 20))
        
        def add_points():
            try:
                points = int(points_entry.get())
                if points <= 0:
                    messagebox.showerror("Error", "Points must be greater than 0")
                    return
                
                # Update customer points
                conn = self.db.get_connection()
                cursor = conn.cursor()
                
                cursor.execute('''
                    UPDATE customers 
                    SET loyalty_points = loyalty_points + ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                ''', (points, customer['id']))
                
                conn.commit()
                conn.close()
                
                # Refresh customers
                self.load_customers()
                
                # Close window
                reward_window.destroy()
                
                messagebox.showinfo("Success", f"Added {points} loyalty points to {customer['name']}")
                
            except ValueError:
                messagebox.showerror("Error", "Invalid points value")
        
        add_btn = ctk.CTkButton(
            button_frame,
            text="Add Points",
            command=add_points,
            width=120
        )
        add_btn.pack(side="left", padx=10, pady=10)
        
        cancel_btn = ctk.CTkButton(
            button_frame,
            text="Cancel",
            command=reward_window.destroy,
            width=120
        )
        cancel_btn.pack(side="left", padx=10, pady=10)
    
    def delete_customer(self, customer):
        """Delete customer"""
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete '{customer['name']}'?"):
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            try:
                # Soft delete (set is_active to 0)
                cursor.execute('''
                    UPDATE customers SET is_active = 0, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                ''', (customer['id'],))
                
                conn.commit()
                
                # Refresh customers list
                self.load_customers()
                
                messagebox.showinfo("Success", "Customer deleted successfully")
                
            except Exception as e:
                conn.rollback()
                messagebox.showerror("Error", f"Failed to delete customer: {str(e)}")
            finally:
                conn.close()
    
    def refresh_data(self):
        """Refresh data"""
        self.load_customers()