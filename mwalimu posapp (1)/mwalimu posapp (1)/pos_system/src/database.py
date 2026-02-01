import sqlite3
import os
import hashlib
from datetime import datetime, timedelta
from config import Config

class Database:
    def __init__(self):
        self.config = Config()
        self.config.ensure_directories()
        self.db_path = self.config.get_db_path()
        self.init_database()
    
    def get_connection(self):
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_database(self):
        """Initialize database with all tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'cashier',
                full_name TEXT,
                email TEXT,
                phone TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP,
                is_active BOOLEAN DEFAULT 1
            )
        ''')
        
        # Categories table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Products table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category_id INTEGER,
                barcode TEXT UNIQUE,
                cost_price REAL NOT NULL,
                selling_price REAL NOT NULL,
                stock_quantity INTEGER DEFAULT 0,
                min_stock_level INTEGER DEFAULT 10,
                expiry_date DATE,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_active BOOLEAN DEFAULT 1,
                FOREIGN KEY (category_id) REFERENCES categories (id)
            )
        ''')
        
        # Customers table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT UNIQUE,
                email TEXT,
                address TEXT,
                total_purchases REAL DEFAULT 0,
                loyalty_points INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_active BOOLEAN DEFAULT 1
            )
        ''')
        
        # Sales table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sale_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                total_amount REAL NOT NULL,
                profit REAL NOT NULL,
                payment_method TEXT NOT NULL,
                cashier_id INTEGER,
                customer_id INTEGER,
                receipt_number TEXT UNIQUE,
                notes TEXT,
                FOREIGN KEY (cashier_id) REFERENCES users (id),
                FOREIGN KEY (customer_id) REFERENCES customers (id)
            )
        ''')
        
        # Sale items table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sale_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sale_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL,
                cost_price REAL NOT NULL,
                total_price REAL NOT NULL,
                profit REAL NOT NULL,
                FOREIGN KEY (sale_id) REFERENCES sales (id),
                FOREIGN KEY (product_id) REFERENCES products (id)
            )
        ''')
        
        # Credits table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS credits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER NOT NULL,
                total_amount REAL NOT NULL,
                paid_amount REAL DEFAULT 0,
                balance_amount REAL NOT NULL,
                credit_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                due_date TIMESTAMP,
                status TEXT DEFAULT 'unpaid',
                cashier_id INTEGER,
                notes TEXT,
                FOREIGN KEY (customer_id) REFERENCES customers (id),
                FOREIGN KEY (cashier_id) REFERENCES users (id)
            )
        ''')
        
        # Credit items table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS credit_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                credit_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL,
                total_price REAL NOT NULL,
                FOREIGN KEY (credit_id) REFERENCES credits (id),
                FOREIGN KEY (product_id) REFERENCES products (id)
            )
        ''')
        
        # Credit payments table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS credit_payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                credit_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                payment_method TEXT,
                payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                cashier_id INTEGER,
                notes TEXT,
                FOREIGN KEY (credit_id) REFERENCES credits (id),
                FOREIGN KEY (cashier_id) REFERENCES users (id)
            )
        ''')

        # Add payment_method column to existing credit_payments table if it doesn't exist
        try:
            cursor.execute("ALTER TABLE credit_payments ADD COLUMN payment_method TEXT")
        except sqlite3.OperationalError:
            # Column already exists, ignore error
            pass

        # Notifications table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS notifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                message TEXT NOT NULL,
                type TEXT NOT NULL,
                is_read BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                expires_at TIMESTAMP
            )
        ''')
        
        # Settings table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()

    def load_settings(self):
        """Load settings from the database into a dict"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT key, value FROM settings')
        rows = cursor.fetchall()
        conn.close()

        settings = {}
        for row in rows:
            settings[row['key']] = row['value']
        return settings

    def save_settings(self, settings_dict):
        """Save settings dict into the database (upsert)

        Values are converted to strings before saving.
        """
        conn = self.get_connection()
        cursor = conn.cursor()

        for key, value in settings_dict.items():
            cursor.execute('''
                INSERT INTO settings (key, value, updated_at)
                VALUES (?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(key) DO UPDATE SET value=excluded.value, updated_at=CURRENT_TIMESTAMP
            ''', (key, str(value)))

        conn.commit()
        conn.close()
        
        # Insert default data
        self.insert_default_data()
    
    def insert_default_data(self):
        """Insert default data into database"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Ensure existing admin password is hashed (migrate plaintext)
        try:
            cursor.execute('SELECT id, password FROM users WHERE username = ?', ('admin',))
            admin_row = cursor.fetchone()
            if admin_row:
                existing_pw = admin_row['password'] if isinstance(admin_row, sqlite3.Row) else admin_row[1]
                def _looks_hashed(s):
                    if not isinstance(s, str):
                        return False
                    s = s.lower()
                    return len(s) == 64 and all(c in '0123456789abcdef' for c in s)

                if existing_pw and not _looks_hashed(existing_pw):
                    # Replace plaintext with hashed password
                    hashed = hashlib.sha256(existing_pw.encode()).hexdigest()
                    cursor.execute('UPDATE users SET password = ? WHERE id = ?', (hashed, admin_row['id']))
        except Exception:
            # If anything goes wrong here, continue — insert_default_data below will handle creating admin
            pass
        
        # Default admin user (store hashed password if not present)
        hashed_admin = hashlib.sha256('adminpass'.encode()).hexdigest()
        cursor.execute('''
            INSERT OR IGNORE INTO users (username, password, role, full_name)
            VALUES (?, ?, ?, ?)
        ''', ('admin', hashed_admin, 'admin', 'System Administrator'))
        
        # Default categories
        categories = [
            ('Beverages', 'Soft drinks, juices, water'),
            ('Bakery', 'Bread, pastries, cakes'),
            ('Dairy', 'Milk, cheese, yogurt'),
            ('Fruits & Vegetables', 'Fresh produce'),
            ('Meat & Fish', 'Fresh and frozen meat, fish'),
            ('Snacks', 'Chips, nuts, candies'),
            ('Household', 'Cleaning supplies, toiletries'),
            ('Electronics', 'Small electronics, accessories'),
            ('Clothing', 'Apparel and accessories'),
            ('Stationery', 'Office supplies, books')
        ]
        
        for cat_name, description in categories:
            cursor.execute('''
                INSERT OR IGNORE INTO categories (name, description)
                VALUES (?, ?)
            ''', (cat_name, description))
        
        # Default settings
        settings = {
            'app_title': 'SmartPOS',
            'company_name': 'Your Business Name',
            'company_address': 'Your Address',
            'company_phone': 'Your Phone',
            'receipt_header': 'THANK YOU FOR SHOPPING WITH US',
            'receipt_footer': 'Please come again!',
            'low_stock_threshold': '10',
            'credit_due_days': '14',
            'expiry_alert_days': '30'
        }
        
        for key, value in settings.items():
            cursor.execute('''
                INSERT OR IGNORE INTO settings (key, value)
                VALUES (?, ?)
            ''', (key, value))
        
        conn.commit()
        conn.close()