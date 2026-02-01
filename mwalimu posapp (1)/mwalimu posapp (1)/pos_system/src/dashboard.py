import customtkinter as ctk
from tkinter import messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import matplotlib.dates as mdates
from datetime import datetime, timedelta
import sqlite3

class Dashboard(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent)

        self.app = app
        self.db = app.db

        # Auto-refresh settings
        self.auto_refresh_interval = 30000  # 30 seconds
        self.auto_refresh_id = None

        # Create scrollable container
        self.scrollable_frame = ctk.CTkScrollableFrame(self)
        self.scrollable_frame.pack(fill="both", expand=True)

        # Create dashboard components
        self.create_header()
        self.create_stats_cards()
        self.create_charts_section()

        # Load initial data
        self.refresh_data()

    def toggle_auto_refresh(self):
        """Toggle auto-refresh functionality"""
        if self.auto_refresh_var.get():
            self.start_auto_refresh()
        else:
            self.stop_auto_refresh()

    def start_auto_refresh(self):
        """Start auto-refresh timer"""
        self.stop_auto_refresh()  # Cancel any existing timer
        self.auto_refresh_id = self.after(self.auto_refresh_interval, self.auto_refresh_callback)

    def stop_auto_refresh(self):
        """Stop auto-refresh timer"""
        if self.auto_refresh_id:
            self.after_cancel(self.auto_refresh_id)
            self.auto_refresh_id = None

    def auto_refresh_callback(self):
        """Callback for auto-refresh timer"""
        self.refresh_data()
        # Restart timer if still enabled
        if self.auto_refresh_var.get():
            self.start_auto_refresh()

    def manual_refresh(self):
        """Manual refresh triggered by button"""
        self.refresh_data()
    
    def create_header(self):
        """Create dashboard header"""
        header_frame = ctk.CTkFrame(self.scrollable_frame)
        header_frame.pack(fill="x", pady=(0, 20))

        title_label = ctk.CTkLabel(
            header_frame,
            text="Dashboard",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(pady=20)

        # Auto-refresh toggle
        self.auto_refresh_var = ctk.BooleanVar(value=True)
        auto_refresh_check = ctk.CTkCheckBox(
            header_frame,
            text="Auto-refresh (30s)",
            variable=self.auto_refresh_var,
            command=self.toggle_auto_refresh
        )
        auto_refresh_check.pack(side="right", padx=(0, 20), pady=10)

        # Refresh button
        refresh_btn = ctk.CTkButton(
            header_frame,
            text="🔄 Refresh",
            command=self.manual_refresh,
            width=100
        )
        refresh_btn.pack(side="right", padx=(0, 20), pady=10)
    
    def create_stats_cards(self):
        """Create statistics cards"""
        # Create row frames
        row1_frame = ctk.CTkFrame(self.scrollable_frame)
        row1_frame.pack(fill="x", padx=10, pady=5)

        row2_frame = ctk.CTkFrame(self.scrollable_frame)
        row2_frame.pack(fill="x", padx=10, pady=5)

        row3_frame = ctk.CTkFrame(self.scrollable_frame)
        row3_frame.pack(fill="x", padx=10, pady=5)

        # First row of cards
        self.monthly_sales_card = self.create_stat_card(row1_frame, "💰 Monthly Sales", "Ksh 0", "green")
        self.monthly_profit_card = self.create_stat_card(row1_frame, "📈 Monthly Profit", "Ksh 0", "green")

        # Second row of cards
        self.weekly_profit_card = self.create_stat_card(row2_frame, "📊 Weekly Profit", "Ksh 0", "blue")
        self.daily_sales_card = self.create_stat_card(row2_frame, "🛒 Daily Sales", "Ksh 0", "orange")

        # Third row of cards
        self.unpaid_credits_card = self.create_stat_card(row3_frame, "💳 Unpaid Credits", "Ksh 0", "red")
    
    def create_stat_card(self, parent, title, value, color):
        """Create a statistics card"""
        card_frame = ctk.CTkFrame(parent, border_width=1, border_color="gray70")
        card_frame.pack(side="left", fill="both", expand=True, padx=5, pady=5)

        # Title
        title_label = ctk.CTkLabel(
            card_frame,
            text=title,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        title_label.pack(pady=(15, 5))

        # Value
        color_map = {
            "green": "#28a745",
            "blue": "#007acc",
            "orange": "#ffc107",
            "red": "#dc3545"
        }

        value_label = ctk.CTkLabel(
            card_frame,
            text=value,
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=color_map.get(color, "white")
        )
        value_label.pack(pady=(5, 15))

        return value_label
    
    def create_charts_section(self):
        """Create charts section"""
        # Sales trend chart
        self.create_sales_trend_chart()
        
        # Products performance
        self.create_products_performance()
    
    def create_sales_trend_chart(self):
        """Create 7-day sales trend chart"""
        chart_frame = ctk.CTkFrame(self.scrollable_frame)
        chart_frame.pack(fill="x", padx=10, pady=10)

        # Chart title
        title_label = ctk.CTkLabel(
            chart_frame,
            text="7-Day Sales Trend",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(pady=(15, 10))

        # Create matplotlib figure
        self.sales_fig = Figure(figsize=(6, 3), dpi=80, facecolor='#1a1a1a')
        self.sales_ax = self.sales_fig.add_subplot(111)

        # Style the chart
        self.sales_ax.set_facecolor('#2d2d2d')
        self.sales_fig.patch.set_facecolor('#1a1a1a')
        self.sales_ax.tick_params(colors='white')
        self.sales_ax.spines['bottom'].set_color('white')
        self.sales_ax.spines['top'].set_color('white')
        self.sales_ax.spines['left'].set_color('white')
        self.sales_ax.spines['right'].set_color('white')
        self.sales_ax.xaxis.label.set_color('white')
        self.sales_ax.yaxis.label.set_color('white')

        # Embed in tkinter
        self.sales_canvas = FigureCanvasTkAgg(self.sales_fig, chart_frame)
        self.sales_canvas.get_tk_widget().pack(fill="both", expand=True, padx=15, pady=(0, 15))
    
    def create_products_performance(self):
        """Create products performance charts"""
        perf_frame = ctk.CTkFrame(self.scrollable_frame)
        perf_frame.pack(fill="x", padx=10, pady=10)

        # Title
        title_label = ctk.CTkLabel(
            perf_frame,
            text="Products Performance",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(pady=(15, 10))

        # Create scrollable frame for product lists
        self.perf_scroll = ctk.CTkScrollableFrame(perf_frame, height=300)
        self.perf_scroll.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        # Top selling products section
        top_frame = ctk.CTkFrame(self.perf_scroll)
        top_frame.pack(fill="x", pady=(0, 10))

        top_title = ctk.CTkLabel(
            top_frame,
            text="🏆 Top Selling Products",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        top_title.pack(pady=10)

        self.top_products_frame = ctk.CTkFrame(top_frame)
        self.top_products_frame.pack(fill="x", padx=10, pady=(0, 10))

        # Least selling products section
        least_frame = ctk.CTkFrame(self.perf_scroll)
        least_frame.pack(fill="x")

        least_title = ctk.CTkLabel(
            least_frame,
            text="📉 Least Selling Products",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        least_title.pack(pady=10)

        self.least_products_frame = ctk.CTkFrame(least_frame)
        self.least_products_frame.pack(fill="x", padx=10, pady=(0, 10))
    
    def refresh_data(self):
        """Refresh dashboard data"""
        try:
            # Get statistics
            stats = self.get_dashboard_stats()

            # Update stat cards
            self.monthly_sales_card.configure(text=f"Ksh {stats['monthly_sales']:,.2f}")
            self.monthly_profit_card.configure(text=f"Ksh {stats['monthly_profit']:,.2f}")
            self.weekly_profit_card.configure(text=f"Ksh {stats['weekly_profit']:,.2f}")
            self.unpaid_credits_card.configure(text=f"Ksh {stats['unpaid_credits']:,.2f}")
            self.daily_sales_card.configure(text=f"Ksh {stats['daily_sales']:,.2f}")

            # Update sales trend chart
            self.update_sales_trend_chart(stats['daily_sales_data'])

            # Update product performance
            self.update_product_performance(stats['top_products'], stats['least_products'])

            # Restart auto-refresh if enabled
            if self.auto_refresh_var.get():
                self.start_auto_refresh()

        except Exception as e:
            print(f"Error refreshing dashboard data: {e}")
    
    def get_dashboard_stats(self):
        """Get dashboard statistics"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Monthly sales
        cursor.execute('''
            SELECT COALESCE(SUM(total_amount), 0) as total
            FROM sales
            WHERE sale_date >= date('now', 'start of month')
        ''')
        monthly_sales = cursor.fetchone()['total']

        # Monthly profit
        cursor.execute('''
            SELECT COALESCE(SUM(profit), 0) as total
            FROM sales
            WHERE sale_date >= date('now', 'start of month')
        ''')
        monthly_profit = cursor.fetchone()['total']
        
        # Weekly profit
        cursor.execute('''
            SELECT COALESCE(SUM(profit), 0) as total
            FROM sales 
            WHERE sale_date >= date('now', '-7 days')
        ''')
        weekly_profit = cursor.fetchone()['total']
        
        # Unpaid credits
        cursor.execute('''
            SELECT COALESCE(SUM(balance_amount), 0) as total
            FROM credits 
            WHERE status = 'unpaid'
        ''')
        unpaid_credits = cursor.fetchone()['total']
        
        # Daily sales
        cursor.execute('''
            SELECT COALESCE(SUM(total_amount), 0) as total
            FROM sales 
            WHERE date(sale_date) = date('now')
        ''')
        daily_sales = cursor.fetchone()['total']
        
        # 7-day sales data
        cursor.execute('''
            SELECT date(sale_date) as sale_date, SUM(total_amount) as total_sales, SUM(profit) as total_profit
            FROM sales
            WHERE sale_date >= date('now', '-6 days')
            GROUP BY date(sale_date)
            ORDER BY sale_date
        ''')
        daily_sales_data = cursor.fetchall()
        
        # Top selling products (last 30 days)
        cursor.execute('''
            SELECT p.name, SUM(si.quantity) as total_sold, SUM(si.total_price) as revenue
            FROM sale_items si
            JOIN products p ON si.product_id = p.id
            JOIN sales s ON si.sale_id = s.id
            WHERE s.sale_date >= date('now', '-30 days')
            GROUP BY p.id, p.name
            ORDER BY total_sold DESC
            LIMIT 5
        ''')
        top_products = cursor.fetchall()
        
        # Least selling products (last 30 days)
        cursor.execute('''
            SELECT p.name, COALESCE(SUM(si.quantity), 0) as total_sold, COALESCE(SUM(si.total_price), 0) as revenue
            FROM products p
            LEFT JOIN sale_items si ON p.id = si.product_id
            LEFT JOIN sales s ON si.sale_id = s.id AND s.sale_date >= date('now', '-30 days')
            WHERE p.is_active = 1
            GROUP BY p.id, p.name
            ORDER BY total_sold ASC
            LIMIT 5
        ''')
        least_products = cursor.fetchall()
        
        conn.close()
        
        return {
            'monthly_sales': monthly_sales,
            'monthly_profit': monthly_profit,
            'weekly_profit': weekly_profit,
            'unpaid_credits': unpaid_credits,
            'daily_sales': daily_sales,
            'daily_sales_data': daily_sales_data,
            'top_products': top_products,
            'least_products': least_products
        }
    
    def update_sales_trend_chart(self, data):
        """Update sales trend chart"""
        self.sales_ax.clear()

        if data:
            # Convert string dates to datetime objects and ensure we have 7 days
            dates = []
            sales = []
            profits = []

            # Get the last 7 days including today
            today = datetime.now().date()
            for i in range(6, -1, -1):  # 6 days ago to today
                target_date = today - timedelta(days=i)
                dates.append(target_date)

                # Find data for this date
                date_str = target_date.strftime('%Y-%m-%d')
                sale_amount = 0.0
                profit_amount = 0.0

                for row in data:
                    if row['sale_date'] == date_str:
                        sale_amount = row['total_sales']
                        profit_amount = row['total_profit']
                        break

                sales.append(sale_amount)
                profits.append(profit_amount)

            # Plot both sales and profit
            sales_line = self.sales_ax.plot(dates, sales, color='#007acc', linewidth=2, marker='o', label='Sales')
            profit_line = self.sales_ax.plot(dates, profits, color='#28a745', linewidth=2, marker='s', label='Profit')

            # Fill areas
            self.sales_ax.fill_between(dates, sales, alpha=0.2, color='#007acc')
            self.sales_ax.fill_between(dates, profits, alpha=0.2, color='#28a745')

            # Format x-axis
            self.sales_ax.xaxis.set_major_formatter(mdates.DateFormatter('%m/%d'))
            self.sales_ax.xaxis.set_major_locator(mdates.DayLocator(interval=1))
            plt.setp(self.sales_ax.xaxis.get_majorticklabels(), rotation=45)

            # Add legend
            self.sales_ax.legend(loc='upper left')

        self.sales_ax.set_title('7-Day Sales & Profit Trend', color='white')
        self.sales_ax.set_xlabel('Date', color='white')
        self.sales_ax.set_ylabel('Amount (Ksh)', color='white')
        self.sales_ax.grid(True, alpha=0.3)

        self.sales_fig.tight_layout()
        self.sales_canvas.draw()
    
    def update_product_performance(self, top_products, least_products):
        """Update product performance display"""
        # Clear existing widgets
        for widget in self.top_products_frame.winfo_children():
            widget.destroy()
        for widget in self.least_products_frame.winfo_children():
            widget.destroy()
        
        # Display top products
        for i, product in enumerate(top_products):
            product_frame = ctk.CTkFrame(self.top_products_frame)
            product_frame.pack(fill="x", pady=2)

            info_label = ctk.CTkLabel(
                product_frame,
                text=f"{i+1}. {product['name']}",
                font=ctk.CTkFont(size=12)
            )
            info_label.pack(side="left", padx=10, pady=5)

            stats_label = ctk.CTkLabel(
                product_frame,
                text=f"{product['total_sold']} units - Ksh {product['revenue']:,.2f}",
                font=ctk.CTkFont(size=11),
                text_color="gray"
            )
            stats_label.pack(side="right", padx=10, pady=5)
        
        # Display least products
        for i, product in enumerate(least_products):
            product_frame = ctk.CTkFrame(self.least_products_frame)
            product_frame.pack(fill="x", pady=2)
            
            info_label = ctk.CTkLabel(
                product_frame,
                text=f"{i+1}. {product['name']}",
                font=ctk.CTkFont(size=12)
            )
            info_label.pack(side="left", padx=10, pady=5)
            
            stats_label = ctk.CTkLabel(
                product_frame,
                text=f"{product['total_sold']} units - Ksh {product['revenue']:,.2f}",
                font=ctk.CTkFont(size=11),
                text_color="gray"
            )
            stats_label.pack(side="right", padx=10, pady=5)
