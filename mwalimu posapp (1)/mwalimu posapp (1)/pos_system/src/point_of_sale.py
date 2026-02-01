import customtkinter as ctk
from tkinter import messagebox, simpledialog
import barcode
from barcode.writer import ImageWriter
from PIL import Image, ImageTk
import qrcode
from datetime import datetime
import sqlite3
import os
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import ImageReader

class PointOfSale(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent)
        
        self.app = app
        self.db = app.db
        
        # Cart items
        self.cart_items = []
        self.total_amount = 0
        self.total_profit = 0
        
        # Selected customer
        self.selected_customer = None
        
        # Create scrollable frame
        self.scrollable_frame = ctk.CTkScrollableFrame(self)
        self.scrollable_frame.pack(fill="both", expand=True)

        # Configure pack layout for scrollable content
        # No grid configuration needed since we'll use pack

        # Create UI components
        self.create_header()
        self.create_main_content()
        
        # Load products
        self.load_products()
        
        # Focus on barcode entry
        self.barcode_entry.focus()
    
    def create_header(self):
        """Create POS header"""
        header_frame = ctk.CTkFrame(self.scrollable_frame)
        header_frame.pack(fill="x", pady=(0, 20))

        # Title
        title_label = ctk.CTkLabel(
            header_frame,
            text="Point of Sale",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(side="left", padx=20, pady=15)

        # Customer selection
        customer_frame = ctk.CTkFrame(header_frame)
        customer_frame.pack(side="right", padx=20, pady=10)

        customer_label = ctk.CTkLabel(customer_frame, text="Customer:")
        customer_label.pack(side="left", padx=(10, 5), pady=10)

        self.customer_var = ctk.StringVar(value="Walk-in Customer")
        self.customer_combo = ctk.CTkComboBox(
            customer_frame,
            variable=self.customer_var,
            values=["Walk-in Customer"],
            width=200
        )
        self.customer_combo.pack(side="left", padx=5, pady=10)
        self.customer_combo.bind("<<ComboboxSelected>>", self.on_customer_selected)

        # Load customers
        self.load_customers()

    def create_main_content(self):
        """Create main content area"""
        # Create main content frame
        self.main_content_frame = ctk.CTkFrame(self.scrollable_frame)
        self.main_content_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        # Configure grid layout: products 36.99%, cart 63.01%
        self.main_content_frame.grid_columnconfigure(0, weight=2312)  # Products column
        self.main_content_frame.grid_columnconfigure(1, weight=3938)  # Cart column

        # Create products section (left side - narrower)
        self.create_products_section()

        # Create right side frame for cart and customers
        right_frame = ctk.CTkFrame(self.main_content_frame)
        right_frame.grid(row=0, column=1, sticky="nsew")

        # Create cart section (top right)
        self.create_cart_section(right_frame)

    def create_products_section(self):
        """Create products section"""
        products_frame = ctk.CTkFrame(self.main_content_frame, border_width=1, border_color="gray70")
        products_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10), pady=10)
        
        # Search and barcode frame
        search_frame = ctk.CTkFrame(products_frame)
        search_frame.pack(fill="x", padx=15, pady=15)

        # Barcode entry
        barcode_label = ctk.CTkLabel(search_frame, text="📷 Barcode:")
        barcode_label.pack(side="left", padx=(10, 5), pady=10)

        self.barcode_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="Scan or enter barcode",
            width=120
        )
        self.barcode_entry.pack(side="left", padx=5, pady=10)
        self.barcode_entry.bind("<Return>", self.on_barcode_enter)

        # Search entry
        search_label = ctk.CTkLabel(search_frame, text="🔍 Search:")
        search_label.pack(side="left", padx=(20, 5), pady=10)

        self.search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="Search products...",
            width=150
        )
        self.search_entry.pack(side="left", padx=5, pady=10)
        self.search_entry.bind("<KeyRelease>", self.on_search)

        # Category filter
        category_label = ctk.CTkLabel(search_frame, text="Category:")
        category_label.pack(side="left", padx=(20, 5), pady=10)

        self.category_var = ctk.StringVar(value="All Categories")
        self.category_combo = ctk.CTkComboBox(
            search_frame,
            variable=self.category_var,
            values=["All Categories"],
            width=150
        )
        self.category_combo.pack(side="left", padx=5, pady=10)
        self.category_combo.bind("<<ComboboxSelected>>", self.on_category_filter)
        self.load_categories()

        # Products scrollable frame
        self.products_scroll = ctk.CTkScrollableFrame(products_frame, height=400)
        self.products_scroll.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        # Products grid
        self.products_frame = ctk.CTkFrame(self.products_scroll)
        self.products_frame.pack(fill="both", expand=True)
    
    def create_cart_section(self, parent):
        """Create cart section"""
        cart_frame = ctk.CTkFrame(parent, border_width=1, border_color="gray70")
        cart_frame.pack(fill="x", padx=10, pady=10)
        
        # Cart header
        cart_header = ctk.CTkFrame(cart_frame)
        cart_header.pack(fill="x", padx=15, pady=15)

        cart_title = ctk.CTkLabel(
            cart_header,
            text="Shopping Cart",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        cart_title.pack(pady=10)

        # Clear cart button
        clear_btn = ctk.CTkButton(
            cart_header,
            text="🗑️ Clear Cart",
            command=self.clear_cart,
            fg_color="red",
            hover_color="darkred",
            width=100
        )
        clear_btn.pack(pady=5)

        # Cart items
        self.cart_scroll = ctk.CTkScrollableFrame(cart_frame, height=300)
        self.cart_scroll.pack(fill="both", expand=True, padx=15, pady=15)

        # Cart summary
        self.cart_summary_frame = ctk.CTkFrame(cart_frame)
        self.cart_summary_frame.pack(fill="x", padx=15, pady=(0, 15))

        self.total_label = ctk.CTkLabel(
            self.cart_summary_frame,
            text="Total: Ksh 0.00",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.total_label.pack(pady=10)

        # Checkout buttons
        self.checkout_frame = ctk.CTkFrame(cart_frame)
        self.checkout_frame.pack(fill="x", padx=15, pady=(0, 15))

        # Complete Sale button
        complete_sale_btn = ctk.CTkButton(
            self.checkout_frame,
            text="✅ Complete Sale",
            command=self.show_payment_selection,
            height=50,
            font=ctk.CTkFont(size=16, weight="bold")
        )
        complete_sale_btn.pack(fill="x", padx=15, pady=10)
    
    def load_products(self):
        """Load products from database"""
        # Clear existing products
        for widget in self.products_frame.winfo_children():
            widget.destroy()
        
        # Get products from database
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT p.*, c.name as category_name
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.id
            WHERE p.is_active = 1 AND p.stock_quantity > 0
            ORDER BY p.name
        ''')
        products = cursor.fetchall()
        conn.close()
        
        # Display products
        self.product_widgets = {}
        for i, product in enumerate(products):
            self.create_product_widget(product, i)
    
    def create_product_widget(self, product, index):
        """Create product widget"""
        product_frame = ctk.CTkFrame(self.products_frame)
        product_frame.pack(fill="x", padx=5, pady=3)
        
        # Product info
        info_frame = ctk.CTkFrame(product_frame)
        info_frame.pack(side="left", fill="both", expand=True, padx=10, pady=8)
        
        name_label = ctk.CTkLabel(
            info_frame,
            text=product['name'],
            font=ctk.CTkFont(size=12, weight="bold")
        )
        name_label.pack(anchor="w")
        
        details_label = ctk.CTkLabel(
            info_frame,
            text=f"Stock: {product['stock_quantity']} | Ksh {product['selling_price']:.2f}",
            font=ctk.CTkFont(size=10),
            text_color="gray"
        )
        details_label.pack(anchor="w")
        
        # Add to cart button
        add_btn = ctk.CTkButton(
            product_frame,
            text="Add to Cart",
            command=lambda p=product: self.add_to_cart(p),
            width=100
        )
        add_btn.pack(side="right", padx=10, pady=8)
        
        # Store reference
        self.product_widgets[product['id']] = product_frame
    
    def load_customers(self):
        """Load customers from database"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT name FROM customers WHERE is_active = 1 ORDER BY name
        ''')
        customers = cursor.fetchall()
        conn.close()
        
        customer_names = ["Walk-in Customer"] + [c['name'] for c in customers]
        self.customer_combo.configure(values=customer_names)
    
    def load_categories(self):
        """Load categories from database"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT name FROM categories ORDER BY name
        ''')
        categories = cursor.fetchall()
        conn.close()
        
        category_names = ["All Categories"] + [c['name'] for c in categories]
        self.category_combo.configure(values=category_names)
    
    def on_barcode_enter(self, event):
        """Handle barcode entry"""
        barcode = self.barcode_entry.get().strip()
        if barcode:
            self.add_product_by_barcode(barcode)
            self.barcode_entry.delete(0, 'end')
    
    def add_product_by_barcode(self, barcode):
        """Add product by barcode"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT p.*, c.name as category_name
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.id
            WHERE p.barcode = ? AND p.is_active = 1 AND p.stock_quantity > 0
        ''', (barcode,))
        product = cursor.fetchone()
        conn.close()
        
        if product:
            self.add_to_cart(product)
        else:
            messagebox.showwarning("Product Not Found", f"No product found with barcode: {barcode}")
    
    def on_search(self, event):
        """Handle product search"""
        search_term = self.search_entry.get().lower()
        
        for product_id, widget in self.product_widgets.items():
            # Get product name from widget (this is simplified)
            # In a real implementation, you'd store product data separately
            widget.pack(fill="x", padx=5, pady=3)
    
    def on_category_filter(self, event):
        """Handle category filter"""
        selected_category = self.category_var.get()
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        if selected_category == "All Categories":
            cursor.execute('''
                SELECT p.*, c.name as category_name
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                WHERE p.is_active = 1 AND p.stock_quantity > 0
                ORDER BY p.name
            ''')
        else:
            cursor.execute('''
                SELECT p.*, c.name as category_name
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                WHERE p.is_active = 1 AND p.stock_quantity > 0 AND c.name = ?
                ORDER BY p.name
            ''', (selected_category,))
        
        products = cursor.fetchall()
        conn.close()
        
        # Clear and reload products
        for widget in self.products_frame.winfo_children():
            widget.destroy()
        
        for i, product in enumerate(products):
            self.create_product_widget(product, i)
    
    def on_customer_selected(self, event):
        """Handle customer selection"""
        customer_name = self.customer_var.get()
        
        if customer_name != "Walk-in Customer":
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM customers WHERE name = ? AND is_active = 1
            ''', (customer_name,))
            self.selected_customer = cursor.fetchone()
            conn.close()
        else:
            self.selected_customer = None
    
    def add_to_cart(self, product):
        """Add product to cart"""
        # Check stock
        if product['stock_quantity'] <= 0:
            messagebox.showwarning("Out of Stock", f"{product['name']} is out of stock")
            return
        
        # Check if already in cart
        for item in self.cart_items:
            if item['product_id'] == product['id']:
                if item['quantity'] < product['stock_quantity']:
                    item['quantity'] += 1
                    item['total_price'] = item['quantity'] * item['selling_price']
                    item['profit'] = item['quantity'] * (item['selling_price'] - item['cost_price'])
                else:
                    messagebox.showwarning("Insufficient Stock", f"Only {product['stock_quantity']} available")
                break
        else:
            # Add new item
            cart_item = {
                'product_id': product['id'],
                'name': product['name'],
                'selling_price': product['selling_price'],
                'cost_price': product['cost_price'],
                'quantity': 1,
                'total_price': product['selling_price'],
                'profit': product['selling_price'] - product['cost_price']
            }
            self.cart_items.append(cart_item)
        
        self.update_cart_display()
    
    def update_cart_display(self):
        """Update cart display"""
        # Clear existing cart items
        for widget in self.cart_scroll.winfo_children():
            widget.destroy()
        
        # Calculate totals
        self.total_amount = sum(item['total_price'] for item in self.cart_items)
        self.total_profit = sum(item['profit'] for item in self.cart_items)
        
        # Display cart items
        for i, item in enumerate(self.cart_items):
            cart_item_frame = ctk.CTkFrame(self.cart_scroll)
            cart_item_frame.pack(fill="x", padx=5, pady=3)
            
            # Item info
            info_frame = ctk.CTkFrame(cart_item_frame)
            info_frame.pack(side="left", fill="both", expand=True, padx=10, pady=8)
            
            name_label = ctk.CTkLabel(
                info_frame,
                text=f"{item['name']}",
                font=ctk.CTkFont(size=11, weight="bold")
            )
            name_label.pack(anchor="w")
            
            price_label = ctk.CTkLabel(
                info_frame,
                text=f"Ksh {item['selling_price']:.2f} x {item['quantity']} = Ksh {item['total_price']:.2f}",
                font=ctk.CTkFont(size=10),
                text_color="gray"
            )
            price_label.pack(anchor="w")
            
            # Quantity controls
            qty_frame = ctk.CTkFrame(cart_item_frame)
            qty_frame.pack(side="right", padx=10, pady=8)
            
            # Remove button
            remove_btn = ctk.CTkButton(
                qty_frame,
                text="-",
                width=25,
                command=lambda idx=i: self.update_quantity(idx, -1)
            )
            remove_btn.pack(side="left", padx=2)
            
            # Quantity label
            qty_label = ctk.CTkLabel(
                qty_frame,
                text=str(item['quantity']),
                width=30
            )
            qty_label.pack(side="left", padx=5)
            
            # Add button
            add_btn = ctk.CTkButton(
                qty_frame,
                text="+",
                width=25,
                command=lambda idx=i: self.update_quantity(idx, 1)
            )
            add_btn.pack(side="left", padx=2)
        
        # Update total
        self.total_label.configure(text=f"Total: Ksh {self.total_amount:.2f}")
    
    def update_quantity(self, index, change):
        """Update item quantity"""
        item = self.cart_items[index]
        new_quantity = item['quantity'] + change
        
        if new_quantity <= 0:
            # Remove item
            self.cart_items.pop(index)
        else:
            # Check stock
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT stock_quantity FROM products WHERE id = ?
            ''', (item['product_id'],))
            stock = cursor.fetchone()['stock_quantity']
            conn.close()
            
            if new_quantity <= stock:
                item['quantity'] = new_quantity
                item['total_price'] = new_quantity * item['selling_price']
                item['profit'] = new_quantity * (item['selling_price'] - item['cost_price'])
            else:
                messagebox.showwarning("Insufficient Stock", f"Only {stock} available")
        
        self.update_cart_display()
    
    def clear_cart(self):
        """Clear cart"""
        if messagebox.askyesno("Clear Cart", "Are you sure you want to clear the cart?"):
            self.cart_items = []
            self.update_cart_display()
    
    def show_payment_selection(self):
        """Show payment method selection dialog - optimized for speed"""
        if not self.cart_items:
            messagebox.showwarning("Empty Cart", "Please add items to cart first")
            return

        # Create payment selection window with optimized settings
        payment_window = ctk.CTkToplevel(self)
        payment_window.title("Select Payment Method")
        payment_window.geometry("800x600")
        payment_window.transient(self.winfo_toplevel())
        payment_window.grab_set()
        payment_window.resizable(False, False)  # Prevent resizing for faster loading

        # Set dark mode
        ctk.set_appearance_mode("dark")

        # Main frame - use pack for faster rendering
        main_frame = ctk.CTkFrame(payment_window)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Title
        title_label = ctk.CTkLabel(
            main_frame,
            text="Choose Payment Method",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(pady=(20, 30))

        # Cart summary - simplified for speed
        summary_frame = ctk.CTkFrame(main_frame)
        summary_frame.pack(fill="x", padx=20, pady=(0, 20))

        items_count = len(self.cart_items)
        summary_label = ctk.CTkLabel(
            summary_frame,
            text=f"Items: {items_count} | Total: Ksh {self.total_amount:.2f}",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        summary_label.pack(pady=15)

        # Payment method buttons - direct layout for immediate display
        payment_frame = ctk.CTkFrame(main_frame)
        payment_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        # Configure grid
        payment_frame.grid_columnconfigure(0, weight=1)
        payment_frame.grid_columnconfigure(1, weight=1)

        # M-Pesa button - immediate command binding
        mpesa_btn = ctk.CTkButton(
            payment_frame,
            text="💰 M-Pesa\n(STK Push)",
            command=lambda: self.select_payment_method("mpesa", payment_window),
            height=120,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color="#4CAF50",
            hover_color="#45a049"
        )
        mpesa_btn.grid(row=0, column=0, padx=15, pady=15, sticky="nsew")

        # Cash button - immediate command binding
        cash_btn = ctk.CTkButton(
            payment_frame,
            text="💵 Cash\nPayment",
            command=lambda: self.select_payment_method("cash", payment_window),
            height=120,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color="#2196F3",
            hover_color="#1976D2"
        )
        cash_btn.grid(row=0, column=1, padx=15, pady=15, sticky="nsew")

        # Credit button - immediate command binding
        credit_btn = ctk.CTkButton(
            payment_frame,
            text="💳 Credit\nSale",
            command=lambda: self.select_payment_method("credit", payment_window),
            height=120,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color="#FF9800",
            hover_color="#F57C00"
        )
        credit_btn.grid(row=1, column=0, columnspan=2, padx=15, pady=15, sticky="nsew")

        # Cancel button
        cancel_btn = ctk.CTkButton(
            main_frame,
            text="❌ Cancel",
            command=payment_window.destroy,
            height=40,
            fg_color="transparent",
            border_width=2,
            border_color="gray"
        )
        cancel_btn.pack(pady=(10, 20))

        # Force immediate display
        payment_window.update_idletasks()
        payment_window.lift()

    def select_payment_method(self, payment_method, window):
        """Handle payment method selection"""
        window.destroy()
        self.checkout(payment_method)

    def checkout(self, payment_method):
        """Process checkout"""
        if not self.cart_items:
            messagebox.showwarning("Empty Cart", "Please add items to cart first")
            return

        if payment_method == "mpesa":
            self.process_mpesa_payment()
        elif payment_method == "credit":
            self.process_credit_sale()
        else:
            self.process_sale(payment_method)
    
    def process_credit_sale(self):
        """Process credit sale - open customer selection"""
        self.show_customer_selection_for_credit()

    def show_customer_selection_for_credit(self):
        """Show customer selection dialog for credit sale"""
        # Create customer selection window
        customer_window = ctk.CTkToplevel(self)
        customer_window.title("Select Customer for Credit Sale")
        customer_window.geometry("900x700")
        customer_window.transient(self.winfo_toplevel())
        customer_window.grab_set()

        # Set dark mode
        ctk.set_appearance_mode("dark")

        # Main frame
        main_frame = ctk.CTkFrame(customer_window)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Title
        title_label = ctk.CTkLabel(
            main_frame,
            text="Select Customer for Credit Sale",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title_label.pack(pady=(20, 20))

        # Search frame
        search_frame = ctk.CTkFrame(main_frame)
        search_frame.pack(fill="x", padx=20, pady=(0, 15))

        search_label = ctk.CTkLabel(search_frame, text="🔍 Search Customers:")
        search_label.pack(side="left", padx=(10, 5), pady=10)

        search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="Enter customer name or phone...",
            width=400
        )
        search_entry.pack(side="left", padx=5, pady=10)
        search_entry.bind("<KeyRelease>", lambda e: self.filter_customers_for_credit(search_entry.get(), customers_frame))

        # Add new customer button
        add_customer_btn = ctk.CTkButton(
            search_frame,
            text="➕ Add New Customer",
            command=lambda: self.show_add_customer_form(customer_window),
            height=35
        )
        add_customer_btn.pack(side="right", padx=(10, 10), pady=10)

        # Customers list frame
        customers_frame = ctk.CTkScrollableFrame(main_frame, height=400)
        customers_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        # Load and display customers
        self.load_customers_for_credit(customers_frame)

        # Buttons frame
        buttons_frame = ctk.CTkFrame(main_frame)
        buttons_frame.pack(fill="x", padx=20, pady=(0, 20))

        select_btn = ctk.CTkButton(
            buttons_frame,
            text="✅ Select Customer",
            command=lambda: self.select_customer_for_credit(customer_window),
            state="disabled",
            height=40
        )
        select_btn.pack(side="left", padx=(0, 10), pady=10)

        cancel_btn = ctk.CTkButton(
            buttons_frame,
            text="❌ Cancel",
            command=customer_window.destroy,
            height=40,
            fg_color="transparent",
            border_width=2,
            border_color="gray"
        )
        cancel_btn.pack(side="right", padx=(10, 0), pady=10)

        # Store references
        customer_window.select_btn = select_btn
        customer_window.selected_customer = None

    def load_customers_for_credit(self, parent_frame):
        """Load customers for credit selection"""
        # Clear existing customers
        for widget in parent_frame.winfo_children():
            widget.destroy()

        conn = self.db.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id, name, phone, total_purchases, loyalty_points
            FROM customers
            WHERE is_active = 1
            ORDER BY name
        ''')
        customers = cursor.fetchall()
        conn.close()

        # Display customers
        self.customer_buttons = {}
        for i, customer in enumerate(customers):
            customer_frame = ctk.CTkFrame(parent_frame)
            customer_frame.pack(fill="x", padx=5, pady=3)

            # Customer info
            info_frame = ctk.CTkFrame(customer_frame)
            info_frame.pack(side="left", fill="both", expand=True, padx=10, pady=8)

            name_label = ctk.CTkLabel(
                info_frame,
                text=customer['name'],
                font=ctk.CTkFont(size=14, weight="bold")
            )
            name_label.pack(anchor="w")

            details_label = ctk.CTkLabel(
                info_frame,
                text=f"Phone: {customer['phone'] or 'N/A'} | Purchases: Ksh {customer['total_purchases']:.2f}",
                font=ctk.CTkFont(size=11),
                text_color="gray"
            )
            details_label.pack(anchor="w")

            # Select button
            select_btn = ctk.CTkButton(
                customer_frame,
                text="Select",
                command=lambda c=customer, w=parent_frame.winfo_toplevel(): self.select_customer_for_credit_callback(c, w),
                width=80
            )
            select_btn.pack(side="right", padx=10, pady=8)

            # Store reference
            self.customer_buttons[customer['id']] = customer_frame

    def filter_customers_for_credit(self, search_term, parent_frame):
        """Filter customers based on search term"""
        # Clear existing customers
        for widget in parent_frame.winfo_children():
            widget.destroy()

        conn = self.db.get_connection()
        cursor = conn.cursor()

        if search_term.strip():
            cursor.execute('''
                SELECT id, name, phone, total_purchases, loyalty_points
                FROM customers
                WHERE is_active = 1 AND (name LIKE ? OR phone LIKE ?)
                ORDER BY name
            ''', (f'%{search_term}%', f'%{search_term}%'))
        else:
            cursor.execute('''
                SELECT id, name, phone, total_purchases, loyalty_points
                FROM customers
                WHERE is_active = 1
                ORDER BY name
            ''')

        customers = cursor.fetchall()
        conn.close()

        # Display filtered customers
        for i, customer in enumerate(customers):
            customer_frame = ctk.CTkFrame(parent_frame)
            customer_frame.pack(fill="x", padx=5, pady=3)

            # Customer info
            info_frame = ctk.CTkFrame(customer_frame)
            info_frame.pack(side="left", fill="both", expand=True, padx=10, pady=8)

            name_label = ctk.CTkLabel(
                info_frame,
                text=customer['name'],
                font=ctk.CTkFont(size=14, weight="bold")
            )
            name_label.pack(anchor="w")

            details_label = ctk.CTkLabel(
                info_frame,
                text=f"Phone: {customer['phone'] or 'N/A'} | Purchases: Ksh {customer['total_purchases']:.2f}",
                font=ctk.CTkFont(size=11),
                text_color="gray"
            )
            details_label.pack(anchor="w")

            # Select button
            select_btn = ctk.CTkButton(
                customer_frame,
                text="Select",
                command=lambda c=customer, w=parent_frame.winfo_toplevel(): self.select_customer_for_credit_callback(c, w),
                width=80
            )
            select_btn.pack(side="right", padx=10, pady=8)

    def select_customer_for_credit_callback(self, customer, window):
        """Handle customer selection callback"""
        window.selected_customer = customer
        window.select_btn.configure(state="normal", text=f"✅ Select {customer['name']}")

    def select_customer_for_credit(self, window):
        """Process selected customer for credit"""
        if not hasattr(window, 'selected_customer') or not window.selected_customer:
            messagebox.showwarning("No Customer Selected", "Please select a customer first")
            return

        customer = window.selected_customer
        window.destroy()

        # Process the credit sale
        self.process_credit_sale_with_customer(customer)

    def show_add_customer_form(self, parent_window):
        """Show add customer form"""
        # Create form window
        form_window = ctk.CTkToplevel(parent_window)
        form_window.title("Add New Customer")
        form_window.geometry("500x450")
        form_window.transient(parent_window)
        form_window.grab_set()

        # Form frame
        form_frame = ctk.CTkFrame(form_window)
        form_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Title
        title_label = ctk.CTkLabel(
            form_frame,
            text="Add New Customer",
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
        address_label.pack(anchor="w", padx=(20, 0), pady=(10, 20))

        address_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Enter address",
            width=400
        )
        address_entry.pack(pady=(0, 20), padx=20)

        # Buttons
        button_frame = ctk.CTkFrame(form_frame)
        button_frame.pack(pady=(20, 20))

        def save_customer():
            name = name_entry.get().strip()
            phone = phone_entry.get().strip()
            email = email_entry.get().strip()
            address = address_entry.get().strip()

            # Validate
            if not name:
                messagebox.showerror("Error", "Customer name is required")
                return

            # Save to database
            conn = self.db.get_connection()
            cursor = conn.cursor()

            try:
                cursor.execute('''
                    INSERT INTO customers (name, phone, email, address)
                    VALUES (?, ?, ?, ?)
                ''', (name, phone, email, address))

                customer_id = cursor.lastrowid
                conn.commit()

                # Get the new customer data
                cursor.execute('SELECT * FROM customers WHERE id = ?', (customer_id,))
                new_customer = cursor.fetchone()

                # Close form and refresh customer list
                form_window.destroy()
                self.load_customers_for_credit(parent_window.winfo_children()[2])  # Refresh the customers frame

                messagebox.showinfo("Success", f"Customer '{name}' added successfully")

            except Exception as e:
                conn.rollback()
                messagebox.showerror("Error", f"Failed to add customer: {str(e)}")
            finally:
                conn.close()

        save_btn = ctk.CTkButton(
            button_frame,
            text="Save Customer",
            command=save_customer,
            width=120
        )
        save_btn.pack(side="left", padx=10, pady=10)

        cancel_btn = ctk.CTkButton(
            button_frame,
            text="Cancel",
            command=form_window.destroy,
            width=120
        )
        cancel_btn.pack(side="left", padx=10, pady=10)

    def process_credit_sale_with_customer(self, customer):
        """Process credit sale with selected customer"""
        # Create credit
        conn = self.db.get_connection()
        cursor = conn.cursor()

        try:
            # Insert credit record
            cursor.execute('''
                INSERT INTO credits (customer_id, total_amount, balance_amount, cashier_id, due_date)
                VALUES (?, ?, ?, ?, date('now', '+14 days'))
            ''', (customer['id'], self.total_amount, self.total_amount, self.app.current_user['id']))

            credit_id = cursor.lastrowid

            # Insert credit items
            for item in self.cart_items:
                cursor.execute('''
                    INSERT INTO credit_items (credit_id, product_id, quantity, unit_price, total_price)
                    VALUES (?, ?, ?, ?, ?)
                ''', (credit_id, item['product_id'], item['quantity'], item['selling_price'], item['total_price']))

                # Update stock
                cursor.execute('''
                    UPDATE products SET stock_quantity = stock_quantity - ? WHERE id = ?
                ''', (item['quantity'], item['product_id']))

            conn.commit()

            # Generate and print receipt
            self.generate_receipt("credit", credit_id)
            self.print_receipt(credit_id)

            # Clear cart
            self.cart_items = []
            self.update_cart_display()

            messagebox.showinfo("Sale Complete", f"Credit sale processed for {customer['name']}")

        except Exception as e:
            conn.rollback()
            messagebox.showerror("Error", f"Failed to process credit sale: {str(e)}")
        finally:
            conn.close()

    def process_mpesa_payment(self):
        """Process M-Pesa payment"""
        # Prompt for phone number
        phone_number = simpledialog.askstring("M-Pesa Payment", "Enter M-Pesa phone number (e.g., 0712345678):")
        if not phone_number:
            return

        # Validate phone number (basic validation)
        if not phone_number.startswith(('07', '01')) or len(phone_number) != 10:
            messagebox.showerror("Invalid Phone Number", "Please enter a valid 10-digit phone number starting with 07 or 01")
            return

        # For now, simulate M-Pesa STK push
        # In a real implementation, this would integrate with M-Pesa API
        messagebox.showinfo("M-Pesa Payment", f"STK Push sent to {phone_number}. Please complete payment on your phone.")

        # Wait for payment confirmation (simplified)
        if messagebox.askyesno("Payment Confirmation", "Did the customer complete the M-Pesa payment?"):
            self.process_sale("mpesa")
        else:
            messagebox.showwarning("Payment Cancelled", "M-Pesa payment was not completed.")

    def process_sale(self, payment_method):
        """Process regular sale"""
        if payment_method == "cash":
            # Handle cash payment with change calculation
            amount_received = simpledialog.askfloat("Cash Payment", f"Total: Ksh {self.total_amount:.2f}\nEnter amount received:")
            if amount_received is None:
                return
            if amount_received < self.total_amount:
                messagebox.showerror("Insufficient Amount", f"Amount received (Ksh {amount_received:.2f}) is less than total (Ksh {self.total_amount:.2f})")
                return
            change = amount_received - self.total_amount
            messagebox.showinfo("Payment Complete", f"Payment received: Ksh {amount_received:.2f}\nChange: Ksh {change:.2f}")

        conn = self.db.get_connection()
        cursor = conn.cursor()

        try:
            # Generate receipt number
            receipt_number = f"REC{datetime.now().strftime('%Y%m%d%H%M%S')}"

            # Insert sale record
            cursor.execute('''
                INSERT INTO sales (total_amount, profit, payment_method, cashier_id, customer_id, receipt_number)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (self.total_amount, self.total_profit, payment_method, self.app.current_user['id'],
                  self.selected_customer['id'] if self.selected_customer else None, receipt_number))

            sale_id = cursor.lastrowid

            # Insert sale items
            for item in self.cart_items:
                cursor.execute('''
                    INSERT INTO sale_items (sale_id, product_id, quantity, unit_price, cost_price, total_price, profit)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (sale_id, item['product_id'], item['quantity'], item['selling_price'],
                      item['cost_price'], item['total_price'], item['profit']))

                # Update stock
                cursor.execute('''
                    UPDATE products SET stock_quantity = stock_quantity - ? WHERE id = ?
                ''', (item['quantity'], item['product_id']))

            conn.commit()

            # Generate and print receipt
            self.generate_receipt("sale", sale_id)
            self.print_receipt(sale_id)

            # Clear cart
            self.cart_items = []
            self.update_cart_display()

            # Update products display
            self.load_products()

            messagebox.showinfo("Sale Complete", f"Sale processed successfully! Receipt: {receipt_number}")

        except Exception as e:
            conn.rollback()
            messagebox.showerror("Error", f"Failed to process sale: {str(e)}")
        finally:
            conn.close()
    
    def generate_receipt(self, sale_type, record_id):
        """Generate receipt"""
        # Load settings for company info
        settings = self.db.load_settings()

        company_name = settings.get('company_name', 'SMART POS')
        company_address = settings.get('company_address', '')
        company_phone = settings.get('company_phone', '')
        receipt_header = settings.get('receipt_header', 'THANK YOU FOR SHOPPING WITH US')
        receipt_footer = settings.get('receipt_footer', 'Please come again!')

        # This is a simplified receipt generation
        # In a real implementation, you'd create a proper PDF receipt
        receipt_dir = self.app.config.get_receipt_dir()
        os.makedirs(receipt_dir, exist_ok=True)

        filename = f"receipt_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        filepath = os.path.join(receipt_dir, filename)

        with open(filepath, 'w') as f:
            f.write("=" * 40 + "\n")
            f.write(f"{company_name.center(40)}\n")
            if company_address:
                f.write(f"{company_address.center(40)}\n")
            if company_phone:
                f.write(f"Phone: {company_phone.center(28)}\n")
            f.write("=" * 40 + "\n")
            f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Type: {sale_type.upper()}\n")
            f.write("-" * 40 + "\n")

            for item in self.cart_items:
                f.write(f"{item['name']}\n")
                f.write(f"  {item['quantity']} x Ksh {item['selling_price']:.2f} = Ksh {item['total_price']:.2f}\n")

            f.write("-" * 40 + "\n")
            f.write(f"TOTAL: Ksh {self.total_amount:.2f}\n")
            f.write("=" * 40 + "\n")
            f.write(f"{receipt_header}\n")
            f.write(f"{receipt_footer}\n")

        print(f"Receipt saved: {filepath}")

    def print_receipt(self, record_id):
        """Print receipt"""
        try:
            # For now, just show a message that receipt is ready for printing
            # In a real implementation, this would send to a printer
            receipt_dir = self.app.config.get_receipt_dir()
            filename = f"receipt_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            filepath = os.path.join(receipt_dir, filename)

            # Try to open the receipt file with default application
            import subprocess
            import platform
            if platform.system() == "Windows":
                subprocess.run(["notepad.exe", filepath], check=True)
            elif platform.system() == "Darwin":  # macOS
                subprocess.run(["open", filepath], check=True)
            else:  # Linux
                subprocess.run(["xdg-open", filepath], check=True)

            messagebox.showinfo("Receipt Printed", "Receipt has been opened for printing.")
        except Exception as e:
            messagebox.showwarning("Print Error", f"Could not open receipt for printing: {str(e)}")

    def refresh_data(self):
        """Refresh data"""
        self.load_products()
        self.load_customers()
        self.load_categories()
        self.load_registered_customers()
