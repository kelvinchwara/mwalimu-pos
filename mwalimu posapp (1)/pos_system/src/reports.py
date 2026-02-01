import customtkinter as ctk
from tkinter import messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import matplotlib.dates as mdates
from datetime import datetime, timedelta
import sqlite3
import time

class Reports(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent)
        
        self.app = app
        self.db = app.db

        # Auto-refresh settings
        self.auto_refresh_job = None
        self.auto_refresh_interval = 30000  # 30 seconds

        # Configure grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # Create UI components
        self.create_header()
        self.create_toolbar()
        self.create_content()
        
        # Load initial data
        self.refresh_data()

        # Start auto-refresh
        self.start_auto_refresh()
    
    def create_header(self):
        """Create reports header"""
        header_frame = ctk.CTkFrame(self)
        header_frame.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="Reports & Analytics",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(side="left", padx=20, pady=15)
        
        # Export button
        export_btn = ctk.CTkButton(
            header_frame,
            text="📊 Export Report",
            command=self.export_report,
            width=120
        )
        export_btn.pack(side="right", padx=20, pady=15)
    
    def create_toolbar(self):
        """Create toolbar with date filters"""
        toolbar_frame = ctk.CTkFrame(self, height=80)
        toolbar_frame.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        toolbar_frame.grid_propagate(False)
        
        # Report type
        report_label = ctk.CTkLabel(toolbar_frame, text="Report Type:")
        report_label.pack(side="left", padx=(20, 5), pady=10)
        
        self.report_var = ctk.StringVar(value="Sales Overview")
        self.report_combo = ctk.CTkComboBox(
            toolbar_frame,
            variable=self.report_var,
            values=[
                "Sales Overview",
                "Product Performance",
                "Customer Analysis",
                "Payment Methods",
                "Profit Analysis",
                "Inventory Report"
            ],
            width=180
        )
        self.report_combo.pack(side="left", padx=5, pady=10)
        self.report_combo.bind("<<ComboboxSelected>>", self.on_report_change)
        
        # Date range
        date_label = ctk.CTkLabel(toolbar_frame, text="Period:")
        date_label.pack(side="left", padx=(20, 5), pady=10)
        
        self.period_var = ctk.StringVar(value="This Month")
        self.period_combo = ctk.CTkComboBox(
            toolbar_frame,
            variable=self.period_var,
            values=["Today", "This Week", "This Month", "Last Month", "This Year", "Custom"],
            width=120
        )
        self.period_combo.pack(side="left", padx=5, pady=10)
        self.period_combo.bind("<<ComboboxSelected>>", self.on_period_change)
        
        # Auto-refresh toggle
        self.auto_refresh_var = ctk.BooleanVar(value=True)
        auto_refresh_check = ctk.CTkCheckBox(
            toolbar_frame,
            text="Auto-refresh",
            variable=self.auto_refresh_var,
            command=self.toggle_auto_refresh,
            width=100
        )
        auto_refresh_check.pack(side="right", padx=(0, 10), pady=10)

        # Refresh button
        refresh_btn = ctk.CTkButton(
            toolbar_frame,
            text="🔄 Refresh",
            command=self.refresh_data,
            width=100
        )
        refresh_btn.pack(side="right", padx=(0, 20), pady=10)
    
    def create_content(self):
        """Create main content area with charts"""
        # Content scrollable frame
        self.content_scroll = ctk.CTkScrollableFrame(self, height=500)
        self.content_scroll.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 20))
        
        # Charts container
        self.charts_container = ctk.CTkFrame(self.content_scroll)
        self.charts_container.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Create initial charts
        self.create_sales_overview_charts()
    
    def create_sales_overview_charts(self):
        """Create sales overview charts"""
        # Clear existing widgets
        for widget in self.charts_container.winfo_children():
            widget.destroy()

        # Inventory financial summary cards
        self.create_inventory_summary_cards()

        # Sales trend chart
        self.create_sales_trend_chart()

        # Sales by category chart
        self.create_category_chart()

        # Payment methods chart
        self.create_payment_methods_chart()

        # Top products chart
        self.create_top_products_chart()
    
    def create_sales_trend_chart(self):
        """Create sales trend chart"""
        chart_frame = ctk.CTkFrame(self.charts_container)
        chart_frame.pack(fill="x", pady=10)
        
        title_label = ctk.CTkLabel(
            chart_frame,
            text="Sales Trend",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(pady=10)
        
        # Create matplotlib figure
        self.trend_fig = Figure(figsize=(10, 4), dpi=80, facecolor='#1a1a1a')
        self.trend_ax = self.trend_fig.add_subplot(111)
        
        # Style the chart
        self.trend_ax.set_facecolor('#2d2d2d')
        self.trend_fig.patch.set_facecolor('#1a1a1a')
        self.trend_ax.tick_params(colors='white')
        self.trend_ax.spines['bottom'].set_color('white')
        self.trend_ax.spines['top'].set_color('white')
        self.trend_ax.spines['left'].set_color('white')
        self.trend_ax.spines['right'].set_color('white')
        self.trend_ax.xaxis.label.set_color('white')
        self.trend_ax.yaxis.label.set_color('white')
        self.trend_ax.title.set_color('white')
        
        # Embed in tkinter
        canvas = FigureCanvasTkAgg(self.trend_fig, chart_frame)
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        # Load and display data
        self.update_sales_trend_chart()
    
    def create_category_chart(self):
        """Create sales by category chart"""
        chart_frame = ctk.CTkFrame(self.charts_container)
        chart_frame.pack(fill="x", pady=10)
        
        title_label = ctk.CTkLabel(
            chart_frame,
            text="Sales by Category",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(pady=10)
        
        # Create matplotlib figure
        self.category_fig = Figure(figsize=(6, 4), dpi=80, facecolor='#1a1a1a')
        self.category_ax = self.category_fig.add_subplot(111)
        
        # Style the chart
        self.category_ax.set_facecolor('#2d2d2d')
        self.category_fig.patch.set_facecolor('#1a1a1a')
        self.category_ax.tick_params(colors='white')
        self.category_ax.spines['bottom'].set_color('white')
        self.category_ax.spines['top'].set_color('white')
        self.category_ax.spines['left'].set_color('white')
        self.category_ax.spines['right'].set_color('white')
        self.category_ax.xaxis.label.set_color('white')
        self.category_ax.yaxis.label.set_color('white')
        self.category_ax.title.set_color('white')
        
        # Embed in tkinter
        canvas = FigureCanvasTkAgg(self.category_fig, chart_frame)
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        # Load and display data
        self.update_category_chart()
    
    def create_payment_methods_chart(self):
        """Create payment methods chart"""
        chart_frame = ctk.CTkFrame(self.charts_container)
        chart_frame.pack(fill="x", pady=10)
        
        title_label = ctk.CTkLabel(
            chart_frame,
            text="Payment Methods Distribution",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(pady=10)
        
        # Create matplotlib figure
        self.payment_fig = Figure(figsize=(6, 4), dpi=80, facecolor='#1a1a1a')
        self.payment_ax = self.payment_fig.add_subplot(111)
        
        # Style the chart
        self.payment_ax.set_facecolor('#2d2d2d')
        self.payment_fig.patch.set_facecolor('#1a1a1a')
        self.payment_ax.tick_params(colors='white')
        self.payment_ax.spines['bottom'].set_color('white')
        self.payment_ax.spines['top'].set_color('white')
        self.payment_ax.spines['left'].set_color('white')
        self.payment_ax.spines['right'].set_color('white')
        self.payment_ax.xaxis.label.set_color('white')
        self.payment_ax.yaxis.label.set_color('white')
        self.payment_ax.title.set_color('white')
        
        # Embed in tkinter
        canvas = FigureCanvasTkAgg(self.payment_fig, chart_frame)
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        # Load and display data
        self.update_payment_methods_chart()
    
    def create_top_products_chart(self):
        """Create top products chart"""
        chart_frame = ctk.CTkFrame(self.charts_container)
        chart_frame.pack(fill="x", pady=10)
        
        title_label = ctk.CTkLabel(
            chart_frame,
            text="Top Selling Products",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(pady=10)
        
        # Create matplotlib figure
        self.products_fig = Figure(figsize=(8, 4), dpi=80, facecolor='#1a1a1a')
        self.products_ax = self.products_fig.add_subplot(111)
        
        # Style the chart
        self.products_ax.set_facecolor('#2d2d2d')
        self.products_fig.patch.set_facecolor('#1a1a1a')
        self.products_ax.tick_params(colors='white')
        self.products_ax.spines['bottom'].set_color('white')
        self.products_ax.spines['top'].set_color('white')
        self.products_ax.spines['left'].set_color('white')
        self.products_ax.spines['right'].set_color('white')
        self.products_ax.xaxis.label.set_color('white')
        self.products_ax.yaxis.label.set_color('white')
        self.products_ax.title.set_color('white')
        
        # Embed in tkinter
        canvas = FigureCanvasTkAgg(self.products_fig, chart_frame)
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        # Load and display data
        self.update_top_products_chart()
    
    def update_sales_trend_chart(self):
        """Update sales trend chart"""
        self.trend_ax.clear()

        conn = self.db.get_connection()
        cursor = conn.cursor()

        # Get sales data for the selected period
        period_filter = self.get_period_filter()

        cursor.execute(f'''
            SELECT date(sale_date) as sale_date, SUM(total_amount) as total_sales, SUM(profit) as total_profit
            FROM sales
            WHERE {period_filter}
            GROUP BY date(sale_date)
            ORDER BY sale_date
        ''')
        sales_data = cursor.fetchall()
        conn.close()

        if sales_data:
            # Convert string dates to datetime objects and ensure we have all dates for the period
            dates = []
            sales = []
            profits = []

            # If period is "This Week", ensure we have exactly 7 days
            if self.period_var.get() == "This Week":
                # Get the last 7 days including today
                today = datetime.now().date()
                for i in range(6, -1, -1):  # 6 days ago to today
                    target_date = today - timedelta(days=i)
                    dates.append(target_date)

                    # Find data for this date
                    date_str = target_date.strftime('%Y-%m-%d')
                    sale_amount = 0.0
                    profit_amount = 0.0

                    for row in sales_data:
                        if row['sale_date'] == date_str:
                            sale_amount = row['total_sales']
                            profit_amount = row['total_profit']
                            break

                    sales.append(sale_amount)
                    profits.append(profit_amount)
            else:
                # For other periods, use the data as-is but convert dates
                for row in sales_data:
                    dates.append(datetime.strptime(row['sale_date'], '%Y-%m-%d').date())
                    sales.append(row['total_sales'])
                    profits.append(row['total_profit'])

            # Plot both sales and profit
            sales_line = self.trend_ax.plot(dates, sales, color='#007acc', linewidth=2, marker='o', label='Sales')
            profit_line = self.trend_ax.plot(dates, profits, color='#28a745', linewidth=2, marker='s', label='Profit')

            # Fill areas
            self.trend_ax.fill_between(dates, sales, alpha=0.2, color='#007acc')
            self.trend_ax.fill_between(dates, profits, alpha=0.2, color='#28a745')

            # Format x-axis
            self.trend_ax.xaxis.set_major_formatter(mdates.DateFormatter('%m/%d'))
            self.trend_ax.xaxis.set_major_locator(mdates.DayLocator(interval=1))
            plt.setp(self.trend_ax.xaxis.get_majorticklabels(), rotation=45)

            # Add legend
            self.trend_ax.legend(loc='upper left')

        self.trend_ax.set_title('7-Day Sales & Profit Trend', color='white')
        self.trend_ax.set_xlabel('Date', color='white')
        self.trend_ax.set_ylabel('Amount (Ksh)', color='white')
        self.trend_ax.grid(True, alpha=0.3)

        self.trend_fig.tight_layout()
        self.trend_fig.canvas.draw()
    
    def update_category_chart(self):
        """Update category chart"""
        self.category_ax.clear()
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        period_filter = self.get_period_filter()
        
        cursor.execute(f'''
            SELECT c.name, SUM(si.total_price) as total_sales
            FROM categories c
            JOIN products p ON c.id = p.category_id
            JOIN sale_items si ON p.id = si.product_id
            JOIN sales s ON si.sale_id = s.id
            WHERE {period_filter}
            GROUP BY c.id, c.name
            ORDER BY total_sales DESC
            LIMIT 10
        ''')
        category_data = cursor.fetchall()
        conn.close()
        
        if category_data:
            categories = [row['name'] for row in category_data]
            sales = [row['total_sales'] for row in category_data]
            
            # Create bar chart
            bars = self.category_ax.bar(categories, sales, color='#28a745', alpha=0.7)
            
            # Rotate x-axis labels
            plt.setp(self.category_ax.xaxis.get_majorticklabels(), rotation=45, ha='right')
        
        self.category_ax.set_title('Sales by Category', color='white')
        self.category_ax.set_xlabel('Category', color='white')
        self.category_ax.set_ylabel('Sales (₦)', color='white')
        self.category_ax.grid(True, alpha=0.3)
        
        self.category_fig.tight_layout()
        self.category_fig.canvas.draw()
    
    def update_payment_methods_chart(self):
        """Update payment methods chart"""
        self.payment_ax.clear()
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        period_filter = self.get_period_filter()
        
        cursor.execute(f'''
            SELECT payment_method, COUNT(*) as count, SUM(total_amount) as total
            FROM sales 
            WHERE {period_filter}
            GROUP BY payment_method
            ORDER BY total DESC
        ''')
        payment_data = cursor.fetchall()
        conn.close()
        
        if payment_data:
            methods = [row['payment_method'] for row in payment_data]
            totals = [row['total'] for row in payment_data]
            
            # Create pie chart
            colors = ['#007acc', '#28a745', '#ffc107', '#dc3545', '#17a2b8']
            self.payment_ax.pie(totals, labels=methods, autopct='%1.1f%%', colors=colors[:len(methods)])
        
        self.payment_ax.set_title('Payment Methods Distribution', color='white')
        
        self.payment_fig.tight_layout()
        self.payment_fig.canvas.draw()
    
    def update_top_products_chart(self):
        """Update top products chart"""
        self.products_ax.clear()
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        period_filter = self.get_period_filter()
        
        cursor.execute(f'''
            SELECT p.name, SUM(si.quantity) as total_sold, SUM(si.total_price) as revenue
            FROM sale_items si
            JOIN products p ON si.product_id = p.id
            JOIN sales s ON si.sale_id = s.id
            WHERE {period_filter}
            GROUP BY p.id, p.name
            ORDER BY total_sold DESC
            LIMIT 10
        ''')
        product_data = cursor.fetchall()
        conn.close()
        
        if product_data:
            products = [row['name'][:15] + "..." if len(row['name']) > 15 else row['name'] 
                       for row in product_data]
            quantities = [row['total_sold'] for row in product_data]
            
            # Create horizontal bar chart
            bars = self.products_ax.barh(products, quantities, color='#ffc107', alpha=0.7)
        
        self.products_ax.set_title('Top Selling Products (by quantity)', color='white')
        self.products_ax.set_xlabel('Quantity Sold', color='white')
        self.products_ax.grid(True, alpha=0.3)
        
        self.products_fig.tight_layout()
        self.products_fig.canvas.draw()
    
    def get_period_filter(self):
        """Get SQL filter for selected period"""
        period = self.period_var.get()
        
        if period == "Today":
            return "date(sale_date) = date('now')"
        elif period == "This Week":
            return "sale_date >= date('now', '-7 days')"
        elif period == "This Month":
            return "sale_date >= date('now', 'start of month')"
        elif period == "Last Month":
            return "sale_date >= date('now', 'start of month', '-1 month') AND sale_date < date('now', 'start of month')"
        elif period == "This Year":
            return "sale_date >= date('now', 'start of year')"
        else:  # Custom or default
            return "sale_date >= date('now', '-30 days')"
    
    def on_report_change(self, event):
        """Handle report type change"""
        report_type = self.report_var.get()
        
        # Clear existing charts
        for widget in self.charts_container.winfo_children():
            widget.destroy()
        
        # Create charts based on report type
        if report_type == "Sales Overview":
            self.create_sales_overview_charts()
        elif report_type == "Product Performance":
            self.create_product_performance_charts()
        elif report_type == "Customer Analysis":
            self.create_customer_analysis_charts()
        elif report_type == "Payment Methods":
            self.create_payment_analysis_charts()
        elif report_type == "Profit Analysis":
            self.create_profit_analysis_charts()
        elif report_type == "Inventory Report":
            self.create_inventory_report_charts()
    
    def on_period_change(self, event):
        """Handle period change"""
        self.refresh_data()
    
    def create_product_performance_charts(self):
        """Create product performance charts"""
        # Similar implementation for product performance
        self.create_sales_overview_charts()  # Placeholder
    
    def create_customer_analysis_charts(self):
        """Create customer analysis charts"""
        # Similar implementation for customer analysis
        self.create_sales_overview_charts()  # Placeholder
    
    def create_payment_analysis_charts(self):
        """Create payment analysis charts"""
        # Similar implementation for payment analysis
        self.create_sales_overview_charts()  # Placeholder
    
    def create_profit_analysis_charts(self):
        """Create profit analysis charts"""
        # Similar implementation for profit analysis
        self.create_sales_overview_charts()  # Placeholder
    
    def create_inventory_summary_cards(self):
        """Create inventory financial summary cards"""
        # Create summary cards container
        summary_frame = ctk.CTkFrame(self.charts_container)
        summary_frame.pack(fill="x", pady=10, padx=10)

        # Create title
        title_label = ctk.CTkLabel(
            summary_frame,
            text="Inventory Financial Summary",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title_label.pack(pady=(20, 30))

        # Create cards container
        cards_frame = ctk.CTkFrame(summary_frame, fg_color="transparent")
        cards_frame.pack(fill="x", padx=20, pady=(0, 20))

        # Configure grid for cards (2x2 layout)
        cards_frame.grid_columnconfigure(0, weight=1)
        cards_frame.grid_columnconfigure(1, weight=1)
        cards_frame.grid_rowconfigure(0, weight=1)
        cards_frame.grid_rowconfigure(1, weight=1)

        # Get data
        total_cost = self.get_total_inventory_cost()
        total_revenue = self.get_total_revenue()
        expected_profit = self.get_expected_profit()
        total_profit = self.get_total_profit()

        # Create summary cards
        self.create_summary_card(cards_frame, "Total Inventory Cost", f"Ksh {total_cost:,.2f}", 0, 0, "#dc3545")
        self.create_summary_card(cards_frame, "Total Revenue", f"Ksh {total_revenue:,.2f}", 0, 1, "#28a745")
        self.create_summary_card(cards_frame, "Expected Profit", f"Ksh {expected_profit:,.2f}", 1, 0, "#ffc107")
        self.create_summary_card(cards_frame, "Total Profit Earned", f"Ksh {total_profit:,.2f}", 1, 1, "#007acc")

    def create_inventory_report_charts(self):
        """Create inventory report bar charts"""
        # Clear existing widgets
        for widget in self.charts_container.winfo_children():
            widget.destroy()

        # Get data
        total_cost = self.get_total_inventory_cost()
        total_revenue = self.get_total_revenue()
        expected_profit = self.get_expected_profit()
        total_profit = self.get_total_profit()

        # Create charts
        self.create_inventory_cost_chart(total_cost)
        self.create_total_revenue_chart(total_revenue)
        self.create_expected_profit_chart(expected_profit)
        self.create_total_profit_chart(total_profit)

    def create_inventory_cost_chart(self, total_cost):
        """Create inventory cost bar chart"""
        chart_frame = ctk.CTkFrame(self.charts_container)
        chart_frame.pack(fill="x", pady=10)

        title_label = ctk.CTkLabel(
            chart_frame,
            text="Total Inventory Cost",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(pady=10)

        # Create matplotlib figure
        fig = Figure(figsize=(8, 4), dpi=80, facecolor='#1a1a1a')
        ax = fig.add_subplot(111)

        # Style the chart
        ax.set_facecolor('#2d2d2d')
        fig.patch.set_facecolor('#1a1a1a')
        ax.tick_params(colors='white')
        ax.spines['bottom'].set_color('white')
        ax.spines['top'].set_color('white')
        ax.spines['left'].set_color('white')
        ax.spines['right'].set_color('white')
        ax.xaxis.label.set_color('white')
        ax.yaxis.label.set_color('white')
        ax.title.set_color('white')

        # Create bar chart
        bars = ax.bar(['Total Cost'], [total_cost], color='#dc3545', alpha=0.7, width=0.5)

        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + (height * 0.01),
                   f'Ksh {height:,.0f}', ha='center', va='bottom', color='white', fontweight='bold')

        ax.set_title('Total Inventory Cost', color='white', fontsize=14)
        ax.set_ylabel('Amount (Ksh)', color='white')
        ax.grid(True, alpha=0.3)

        # Embed in tkinter
        canvas = FigureCanvasTkAgg(fig, chart_frame)
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=15, pady=(0, 15))

    def create_total_revenue_chart(self, total_revenue):
        """Create total revenue bar chart"""
        chart_frame = ctk.CTkFrame(self.charts_container)
        chart_frame.pack(fill="x", pady=10)

        title_label = ctk.CTkLabel(
            chart_frame,
            text="Total Revenue",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(pady=10)

        # Create matplotlib figure
        fig = Figure(figsize=(8, 4), dpi=80, facecolor='#1a1a1a')
        ax = fig.add_subplot(111)

        # Style the chart
        ax.set_facecolor('#2d2d2d')
        fig.patch.set_facecolor('#1a1a1a')
        ax.tick_params(colors='white')
        ax.spines['bottom'].set_color('white')
        ax.spines['top'].set_color('white')
        ax.spines['left'].set_color('white')
        ax.spines['right'].set_color('white')
        ax.xaxis.label.set_color('white')
        ax.yaxis.label.set_color('white')
        ax.title.set_color('white')

        # Create bar chart
        bars = ax.bar(['Total Revenue'], [total_revenue], color='#28a745', alpha=0.7, width=0.5)

        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + (height * 0.01),
                   f'Ksh {height:,.0f}', ha='center', va='bottom', color='white', fontweight='bold')

        ax.set_title('Total Revenue from Sales', color='white', fontsize=14)
        ax.set_ylabel('Amount (Ksh)', color='white')
        ax.grid(True, alpha=0.3)

        # Embed in tkinter
        canvas = FigureCanvasTkAgg(fig, chart_frame)
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=15, pady=(0, 15))

    def create_expected_profit_chart(self, expected_profit):
        """Create expected profit bar chart"""
        chart_frame = ctk.CTkFrame(self.charts_container)
        chart_frame.pack(fill="x", pady=10)

        title_label = ctk.CTkLabel(
            chart_frame,
            text="Expected Profit",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(pady=10)

        # Create matplotlib figure
        fig = Figure(figsize=(8, 4), dpi=80, facecolor='#1a1a1a')
        ax = fig.add_subplot(111)

        # Style the chart
        ax.set_facecolor('#2d2d2d')
        fig.patch.set_facecolor('#1a1a1a')
        ax.tick_params(colors='white')
        ax.spines['bottom'].set_color('white')
        ax.spines['top'].set_color('white')
        ax.spines['left'].set_color('white')
        ax.spines['right'].set_color('white')
        ax.xaxis.label.set_color('white')
        ax.yaxis.label.set_color('white')
        ax.title.set_color('white')

        # Create bar chart
        bars = ax.bar(['Expected Profit'], [expected_profit], color='#ffc107', alpha=0.7, width=0.5)

        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + (height * 0.01),
                   f'Ksh {height:,.0f}', ha='center', va='bottom', color='white', fontweight='bold')

        ax.set_title('Expected Profit from Current Inventory', color='white', fontsize=14)
        ax.set_ylabel('Amount (Ksh)', color='white')
        ax.grid(True, alpha=0.3)

        # Embed in tkinter
        canvas = FigureCanvasTkAgg(fig, chart_frame)
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=15, pady=(0, 15))

    def create_total_profit_chart(self, total_profit):
        """Create total profit earned bar chart"""
        chart_frame = ctk.CTkFrame(self.charts_container)
        chart_frame.pack(fill="x", pady=10)

        title_label = ctk.CTkLabel(
            chart_frame,
            text="Total Profit Earned",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(pady=10)

        # Create matplotlib figure
        fig = Figure(figsize=(8, 4), dpi=80, facecolor='#1a1a1a')
        ax = fig.add_subplot(111)

        # Style the chart
        ax.set_facecolor('#2d2d2d')
        fig.patch.set_facecolor('#1a1a1a')
        ax.tick_params(colors='white')
        ax.spines['bottom'].set_color('white')
        ax.spines['top'].set_color('white')
        ax.spines['left'].set_color('white')
        ax.spines['right'].set_color('white')
        ax.xaxis.label.set_color('white')
        ax.yaxis.label.set_color('white')
        ax.title.set_color('white')

        # Create bar chart
        bars = ax.bar(['Total Profit'], [total_profit], color='#007acc', alpha=0.7, width=0.5)

        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + (height * 0.01),
                   f'Ksh {height:,.0f}', ha='center', va='bottom', color='white', fontweight='bold')

        ax.set_title('Total Profit Earned from Sales', color='white', fontsize=14)
        ax.set_ylabel('Amount (Ksh)', color='white')
        ax.grid(True, alpha=0.3)

        # Embed in tkinter
        canvas = FigureCanvasTkAgg(fig, chart_frame)
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=15, pady=(0, 15))

    def create_summary_card(self, parent, title, value, row, col, color):
        """Create a summary card widget"""
        card_frame = ctk.CTkFrame(parent, border_width=2, border_color=color)
        card_frame.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")

        # Title
        title_label = ctk.CTkLabel(
            card_frame,
            text=title,
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=color
        )
        title_label.pack(pady=(15, 5))

        # Value
        value_label = ctk.CTkLabel(
            card_frame,
            text=value,
            font=ctk.CTkFont(size=20, weight="bold")
        )
        value_label.pack(pady=(0, 15))

    def get_total_inventory_cost(self):
        """Calculate total cost of all inventory"""
        conn = self.db.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT COALESCE(SUM(cost_price * stock_quantity), 0) as total_cost
            FROM products
            WHERE is_active = 1
        ''')
        result = cursor.fetchone()
        conn.close()

        return result['total_cost'] if result else 0.0

    def get_total_revenue(self):
        """Calculate total revenue from all sales"""
        conn = self.db.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT COALESCE(SUM(total_amount), 0) as total_revenue
            FROM sales
        ''')
        result = cursor.fetchone()
        conn.close()

        return result['total_revenue'] if result else 0.0

    def get_expected_profit(self):
        """Calculate expected profit from current inventory"""
        conn = self.db.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT COALESCE(SUM((selling_price - cost_price) * stock_quantity), 0) as expected_profit
            FROM products
            WHERE is_active = 1
        ''')
        result = cursor.fetchone()
        conn.close()

        return result['expected_profit'] if result else 0.0

    def get_total_profit(self):
        """Calculate total profit earned from sales"""
        conn = self.db.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT COALESCE(SUM(profit), 0) as total_profit
            FROM sales
        ''')
        result = cursor.fetchone()
        conn.close()

        return result['total_profit'] if result else 0.0

    def export_report(self):
        """Export report to file"""
        messagebox.showinfo("Export", "Report export functionality would be implemented here")
    
    def refresh_data(self):
        """Refresh all charts data"""
        # Update current report
        self.on_report_change(None)

    def start_auto_refresh(self):
        """Start auto-refresh timer"""
        if self.auto_refresh_job is None:
            self.auto_refresh_job = self.after(self.auto_refresh_interval, self.auto_refresh)

    def stop_auto_refresh(self):
        """Stop auto-refresh timer"""
        if self.auto_refresh_job:
            self.after_cancel(self.auto_refresh_job)
            self.auto_refresh_job = None

    def auto_refresh(self):
        """Auto-refresh callback"""
        if self.auto_refresh_job:
            self.refresh_data()
            # Schedule next refresh
            self.auto_refresh_job = self.after(self.auto_refresh_interval, self.auto_refresh)

    def toggle_auto_refresh(self):
        """Toggle auto-refresh on/off"""
        if self.auto_refresh_var.get():
            self.start_auto_refresh()
        else:
            self.stop_auto_refresh()
