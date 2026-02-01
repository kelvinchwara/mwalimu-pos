import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime, timedelta
import sqlite3

class Inventory(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent)
        
        self.app = app
        self.db = app.db
        
        # Current editing product
        self.editing_product = None
        
        # Configure grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # Create UI components
        self.create_header()
        self.create_toolbar()
        self.create_content()
        
        # Load data
        self.load_products()
    
    def create_header(self):
        """Create inventory header"""
        header_frame = ctk.CTkFrame(self)
        header_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="Inventory Management",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(side="left", padx=10, pady=7)
        
        # Add product button
        add_btn = ctk.CTkButton(
            header_frame,
            text="➕ Add Product",
            command=self.show_add_product_form,
            width=120
        )
        add_btn.pack(side="right", padx=10, pady=7)
    
    def create_toolbar(self):
        """Create toolbar with search and filters"""
        toolbar_frame = ctk.CTkFrame(self)
        toolbar_frame.grid(row=1, column=0, sticky="ew", pady=(0, 5))
        
        # Search
        search_label = ctk.CTkLabel(toolbar_frame, text="🔍 Search:")
        search_label.pack(side="left", padx=(10, 2), pady=5)
        
        self.search_entry = ctk.CTkEntry(
            toolbar_frame,
            placeholder_text="Search products...",
            width=300
        )
        self.search_entry.pack(side="left", padx=2, pady=5)
        self.search_entry.bind("<KeyRelease>", self.on_search)
        
        # Category filter
        category_label = ctk.CTkLabel(toolbar_frame, text="Category:")
        category_label.pack(side="left", padx=(10, 2), pady=5)
        
        self.category_var = ctk.StringVar(value="All Categories")
        self.category_combo = ctk.CTkComboBox(
            toolbar_frame,
            variable=self.category_var,
            values=["All Categories"],
            width=150
        )
        self.category_combo.pack(side="left", padx=2, pady=5)
        self.category_combo.bind("<<ComboboxSelected>>", self.on_category_filter)
        
        # Stock filter
        stock_label = ctk.CTkLabel(toolbar_frame, text="Stock:")
        stock_label.pack(side="left", padx=(10, 2), pady=5)
        
        self.stock_var = ctk.StringVar(value="All")
        self.stock_combo = ctk.CTkComboBox(
            toolbar_frame,
            variable=self.stock_var,
            values=["All", "In Stock", "Low Stock", "Out of Stock"],
            width=120
        )
        self.stock_combo.pack(side="left", padx=2, pady=5)
        self.stock_combo.bind("<<ComboboxSelected>>", self.on_stock_filter)
        
        # Refresh button
        refresh_btn = ctk.CTkButton(
            toolbar_frame,
            text="🔄 Refresh",
            command=self.load_products,
            width=100
        )
        refresh_btn.pack(side="right", padx=10, pady=5)
        
        # Load categories
        self.load_categories()
    
    def create_content(self):
        """Create main content area"""
        # Products table frame
        table_frame = ctk.CTkFrame(self)
        table_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=(0, 10))
        table_frame.grid_rowconfigure(1, weight=1)
        
        # Table headers
        headers_frame = ctk.CTkFrame(table_frame)
        headers_frame.grid(row=0, column=0, sticky="ew", padx=5, pady=(5, 2))
        
        headers = ["ID", "Name", "Category", "Barcode", "Cost Price", "Selling Price", "Stock", "Status", "Actions"]
        for i, header in enumerate(headers):
            label = ctk.CTkLabel(
                headers_frame,
                text=header,
                font=ctk.CTkFont(size=12, weight="bold"),
                width=120 if header != "Actions" else 150
            )
            label.grid(row=0, column=i, padx=2, pady=5)
        
        # Products scrollable area
        self.products_scroll = ctk.CTkScrollableFrame(table_frame, height=400)
        self.products_scroll.grid(row=1, column=0, sticky="nsew", padx=5, pady=(2, 5))
        
        # Products container
        self.products_container = ctk.CTkFrame(self.products_scroll)
        self.products_container.pack(fill="both", expand=True)
    
    def load_categories(self):
        """Load categories from database"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT name FROM categories ORDER BY name')
        categories = cursor.fetchall()
        conn.close()
        
        category_names = ["All Categories"] + [c['name'] for c in categories]
        self.category_combo.configure(values=category_names)
    
    def load_products(self):
        """Load products from database"""
        # Clear existing products
        for widget in self.products_container.winfo_children():
            widget.destroy()
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT p.*, c.name as category_name
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.id
            WHERE p.is_active = 1
            ORDER BY p.name
        ''')
        products = cursor.fetchall()
        conn.close()
        
        # Display products
        self.product_widgets = {}
        for i, product in enumerate(products):
            self.create_product_row(product, i)
    
    def create_product_row(self, product, index):
        """Create product row"""
        row_frame = ctk.CTkFrame(self.products_container)
        row_frame.pack(fill="x", padx=2, pady=0)
        
        # Determine stock status
        stock_status = self.get_stock_status(product['stock_quantity'])
        status_color = self.get_status_color(stock_status)
        
        # Product data
        data = [
            str(product['id']),
            product['name'][:20] + "..." if len(product['name']) > 20 else product['name'],
            product['category_name'] or "N/A",
            product['barcode'] or "N/A",
            f"Ksh {product['cost_price']:.2f}",
            f"Ksh {product['selling_price']:.2f}",
            str(product['stock_quantity']),
            stock_status
        ]
        
        # Display data
        for i, value in enumerate(data):
            if i == 7:  # Status column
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
            label.grid(row=0, column=i, padx=2, pady=3)
        
        # Action buttons
        actions_frame = ctk.CTkFrame(row_frame)
        actions_frame.grid(row=0, column=8, padx=2, pady=2)
        
        edit_btn = ctk.CTkButton(
            actions_frame,
            text="✏️",
            width=30,
            command=lambda p=product: self.edit_product(p)
        )
        edit_btn.pack(side="left", padx=0)
        
        delete_btn = ctk.CTkButton(
            actions_frame,
            text="🗑️",
            width=30,
            fg_color="red",
            hover_color="darkred",
            command=lambda p=product: self.delete_product(p)
        )
        delete_btn.pack(side="left", padx=0)
        
        # Store reference
        self.product_widgets[product['id']] = row_frame
    
    def get_stock_status(self, quantity):
        """Get stock status text"""
        if quantity <= 0:
            return "Out of Stock"
        elif quantity <= 10:
            return "Low Stock"
        else:
            return "In Stock"
    
    def get_status_color(self, status):
        """Get status color"""
        colors = {
            "Out of Stock": "red",
            "Low Stock": "orange",
            "In Stock": "green"
        }
        return colors.get(status, "white")
    
    def on_search(self, event):
        """Handle search"""
        search_term = self.search_entry.get().lower()
        
        # Filter products based on search term
        for widget in self.products_container.winfo_children():
            widget.pack(fill="x", padx=5, pady=2)
    
    def on_category_filter(self, event):
        """Handle category filter"""
        selected_category = self.category_var.get()
        self.filter_products()
    
    def on_stock_filter(self, event):
        """Handle stock filter"""
        selected_stock = self.stock_var.get()
        self.filter_products()
    
    def filter_products(self):
        """Filter products based on current filters"""
        # This is a simplified implementation
        # In a real app, you'd query the database with filters
        self.load_products()
    
    def show_add_product_form(self):
        """Show add product form"""
        self.editing_product = None
        self.show_product_form()
    
    def edit_product(self, product):
        """Edit product"""
        self.editing_product = product
        self.show_product_form()
    
    def show_product_form(self):
        """Show product add/edit form"""
        # Create form window
        form_window = ctk.CTkToplevel(self)
        form_window.title("Add/Edit Product")
        # Use a compact but wide window and grid layout so fields can be arranged in two columns
        form_window.geometry("760x440")
        form_window.transient(self.winfo_toplevel())
        form_window.grab_set()

        # Form frame
        form_frame = ctk.CTkFrame(form_window)
        form_frame.pack(fill="both", expand=True, padx=5, pady=3)
        form_frame.grid_columnconfigure(0, weight=1)
        form_frame.grid_columnconfigure(1, weight=1)

        # Title
        title = "Edit Product" if self.editing_product else "Add New Product"
        title_label = ctk.CTkLabel(
            form_frame,
            text=title,
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title_label.grid(row=0, column=0, columnspan=2, pady=(2, 5))

        # Left column - Product name, category, barcode, cost
        name_label = ctk.CTkLabel(form_frame, text="Product Name:")
        name_label.grid(row=1, column=0, sticky="w", padx=3, pady=(1, 1))

        name_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Enter product name",
            width=340
        )
        name_entry.grid(row=2, column=0, sticky="ew", padx=3, pady=(0, 3))

        category_label = ctk.CTkLabel(form_frame, text="Category:")
        category_label.grid(row=3, column=0, sticky="w", padx=3, pady=(1, 1))

        category_var = ctk.StringVar()
        category_combo = ctk.CTkComboBox(
            form_frame,
            variable=category_var,
            values=[],
            width=340
        )
        category_combo.grid(row=4, column=0, sticky="ew", padx=3, pady=(0, 3))

        barcode_label = ctk.CTkLabel(form_frame, text="Barcode (Optional):")
        barcode_label.grid(row=5, column=0, sticky="w", padx=3, pady=(1, 1))

        barcode_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Enter barcode",
            width=340
        )
        barcode_entry.grid(row=6, column=0, sticky="ew", padx=3, pady=(0, 3))

        cost_label = ctk.CTkLabel(form_frame, text="Cost Price:")
        cost_label.grid(row=7, column=0, sticky="w", padx=3, pady=(1, 1))

        cost_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Enter cost price",
            width=340
        )
        cost_entry.grid(row=8, column=0, sticky="ew", padx=3, pady=(0, 3))

        # Right column - Selling price, stock, expiry
        selling_label = ctk.CTkLabel(form_frame, text="Selling Price:")
        selling_label.grid(row=1, column=1, sticky="w", padx=3, pady=(1, 1))

        selling_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Enter selling price",
            width=340
        )
        selling_entry.grid(row=2, column=1, sticky="ew", padx=3, pady=(0, 3))

        stock_label = ctk.CTkLabel(form_frame, text="Stock Quantity:")
        stock_label.grid(row=3, column=1, sticky="w", padx=3, pady=(1, 1))

        stock_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Enter stock quantity",
            width=340
        )
        stock_entry.grid(row=4, column=1, sticky="ew", padx=3, pady=(0, 3))

        expiry_label = ctk.CTkLabel(form_frame, text="Expiry Date (Optional):")
        expiry_label.grid(row=5, column=1, sticky="w", padx=3, pady=(1, 1))

        expiry_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="YYYY-MM-DD",
            width=340
        )
        expiry_entry.grid(row=6, column=1, sticky="ew", padx=3, pady=(0, 3))

        # Description spans both columns
        desc_label = ctk.CTkLabel(form_frame, text="Description (Optional):")
        desc_label.grid(row=9, column=0, columnspan=2, sticky="w", padx=3, pady=(2, 1))

        desc_text = ctk.CTkTextbox(form_frame, height=80)
        desc_text.grid(row=10, column=0, columnspan=2, sticky="nsew", padx=3, pady=(0, 3))

        # Load categories
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT name FROM categories ORDER BY name')
        categories = [c['name'] for c in cursor.fetchall()]
        conn.close()
        category_combo.configure(values=categories)

        # Buttons (span both columns)
        button_frame = ctk.CTkFrame(form_frame)
        button_frame.grid(row=11, column=0, columnspan=2, pady=(2, 3))

        save_btn = ctk.CTkButton(
            button_frame,
            text="Save",
            command=lambda: self.save_product(
                name_entry.get(),
                category_var.get(),
                barcode_entry.get(),
                cost_entry.get(),
                selling_entry.get(),
                stock_entry.get(),
                expiry_entry.get(),
                desc_text.get("1.0", "end-1c"),
                form_window
            ),
            width=120
        )
        save_btn.pack(side="left", padx=5, pady=1)

        cancel_btn = ctk.CTkButton(
            button_frame,
            text="Cancel",
            command=form_window.destroy,
            width=120
        )
        cancel_btn.pack(side="left", padx=5, pady=1)
        
        # Fill form if editing
        if self.editing_product:
            name_entry.insert(0, self.editing_product['name'])
            if self.editing_product['category_name']:
                category_var.set(self.editing_product['category_name'])
            if self.editing_product['barcode']:
                barcode_entry.insert(0, self.editing_product['barcode'])
            cost_entry.insert(0, str(self.editing_product['cost_price']))
            selling_entry.insert(0, str(self.editing_product['selling_price']))
            stock_entry.insert(0, str(self.editing_product['stock_quantity']))
            if self.editing_product['expiry_date']:
                expiry_entry.insert(0, self.editing_product['expiry_date'])
            if self.editing_product['description']:
                desc_text.insert("1.0", self.editing_product['description'])
    
    def save_product(self, name, category, barcode, cost_price, selling_price, 
                    stock_quantity, expiry_date, description, window):
        """Save product to database"""
        # Validate inputs
        if not name or not cost_price or not selling_price or not stock_quantity:
            messagebox.showerror("Error", "Please fill in all required fields")
            return
        
        try:
            cost_price = float(cost_price)
            selling_price = float(selling_price)
            stock_quantity = int(stock_quantity)
        except ValueError:
            messagebox.showerror("Error", "Invalid numeric values")
            return

        # Validate that selling price is not less than cost price
        if selling_price < cost_price:
            messagebox.showerror("Error", "Selling price cannot be less than cost price")
            return

        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            if self.editing_product:
                # Update existing product
                cursor.execute('''
                    UPDATE products SET 
                        name = ?, category_id = (SELECT id FROM categories WHERE name = ?),
                        barcode = ?, cost_price = ?, selling_price = ?, stock_quantity = ?,
                        expiry_date = ?, description = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                ''', (name, category, barcode, cost_price, selling_price, stock_quantity,
                     expiry_date if expiry_date else None, description, self.editing_product['id']))
            else:
                # Insert new product
                cursor.execute('''
                    INSERT INTO products (name, category_id, barcode, cost_price, 
                                       selling_price, stock_quantity, expiry_date, description)
                    VALUES (?, (SELECT id FROM categories WHERE name = ?), ?, ?, ?, ?, ?, ?)
                ''', (name, category, barcode, cost_price, selling_price, stock_quantity,
                     expiry_date if expiry_date else None, description))
            
            conn.commit()
            
            # Refresh products list
            self.load_products()
            
            # Close form
            window.destroy()
            
            # Show success message
            action = "updated" if self.editing_product else "added"
            messagebox.showinfo("Success", f"Product {action} successfully")
            
        except Exception as e:
            conn.rollback()
            messagebox.showerror("Error", f"Failed to save product: {str(e)}")
        finally:
            conn.close()
    
    def delete_product(self, product):
        """Delete product"""
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete '{product['name']}'?"):
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            try:
                # Soft delete (set is_active to 0)
                cursor.execute('''
                    UPDATE products SET is_active = 0, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                ''', (product['id'],))
                
                conn.commit()
                
                # Refresh products list
                self.load_products()
                
                messagebox.showinfo("Success", "Product deleted successfully")
                
            except Exception as e:
                conn.rollback()
                messagebox.showerror("Error", f"Failed to delete product: {str(e)}")
            finally:
                conn.close()
    
    def refresh_data(self):
        """Refresh data"""
        self.load_products()
        self.load_categories()