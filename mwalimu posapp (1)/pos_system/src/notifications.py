import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime, timedelta
import sqlite3

class Notifications(ctk.CTkFrame):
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
        
        # Generate notifications
        self.generate_system_notifications()
        
        # Load notifications
        self.load_notifications()
    
    def create_header(self):
        """Create notifications header"""
        header_frame = ctk.CTkFrame(self)
        header_frame.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="Notifications",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(side="left", padx=20, pady=15)
        
        # Actions frame
        actions_frame = ctk.CTkFrame(header_frame)
        actions_frame.pack(side="right", padx=20, pady=15)
        
        # Mark all as read button
        mark_read_btn = ctk.CTkButton(
            actions_frame,
            text="✅ Mark All Read",
            command=self.mark_all_read,
            width=120
        )
        mark_read_btn.pack(side="left", padx=(0, 10), pady=10)
        
        # Clear all button
        clear_btn = ctk.CTkButton(
            actions_frame,
            text="🗑️ Clear All",
            command=self.clear_all,
            fg_color="red",
            hover_color="darkred",
            width=100
        )
        clear_btn.pack(side="left", padx=10, pady=10)
    
    def create_toolbar(self):
        """Create toolbar with filters"""
        toolbar_frame = ctk.CTkFrame(self)
        toolbar_frame.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        
        # Filter by type
        type_label = ctk.CTkLabel(toolbar_frame, text="Type:")
        type_label.pack(side="left", padx=(20, 5), pady=10)
        
        self.type_var = ctk.StringVar(value="All")
        self.type_combo = ctk.CTkComboBox(
            toolbar_frame,
            variable=self.type_var,
            values=["All", "Credits Due", "Low Stock", "Expiry Alert", "System"],
            width=150
        )
        self.type_combo.pack(side="left", padx=5, pady=10)
        self.type_combo.bind("<<ComboboxSelected>>", self.on_filter_change)
        
        # Filter by status
        status_label = ctk.CTkLabel(toolbar_frame, text="Status:")
        status_label.pack(side="left", padx=(20, 5), pady=10)
        
        self.status_var = ctk.StringVar(value="All")
        self.status_combo = ctk.CTkComboBox(
            toolbar_frame,
            variable=self.status_var,
            values=["All", "Unread", "Read"],
            width=120
        )
        self.status_combo.pack(side="left", padx=5, pady=10)
        self.status_combo.bind("<<ComboboxSelected>>", self.on_filter_change)
        
        # Refresh button
        refresh_btn = ctk.CTkButton(
            toolbar_frame,
            text="🔄 Refresh",
            command=lambda: [self.generate_system_notifications(), self.load_notifications()],
            width=100
        )
        refresh_btn.pack(side="right", padx=20, pady=10)
    
    def create_content(self):
        """Create notifications content area"""
        # Notifications scrollable frame
        self.notifications_scroll = ctk.CTkScrollableFrame(self, height=400)
        self.notifications_scroll.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 20))
        
        # Notifications container
        self.notifications_container = ctk.CTkFrame(self.notifications_scroll)
        self.notifications_container.pack(fill="both", expand=True)
    
    def generate_system_notifications(self):
        """Generate system notifications"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            # Check for credits due in 7 days
            cursor.execute('''
                SELECT c.*, cu.name as customer_name
                FROM credits c
                JOIN customers cu ON c.customer_id = cu.id
                WHERE c.status = 'unpaid' 
                AND date(c.due_date) = date('now', '+7 days')
            ''')
            due_credits = cursor.fetchall()
            
            for credit in due_credits:
                self.add_notification(
                    f"Credit Due Soon",
                    f"Credit for {credit['customer_name']} (Ksh {credit['balance_amount']:.2f}) is due in 7 days",
                    "Credits Due",
                    due_date=datetime.now() + timedelta(days=7)
                )
            
            # Check for overdue credits
            cursor.execute('''
                SELECT c.*, cu.name as customer_name
                FROM credits c
                JOIN customers cu ON c.customer_id = cu.id
                WHERE c.status = 'unpaid' 
                AND date(c.due_date) < date('now')
            ''')
            overdue_credits = cursor.fetchall()
            
            for credit in overdue_credits:
                self.add_notification(
                    f"Credit Overdue",
                    f"Credit for {credit['customer_name']} (Ksh {credit['balance_amount']:.2f}) is overdue",
                    "Credits Due",
                    priority="high"
                )
            
            # Check for low stock items
            cursor.execute('''
                SELECT p.*, c.name as category_name
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                WHERE p.is_active = 1 
                AND p.stock_quantity <= p.min_stock_level
                AND p.stock_quantity > 0
            ''')
            low_stock = cursor.fetchall()
            
            for product in low_stock:
                self.add_notification(
                    f"Low Stock Alert",
                    f"Product '{product['name']}' has only {product['stock_quantity']} units left",
                    "Low Stock",
                    priority="medium"
                )
            
            # Check for out of stock items
            cursor.execute('''
                SELECT p.*, c.name as category_name
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                WHERE p.is_active = 1 AND p.stock_quantity = 0
            ''')
            out_of_stock = cursor.fetchall()
            
            for product in out_of_stock:
                self.add_notification(
                    f"Out of Stock",
                    f"Product '{product['name']}' is out of stock",
                    "Low Stock",
                    priority="high"
                )
            
            # Check for items expiring in 30 days
            cursor.execute('''
                SELECT p.*, c.name as category_name
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                WHERE p.expiry_date IS NOT NULL 
                AND p.is_active = 1
                AND date(p.expiry_date) BETWEEN date('now') AND date('now', '+30 days')
            ''')
            expiring = cursor.fetchall()
            
            for product in expiring:
                days_until_expiry = (datetime.strptime(product['expiry_date'], '%Y-%m-%d').date() - datetime.now().date()).days
                self.add_notification(
                    f"Product Expiring Soon",
                    f"Product '{product['name']}' expires in {days_until_expiry} days",
                    "Expiry Alert",
                    priority="medium" if days_until_expiry > 7 else "high"
                )
            
            conn.commit()
            
        except Exception as e:
            conn.rollback()
            print(f"Error generating notifications: {str(e)}")
        finally:
            conn.close()
    
    def add_notification(self, title, message, notification_type, priority="medium", due_date=None):
        """Add notification to database"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            # Check if similar notification already exists (to avoid duplicates)
            cursor.execute('''
                SELECT id FROM notifications 
                WHERE title = ? AND message = ? AND is_read = 0
                AND created_at > datetime('now', '-1 day')
            ''', (title, message))
            
            existing = cursor.fetchone()
            
            if not existing:
                cursor.execute('''
                    INSERT INTO notifications (title, message, type, expires_at)
                    VALUES (?, ?, ?, ?)
                ''', (title, message, notification_type, due_date))
                
                conn.commit()
                
        except Exception as e:
            conn.rollback()
            print(f"Error adding notification: {str(e)}")
        finally:
            conn.close()
    
    def load_notifications(self):
        """Load notifications from database"""
        # Clear existing notifications
        for widget in self.notifications_container.winfo_children():
            widget.destroy()
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Build filter query
        where_clause = "1=1"
        params = []
        
        if self.type_var.get() != "All":
            where_clause += " AND type = ?"
            params.append(self.type_var.get())
        
        if self.status_var.get() == "Unread":
            where_clause += " AND is_read = 0"
        elif self.status_var.get() == "Read":
            where_clause += " AND is_read = 1"
        
        cursor.execute(f'''
            SELECT * FROM notifications 
            WHERE {where_clause}
            ORDER BY created_at DESC
        ''', params)
        
        notifications = cursor.fetchall()
        conn.close()
        
        # Display notifications
        if notifications:
            for notification in notifications:
                self.create_notification_widget(notification)
        else:
            # Show empty state
            empty_label = ctk.CTkLabel(
                self.notifications_container,
                text="No notifications found",
                font=ctk.CTkFont(size=14),
                text_color="gray"
            )
            empty_label.pack(pady=50)
    
    def create_notification_widget(self, notification):
        """Create notification widget"""
        # Determine styling based on read status
        if notification['is_read']:
            bg_color = "transparent"
            text_color = "gray"
            title_weight = "normal"
        else:
            bg_color = self.app.config.colors['bg_tertiary']
            text_color = "white"
            title_weight = "bold"
        
        # Notification frame
        notif_frame = ctk.CTkFrame(
            self.notifications_container,
            fg_color=bg_color
        )
        notif_frame.pack(fill="x", padx=5, pady=3)
        
        # Content frame
        content_frame = ctk.CTkFrame(notif_frame)
        content_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Left side - notification content
        left_frame = ctk.CTkFrame(content_frame)
        left_frame.pack(side="left", fill="both", expand=True)
        
        # Title
        title_label = ctk.CTkLabel(
            left_frame,
            text=notification['title'],
            font=ctk.CTkFont(size=12, weight=title_weight),
            text_color=text_color,
            anchor="w"
        )
        title_label.pack(fill="x", pady=(0, 5))
        
        # Message
        message_label = ctk.CTkLabel(
            left_frame,
            text=notification['message'],
            font=ctk.CTkFont(size=11),
            text_color=text_color,
            wraplength=500,
            anchor="w"
        )
        message_label.pack(fill="x", pady=(0, 5))
        
        # Timestamp and type
        meta_frame = ctk.CTkFrame(left_frame)
        meta_frame.pack(fill="x")
        
        timestamp_label = ctk.CTkLabel(
            meta_frame,
            text=self.format_timestamp(notification['created_at']),
            font=ctk.CTkFont(size=10),
            text_color="gray",
            anchor="w"
        )
        timestamp_label.pack(side="left")
        
        type_label = ctk.CTkLabel(
            meta_frame,
            text=f"• {notification['type']}",
            font=ctk.CTkFont(size=10),
            text_color="gray",
            anchor="w"
        )
        type_label.pack(side="left", padx=(5, 0))
        
        # Right side - actions
        actions_frame = ctk.CTkFrame(content_frame)
        actions_frame.pack(side="right", padx=(10, 0))
        
        # Mark as read/unread button
        if notification['is_read']:
            read_btn = ctk.CTkButton(
                actions_frame,
                text="🔵",
                width=30,
                command=lambda n=notification: self.mark_as_unread(n)
            )
        else:
            read_btn = ctk.CTkButton(
                actions_frame,
                text="🔴",
                width=30,
                command=lambda n=notification: self.mark_as_read(n)
            )
        read_btn.pack(pady=2)
        
        # Delete button
        delete_btn = ctk.CTkButton(
            actions_frame,
            text="❌",
            width=30,
            fg_color="red",
            hover_color="darkred",
            command=lambda n=notification: self.delete_notification(n)
        )
        delete_btn.pack(pady=2)
    
    def format_timestamp(self, timestamp):
        """Format timestamp for display"""
        try:
            dt = datetime.strptime(timestamp, '%Y-%m-%d %H:%M:%S')
            now = datetime.now()
            diff = now - dt
            
            if diff.days == 0:
                if diff.seconds < 3600:
                    minutes = diff.seconds // 60
                    return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
                else:
                    hours = diff.seconds // 3600
                    return f"{hours} hour{'s' if hours != 1 else ''} ago"
            elif diff.days == 1:
                return "Yesterday"
            elif diff.days < 7:
                return f"{diff.days} days ago"
            else:
                return dt.strftime('%Y-%m-%d')
        except:
            return timestamp
    
    def mark_as_read(self, notification):
        """Mark notification as read"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                UPDATE notifications SET is_read = 1 WHERE id = ?
            ''', (notification['id'],))
            
            conn.commit()
            self.load_notifications()
            
        except Exception as e:
            conn.rollback()
            print(f"Error marking notification as read: {str(e)}")
        finally:
            conn.close()
    
    def mark_as_unread(self, notification):
        """Mark notification as unread"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                UPDATE notifications SET is_read = 0 WHERE id = ?
            ''', (notification['id'],))
            
            conn.commit()
            self.load_notifications()
            
        except Exception as e:
            conn.rollback()
            print(f"Error marking notification as unread: {str(e)}")
        finally:
            conn.close()
    
    def delete_notification(self, notification):
        """Delete notification"""
        if messagebox.askyesno("Delete", "Are you sure you want to delete this notification?"):
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            try:
                cursor.execute('DELETE FROM notifications WHERE id = ?', (notification['id'],))
                
                conn.commit()
                self.load_notifications()
                
            except Exception as e:
                conn.rollback()
                print(f"Error deleting notification: {str(e)}")
            finally:
                conn.close()
    
    def mark_all_read(self):
        """Mark all notifications as read"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('UPDATE notifications SET is_read = 1')
            
            conn.commit()
            self.load_notifications()
            
            messagebox.showinfo("Success", "All notifications marked as read")
            
        except Exception as e:
            conn.rollback()
            print(f"Error marking all notifications as read: {str(e)}")
        finally:
            conn.close()
    
    def clear_all(self):
        """Clear all notifications"""
        if messagebox.askyesno("Clear All", "Are you sure you want to delete all notifications?"):
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            try:
                cursor.execute('DELETE FROM notifications')
                
                conn.commit()
                self.load_notifications()
                
                messagebox.showinfo("Success", "All notifications cleared")
                
            except Exception as e:
                conn.rollback()
                print(f"Error clearing notifications: {str(e)}")
            finally:
                conn.close()
    
    def on_filter_change(self, event):
        """Handle filter changes"""
        self.load_notifications()
    
    def refresh_data(self):
        """Refresh data"""
        self.generate_system_notifications()
        self.load_notifications()