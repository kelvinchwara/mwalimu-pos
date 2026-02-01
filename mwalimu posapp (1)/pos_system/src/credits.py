import customtkinter as ctk
from tkinter import messagebox, simpledialog
from datetime import datetime, timedelta
import sqlite3

class Credits(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent)
        
        self.app = app
        self.db = app.db
        
        # Configure grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # Create UI components
        self.create_header()
        self.create_toolbar()
        self.create_content()
        
        # Load data
        self.load_credits()
    
    def create_header(self):
        """Create credits header"""
        header_frame = ctk.CTkFrame(self)
        header_frame.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="Credits Management",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(side="left", padx=14, pady=10)
        
        # Summary stats
        self.summary_frame = ctk.CTkFrame(header_frame)
        self.summary_frame.pack(side="right", padx=14, pady=10)
        
        self.total_credits_label = ctk.CTkLabel(
            self.summary_frame,
            text="Total Credits: Ksh 0.00",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.total_credits_label.pack(pady=3)

        self.unpaid_credits_label = ctk.CTkLabel(
            self.summary_frame,
            text="Unpaid: Ksh 0.00",
            font=ctk.CTkFont(size=12),
            text_color="orange"
        )
        self.unpaid_credits_label.pack(pady=1)
    
    def create_toolbar(self):
        """Create toolbar with filters"""
        toolbar_frame = ctk.CTkFrame(self)
        toolbar_frame.grid(row=1, column=0, sticky="ew", pady=(0, 7))
        
        # Status filter
        status_label = ctk.CTkLabel(toolbar_frame, text="Status:")
        status_label.pack(side="left", padx=(14, 3), pady=7)
        
        self.status_var = ctk.StringVar(value="All")
        self.status_combo = ctk.CTkComboBox(
            toolbar_frame,
            variable=self.status_var,
            values=["All", "Unpaid", "Partially Paid", "Paid", "Overdue"],
            width=150
        )
        self.status_combo.pack(side="left", padx=3, pady=7)
        self.status_combo.bind("<<ComboboxSelected>>", self.on_filter_change)
        
        # Customer search
        search_label = ctk.CTkLabel(toolbar_frame, text="Customer:")
        search_label.pack(side="left", padx=(14, 3), pady=7)
        
        self.search_entry = ctk.CTkEntry(
            toolbar_frame,
            placeholder_text="Search customers...",
            width=200
        )
        self.search_entry.pack(side="left", padx=3, pady=7)
        self.search_entry.bind("<KeyRelease>", self.on_search)
        
        # Date range
        date_label = ctk.CTkLabel(toolbar_frame, text="Period:")
        date_label.pack(side="left", padx=(14, 3), pady=7)
        
        self.period_var = ctk.StringVar(value="All Time")
        self.period_combo = ctk.CTkComboBox(
            toolbar_frame,
            variable=self.period_var,
            values=["All Time", "Today", "This Week", "This Month", "Last 30 Days"],
            width=120
        )
        self.period_combo.pack(side="left", padx=3, pady=7)
        self.period_combo.bind("<<ComboboxSelected>>", self.on_filter_change)
        
        # Refresh button
        refresh_btn = ctk.CTkButton(
            toolbar_frame,
            text="🔄 Refresh",
            command=self.load_credits,
            width=100
        )
        refresh_btn.pack(side="right", padx=14, pady=7)
    
    def create_content(self):
        """Create main content area"""
        # Credits table frame
        table_frame = ctk.CTkFrame(self)
        table_frame.grid(row=2, column=0, sticky="nsew", padx=14, pady=(0, 14))
        table_frame.grid_rowconfigure(1, weight=1)
        
        # Table headers
        headers_frame = ctk.CTkFrame(table_frame)
        headers_frame.grid(row=0, column=0, sticky="ew", padx=7, pady=(7, 3))
        
        headers = ["ID", "Customer", "Total", "Paid", "Balance", "Credit Date", "Due Date", "Status", "Actions"]
        for i, header in enumerate(headers):
            label = ctk.CTkLabel(
                headers_frame,
                text=header,
                font=ctk.CTkFont(size=12, weight="bold"),
                width=100
            )
            label.grid(row=0, column=i, padx=3, pady=7)
        
        # Credits scrollable area
        self.credits_scroll = ctk.CTkScrollableFrame(table_frame, height=400)
        self.credits_scroll.grid(row=1, column=0, sticky="nsew", padx=7, pady=(3, 7))
        
        # Credits container
        self.credits_container = ctk.CTkFrame(self.credits_scroll)
        self.credits_container.pack(fill="both", expand=True)
    
    def load_credits(self):
        """Load credits from database"""
        # Clear existing credits
        for widget in self.credits_container.winfo_children():
            widget.destroy()
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Get credits with customer information
        cursor.execute('''
            SELECT c.*, cu.name as customer_name, cu.phone as customer_phone
            FROM credits c
            JOIN customers cu ON c.customer_id = cu.id
            ORDER BY c.credit_date DESC
        ''')
        credits = cursor.fetchall()
        
        # Calculate summary
        cursor.execute('''
            SELECT 
                SUM(total_amount) as total_credits,
                SUM(balance_amount) as unpaid_amount
            FROM credits 
            WHERE status != 'paid'
        ''')
        summary = cursor.fetchone()
        conn.close()
        
        # Update summary (handle NULL/None values gracefully)
        total_credits = summary['total_credits'] if summary and summary['total_credits'] is not None else 0.0
        unpaid_amount = summary['unpaid_amount'] if summary and summary['unpaid_amount'] is not None else 0.0

        try:
            self.total_credits_label.configure(text=f"Total Credits: Ksh {float(total_credits):,.2f}")
        except Exception:
            self.total_credits_label.configure(text="Total Credits: Ksh 0.00")

        try:
            self.unpaid_credits_label.configure(text=f"Unpaid: Ksh {float(unpaid_amount):,.2f}")
        except Exception:
            self.unpaid_credits_label.configure(text="Unpaid: Ksh 0.00")
        
        # Display credits
        self.credit_widgets = {}
        for i, credit in enumerate(credits):
            self.create_credit_row(credit, i)
    
    def create_credit_row(self, credit, index):
        """Create credit row"""
        row_frame = ctk.CTkFrame(self.credits_container)
        row_frame.pack(fill="x", padx=3, pady=1)
        
        # Determine status
        status = self.get_credit_status(credit)
        status_color = self.get_status_color(status)
        
        # Credit data
        data = [
            str(credit['id']),
            credit['customer_name'],
            f"Ksh {credit['total_amount']:.2f}",
            f"Ksh {credit['paid_amount']:.2f}",
            f"Ksh {credit['balance_amount']:.2f}",
            credit['credit_date'].split()[0],
            credit['due_date'].split()[0] if credit['due_date'] else "N/A",
            status
        ]
        
        # Display data
        for i, value in enumerate(data):
            if i == 7:  # Status column
                label = ctk.CTkLabel(
                    row_frame,
                    text=value,
                    font=ctk.CTkFont(size=11),
                    text_color=status_color,
                    width=100
                )
            else:
                label = ctk.CTkLabel(
                    row_frame,
                    text=value,
                    font=ctk.CTkFont(size=11),
                    width=100
                )
            label.grid(row=0, column=i, padx=3, pady=5)
        
        # Action buttons
        actions_frame = ctk.CTkFrame(row_frame)
        actions_frame.grid(row=0, column=8, padx=3, pady=3)

        # View details button
        view_btn = ctk.CTkButton(
            actions_frame,
            text="🚧️",
            width=30,
            command=lambda c=credit: self.view_credit_details(c)
        )
        view_btn.pack(side="left", padx=1)

        # Payment button (for unpaid/partially paid)
        if credit['status'] in ['unpaid', 'partially_paid']:
            pay_btn = ctk.CTkButton(
                actions_frame,
                text="💰",
                width=30,
                command=lambda c=credit: self.make_payment(c)
            )
            pay_btn.pack(side="left", padx=1)

        # Mark as paid button (for unpaid/partially paid)
        if credit['status'] in ['unpaid', 'partially_paid']:
            paid_btn = ctk.CTkButton(
                actions_frame,
                text="✅",
                width=30,
                command=lambda c=credit: self.mark_as_paid(c)
            )
            paid_btn.pack(side="left", padx=1)

        # Delete button (only enabled when status is 'paid')
        delete_btn = ctk.CTkButton(
            actions_frame,
            text="🗑️",
            width=30,
            fg_color="red" if status == "Paid" else "gray",
            hover_color="darkred" if status == "Paid" else "gray",
            state="normal" if status == "Paid" else "disabled",
            command=lambda c=credit: self.delete_credit(c) if status == "Paid" else None
        )
        delete_btn.pack(side="left", padx=1)
        
        # Store reference
        self.credit_widgets[credit['id']] = row_frame
    
    def get_credit_status(self, credit):
        """Get credit status"""
        if credit['balance_amount'] <= 0:
            return "Paid"
        elif credit['paid_amount'] > 0:
            return "Partially Paid"
        else:
            # Check if overdue
            if credit['due_date']:
                due_date = datetime.strptime(credit['due_date'].split()[0], '%Y-%m-%d').date()
                if due_date < datetime.now().date():
                    return "Overdue"
            return "Unpaid"
    
    def get_status_color(self, status):
        """Get status color"""
        colors = {
            "Paid": "green",
            "Partially Paid": "orange",
            "Unpaid": "blue",
            "Overdue": "red"
        }
        return colors.get(status, "white")
    
    def on_filter_change(self, event):
        """Handle filter changes"""
        self.filter_credits()
    
    def on_search(self, event):
        """Handle search"""
        self.filter_credits()
    
    def filter_credits(self):
        """Filter credits based on current filters"""
        # This is a simplified implementation
        # In a real app, you'd query the database with filters
        self.load_credits()
    
    def view_credit_details(self, credit):
        """View credit details"""
        details_window = ctk.CTkToplevel(self)
        details_window.title(f"Credit Details - {credit['customer_name']}")
        details_window.geometry("600x500")
        details_window.transient(self.winfo_toplevel())
        details_window.grab_set()
        
        # Details frame
        details_frame = ctk.CTkFrame(details_window)
        details_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Title
        title_label = ctk.CTkLabel(
            details_frame,
            text=f"Credit Details - {credit['customer_name']}",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title_label.pack(pady=(20, 30))
        
        # Credit information
        info_frame = ctk.CTkFrame(details_frame)
        info_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        info_data = [
            ("Credit ID:", str(credit['id'])),
            ("Customer:", f"{credit['customer_name']} ({credit['customer_phone']})"),
            ("Total Amount:", f"Ksh {credit['total_amount']:.2f}"),
            ("Paid Amount:", f"Ksh {credit['paid_amount']:.2f}"),
            ("Balance:", f"Ksh {credit['balance_amount']:.2f}"),
            ("Credit Date:", credit['credit_date']),
            ("Due Date:", credit['due_date'] or "N/A"),
            ("Status:", self.get_credit_status(credit))
        ]
        
        for label, value in info_data:
            row_frame = ctk.CTkFrame(info_frame)
            row_frame.pack(fill="x", padx=10, pady=5)
            
            label_widget = ctk.CTkLabel(row_frame, text=label, width=150, anchor="w")
            label_widget.pack(side="left", padx=10, pady=5)
            
            value_widget = ctk.CTkLabel(row_frame, text=value, anchor="w")
            value_widget.pack(side="left", padx=10, pady=5)
        
        # Credit items
        items_label = ctk.CTkLabel(
            details_frame,
            text="Credit Items:",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        items_label.pack(anchor="w", padx=20, pady=(10, 5))
        
        items_frame = ctk.CTkFrame(details_frame)
        items_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Load credit items
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT ci.*, p.name as product_name
            FROM credit_items ci
            JOIN products p ON ci.product_id = p.id
            WHERE ci.credit_id = ?
        ''', (credit['id'],))
        items = cursor.fetchall()
        conn.close()
        
        for item in items:
            item_frame = ctk.CTkFrame(items_frame)
            item_frame.pack(fill="x", padx=10, pady=5)
            
            name_label = ctk.CTkLabel(
                item_frame,
                text=item['product_name'],
                width=200,
                anchor="w"
            )
            name_label.pack(side="left", padx=10, pady=5)
            
            qty_label = ctk.CTkLabel(
                item_frame,
                text=f"Qty: {item['quantity']}",
                width=80,
                anchor="w"
            )
            qty_label.pack(side="left", padx=10, pady=5)
            
            price_label = ctk.CTkLabel(
                item_frame,
                text=f"Ksh {item['total_price']:.2f}",
                width=100,
                anchor="w"
            )
            price_label.pack(side="left", padx=10, pady=5)
        
        # Close button
        close_btn = ctk.CTkButton(
            details_frame,
            text="Close",
            command=details_window.destroy,
            width=100
        )
        close_btn.pack(pady=20)
    
    def make_payment(self, credit):
        """Make partial payment"""
        payment_window = ctk.CTkToplevel(self)
        payment_window.title(f"Make Payment - {credit['customer_name']}")
        payment_window.geometry("400x300")
        payment_window.transient(self.winfo_toplevel())
        payment_window.grab_set()
        
        # Payment frame
        payment_frame = ctk.CTkFrame(payment_window)
        payment_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Title
        title_label = ctk.CTkLabel(
            payment_frame,
            text=f"Payment for {credit['customer_name']}",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(pady=(20, 20))
        
        # Current balance
        balance_label = ctk.CTkLabel(
            payment_frame,
            text=f"Current Balance: Ksh {credit['balance_amount']:.2f}",
            font=ctk.CTkFont(size=14)
        )
        balance_label.pack(pady=(0, 20))
        
        # Payment amount
        amount_label = ctk.CTkLabel(payment_frame, text="Payment Amount:")
        amount_label.pack(anchor="w", padx=(20, 0), pady=(10, 5))
        
        amount_entry = ctk.CTkEntry(
            payment_frame,
            placeholder_text="Enter payment amount",
            width=300
        )
        amount_entry.pack(pady=(0, 20), padx=20)
        amount_entry.focus()
        
        # Payment method
        method_label = ctk.CTkLabel(payment_frame, text="Payment Method:")
        method_label.pack(anchor="w", padx=(20, 0), pady=(10, 5))
        
        method_var = ctk.StringVar(value="Cash")
        method_combo = ctk.CTkComboBox(
            payment_frame,
            variable=method_var,
            values=["Cash", "M-Pesa", "Bank Transfer"],
            width=300
        )
        method_combo.pack(pady=(0, 20), padx=20)
        
        # Notes
        notes_label = ctk.CTkLabel(payment_frame, text="Notes (Optional):")
        notes_label.pack(anchor="w", padx=(20, 0), pady=(10, 5))
        
        notes_text = ctk.CTkTextbox(payment_frame, height=60, width=300)
        notes_text.pack(pady=(0, 20), padx=20)
        
        # Buttons
        button_frame = ctk.CTkFrame(payment_frame)
        button_frame.pack(pady=(20, 20))
        
        def process_payment():
            try:
                amount = float(amount_entry.get())
                if amount <= 0:
                    messagebox.showerror("Error", "Payment amount must be greater than 0")
                    return

                if amount > credit['balance_amount']:
                    messagebox.showerror("Error", "Payment amount cannot exceed balance")
                    return

                # Calculate proportional profit
                # Get total profit for this credit
                conn = self.db.get_connection()
                cursor = conn.cursor()

                cursor.execute('''
                    SELECT SUM((ci.unit_price - p.cost_price) * ci.quantity) as total_profit
                    FROM credit_items ci
                    JOIN products p ON ci.product_id = p.id
                    WHERE ci.credit_id = ?
                ''', (credit['id'],))

                profit_result = cursor.fetchone()
                total_credit_profit = profit_result['total_profit'] if profit_result and profit_result['total_profit'] else 0.0

                # Calculate proportional profit for this payment
                payment_ratio = amount / credit['total_amount']
                proportional_profit = total_credit_profit * payment_ratio

                try:
                    # Insert payment record with profit
                    cursor.execute('''
                        INSERT INTO credit_payments (credit_id, amount, payment_method, cashier_id, notes)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (credit['id'], amount, method_var.get(), self.app.current_user['id'],
                          notes_text.get("1.0", "end-1c")))

                    # Update credit
                    new_paid_amount = credit['paid_amount'] + amount
                    new_balance = credit['balance_amount'] - amount
                    new_status = "paid" if new_balance <= 0 else "partially_paid"

                    cursor.execute('''
                        UPDATE credits
                        SET paid_amount = ?, balance_amount = ?, status = ?
                        WHERE id = ?
                    ''', (new_paid_amount, new_balance, new_status, credit['id']))

                    # Insert profit record for dashboard tracking
                    cursor.execute('''
                        INSERT INTO sales (total_amount, profit, payment_method, cashier_id, customer_id, receipt_number, sale_date)
                        VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                    ''', (amount, proportional_profit, f"Credit Payment ({method_var.get()})",
                          self.app.current_user['id'], credit['customer_id'],
                          f"CR-PAY-{credit['id']}-{datetime.now().strftime('%Y%m%d%H%M%S')}"))

                    conn.commit()

                    # Refresh credits
                    self.load_credits()

                    # Refresh dashboard data to reflect the profit
                    if hasattr(self.app, 'main_app') and hasattr(self.app.main_app, 'pages'):
                        dashboard = self.app.main_app.pages.get('dashboard')
                        if dashboard:
                            dashboard.refresh_data()

                    # Close window
                    payment_window.destroy()

                    messagebox.showinfo("Success",
                        f"Payment of Ksh {amount:.2f} processed successfully\n"
                        f"Profit recognized: Ksh {proportional_profit:.2f}")

                except Exception as e:
                    conn.rollback()
                    messagebox.showerror("Error", f"Failed to process payment: {str(e)}")
                finally:
                    conn.close()

            except ValueError:
                messagebox.showerror("Error", "Invalid payment amount")
        
        pay_btn = ctk.CTkButton(
            button_frame,
            text="Process Payment",
            command=process_payment,
            width=120
        )
        pay_btn.pack(side="left", padx=10, pady=10)
        
        cancel_btn = ctk.CTkButton(
            button_frame,
            text="Cancel",
            command=payment_window.destroy,
            width=120
        )
        cancel_btn.pack(side="left", padx=10, pady=10)
    
    def mark_as_paid(self, credit):
        """Mark credit as fully paid"""
        if messagebox.askyesno(
            "Confirm Payment",
            f"Mark credit for {credit['customer_name']} as fully paid?\nRemaining balance: Ksh {credit['balance_amount']:.2f}"
        ):
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            try:
                # Insert payment record for remaining balance
                cursor.execute('''
                    INSERT INTO credit_payments (credit_id, amount, payment_method, cashier_id, notes)
                    VALUES (?, ?, 'Marked Paid', ?, 'Credit marked as fully paid')
                ''', (credit['id'], credit['balance_amount'], self.app.current_user['id']))
                
                # Update credit
                cursor.execute('''
                    UPDATE credits 
                    SET paid_amount = total_amount, balance_amount = 0, status = 'paid'
                    WHERE id = ?
                ''', (credit['id'],))
                
                conn.commit()
                
                # Refresh credits
                self.load_credits()
                
                messagebox.showinfo("Success", "Credit marked as fully paid")
                
            except Exception as e:
                conn.rollback()
                messagebox.showerror("Error", f"Failed to mark as paid: {str(e)}")
            finally:
                conn.close()
    
    def delete_credit(self, credit):
        """Delete a paid credit"""
        if messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete this paid credit for {credit['customer_name']}?\n"
            f"Total Amount: Ksh {credit['total_amount']:.2f}\n"
            f"This action cannot be undone."
        ):
            conn = self.db.get_connection()
            cursor = conn.cursor()

            try:
                # Delete credit payments first (due to foreign key constraint)
                cursor.execute('DELETE FROM credit_payments WHERE credit_id = ?', (credit['id'],))

                # Delete credit items
                cursor.execute('DELETE FROM credit_items WHERE credit_id = ?', (credit['id'],))

                # Delete the credit
                cursor.execute('DELETE FROM credits WHERE id = ?', (credit['id'],))

                conn.commit()

                # Refresh credits list
                self.load_credits()

                messagebox.showinfo("Success", "Credit deleted successfully")

            except Exception as e:
                conn.rollback()
                messagebox.showerror("Error", f"Failed to delete credit: {str(e)}")
            finally:
                conn.close()

    def refresh_data(self):
        """Refresh data"""
        self.load_credits()
