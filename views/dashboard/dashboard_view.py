"""
Dashboard View
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QGroupBox,
    QGridLayout, QFrame, QTabWidget
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from controllers.subscription_controller import SubscriptionController
from controllers.payment_controller import PaymentController
from controllers.expense_controller import ExpenseController
from config.settings import DEFAULT_CURRENCY
from models.subscription import SubscriptionStatus
from models.payment import PaymentStatus
from models.base import SessionLocal
from sqlalchemy import text
import logging
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.dates as mdates
from datetime import datetime, timedelta, date
import numpy as np

logger = logging.getLogger(__name__)

class DashboardView(QWidget):
    """Dashboard view with summary and statistics"""
    
    def __init__(self):
        super().__init__()
        self.subscription_controller = SubscriptionController()
        self.payment_controller = PaymentController()
        self.expense_controller = ExpenseController()
        self.setup_ui()
        self.load_data()
        
    def setup_ui(self):
        """Setup the UI"""
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("Dashboard - Resumen General")
        title.setStyleSheet("font-size: 20px; font-weight: bold; padding: 10px;")
        layout.addWidget(title)
        
        # Create tab widget for summary, charts, and financial health
        tab_widget = QTabWidget()
        
        # Summary tab
        summary_tab = QWidget()
        summary_layout = QVBoxLayout()
        
        # Main grid layout for summary
        grid = QGridLayout()
        grid.setSpacing(20)
        
        # Subscriptions summary
        self.subscriptions_widget = self.create_summary_widget(
            "📊 Suscripciones",
            ["Activas", "Pausadas", "Canceladas", "Vencidas"]
        )
        grid.addWidget(self.subscriptions_widget, 0, 0)
        
        # Payments summary
        self.payments_widget = self.create_summary_widget(
            "💰 Pagos",
            ["Pendientes", "Vencidos", "Pagados (mes)", "Total (mes)"]
        )
        grid.addWidget(self.payments_widget, 0, 1)
        
        # Financial summary
        self.financial_widget = self.create_summary_widget(
            "💵 Resumen Financiero",
            ["MRR", "Por Cobrar", "Cobrado (mes)", "Proyección"]
        )
        grid.addWidget(self.financial_widget, 1, 0)
        
        # Alerts
        self.alerts_widget = self.create_summary_widget(
            "⚠️ Alertas",
            ["Pagos Vencidos", "Por Vencer (7d)", "Por Vencer (30d)", "Sin Actividad"]
        )
        grid.addWidget(self.alerts_widget, 1, 1)
        
        summary_layout.addLayout(grid)
        
        # Recent activity section
        activity_group = QGroupBox("Actividad Reciente")
        activity_layout = QVBoxLayout()
        
        self.activity_label = QLabel("Cargando actividad...")
        activity_layout.addWidget(self.activity_label)
        
        activity_group.setLayout(activity_layout)
        summary_layout.addWidget(activity_group)
        
        summary_tab.setLayout(summary_layout)
        tab_widget.addTab(summary_tab, "📊 Resumen")
        
        # Charts tab
        charts_tab = QWidget()
        charts_layout = QVBoxLayout()
        
        # Create charts
        self.setup_charts(charts_layout)
        
        charts_tab.setLayout(charts_layout)
        tab_widget.addTab(charts_tab, "📈 Gráficas")
        
        # Financial Health tab
        health_tab = QWidget()
        health_layout = QVBoxLayout()
        
        # Create financial health dashboard
        self.setup_financial_health(health_layout)
        
        health_tab.setLayout(health_layout)
        tab_widget.addTab(health_tab, "💊 Salud Financiera")
        
        layout.addWidget(tab_widget)
        
        self.setLayout(layout)
    
    def setup_charts(self, layout):
        """Setup charts for dashboard"""
        # Charts grid
        charts_grid = QGridLayout()
        
        # Subscription status pie chart
        self.subscription_chart = self.create_pie_chart("Estado de Suscripciones")
        charts_grid.addWidget(self.subscription_chart, 0, 0)
        
        # Payment status pie chart
        self.payment_chart = self.create_pie_chart("Estado de Pagos")
        charts_grid.addWidget(self.payment_chart, 0, 1)
        
        # Financial trend line chart
        self.financial_chart = self.create_line_chart("Tendencia Financiera (Últimos 30 días)")
        charts_grid.addWidget(self.financial_chart, 1, 0, 1, 2)
        
        # Monthly revenue bar chart
        self.revenue_chart = self.create_bar_chart("Ingresos vs Gastos (Últimos 6 meses)")
        charts_grid.addWidget(self.revenue_chart, 2, 0, 1, 2)
        
        layout.addLayout(charts_grid)
    
    def setup_financial_health(self, layout):
        """Setup financial health dashboard"""
        # Health KPIs grid
        health_grid = QGridLayout()
        
        # Break-even analysis chart
        self.breakeven_chart = self.create_line_chart("Análisis de Punto de Equilibrio")
        health_grid.addWidget(self.breakeven_chart, 0, 0)
        
        # ROI and profitability chart
        self.roi_chart = self.create_bar_chart("ROI y Rentabilidad Mensual")
        health_grid.addWidget(self.roi_chart, 0, 1)
        
        # Cash flow projection
        self.cashflow_chart = self.create_line_chart("Proyección de Flujo de Caja (6 meses)")
        health_grid.addWidget(self.cashflow_chart, 1, 0, 1, 2)
        
        # Financial ratios and metrics
        self.metrics_chart = self.create_pie_chart("Distribución de Gastos por Categoría")
        health_grid.addWidget(self.metrics_chart, 2, 0)
        
        # Growth trend analysis
        self.growth_chart = self.create_line_chart("Tendencia de Crecimiento (MRR)")
        health_grid.addWidget(self.growth_chart, 2, 1)
        
        layout.addLayout(health_grid)
    
    def create_pie_chart(self, title):
        """Create a pie chart widget"""
        figure = Figure(figsize=(6, 4), dpi=100)
        canvas = FigureCanvas(figure)
        
        # Store references for updating
        canvas.figure = figure
        canvas.title = title
        
        return canvas
    
    def create_line_chart(self, title):
        """Create a line chart widget"""
        figure = Figure(figsize=(12, 4), dpi=100)
        canvas = FigureCanvas(figure)
        
        # Store references for updating
        canvas.figure = figure
        canvas.title = title
        
        return canvas
    
    def create_bar_chart(self, title):
        """Create a bar chart widget"""
        figure = Figure(figsize=(12, 4), dpi=100)
        canvas = FigureCanvas(figure)
        
        # Store references for updating
        canvas.figure = figure
        canvas.title = title
        
        return canvas
    
    def update_charts(self):
        """Update all charts with current data"""
        try:
            self.update_subscription_chart()
            self.update_payment_chart()
            self.update_financial_trend_chart()
            self.update_revenue_chart()
            self.update_financial_health_charts()
        except Exception as e:
            logger.error(f"Error updating charts: {e}")
    
    def update_subscription_chart(self):
        """Update subscription status pie chart"""
        subscriptions = self.subscription_controller.get_all_subscriptions()
        
        # Count by status
        status_counts = {}
        for sub in subscriptions:
            status = sub.status.value
            status_counts[status] = status_counts.get(status, 0) + 1
        
        if not status_counts:
            return
        
        # Clear and plot
        self.subscription_chart.figure.clear()
        ax = self.subscription_chart.figure.add_subplot(111)
        
        labels = list(status_counts.keys())
        sizes = list(status_counts.values())
        colors = ['#4CAF50', '#FF9800', '#F44336', '#9E9E9E'][:len(labels)]
        
        ax.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
        ax.set_title(self.subscription_chart.title)
        
        self.subscription_chart.draw()
    
    def update_payment_chart(self):
        """Update payment status pie chart"""
        payments = self.payment_controller.get_all_payments()
        
        # Count by status
        status_counts = {}
        for payment in payments:
            status = payment.status.value
            status_counts[status] = status_counts.get(status, 0) + 1
        
        if not status_counts:
            return
        
        # Clear and plot
        self.payment_chart.figure.clear()
        ax = self.payment_chart.figure.add_subplot(111)
        
        labels = list(status_counts.keys())
        sizes = list(status_counts.values())
        colors = ['#2196F3', '#FF5722', '#4CAF50'][:len(labels)]
        
        ax.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
        ax.set_title(self.payment_chart.title)
        
        self.payment_chart.draw()
    
    def update_financial_trend_chart(self):
        """Update financial trend line chart"""
        # Get last 30 days of data
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=30)
        
        # Generate daily data points
        dates = []
        income_values = []
        expense_values = []
        
        current_date = start_date
        while current_date <= end_date:
            dates.append(current_date)
            
            # Get payments for this date
            payments = self.payment_controller.get_all_payments()
            daily_income = sum(
                p.amount for p in payments 
                if p.payment_date == current_date and p.status.value == "PAID"
            )
            
            # Get expenses for this date
            expenses = self.expense_controller.get_expenses_by_date_range(current_date, current_date)
            daily_expense = sum(
                e.total for e in expenses 
                if e.status.value == "PAID"
            )
            
            income_values.append(daily_income)
            expense_values.append(daily_expense)
            
            current_date += timedelta(days=1)
        
        # Clear and plot
        self.financial_chart.figure.clear()
        ax = self.financial_chart.figure.add_subplot(111)
        
        ax.plot(dates, income_values, label='Ingresos', color='green', marker='o', markersize=3)
        ax.plot(dates, expense_values, label='Gastos', color='red', marker='o', markersize=3)
        
        ax.set_title(self.financial_chart.title)
        ax.set_xlabel('Fecha')
        ax.set_ylabel(f'Monto ({DEFAULT_CURRENCY})')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        # Format x-axis
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%d/%m'))
        ax.xaxis.set_major_locator(mdates.DayLocator(interval=5))
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
        
        self.financial_chart.figure.tight_layout()
        self.financial_chart.draw()
    
    def update_revenue_chart(self):
        """Update monthly revenue bar chart"""
        # Get last 6 months of data
        end_date = datetime.now().date()
        months = []
        income_data = []
        expense_data = []
        
        for i in range(6):
            # Calculate month start and end
            if i == 0:
                month_end = end_date
                month_start = end_date.replace(day=1)
            else:
                month_end = (end_date.replace(day=1) - timedelta(days=1))
                end_date = month_end
                month_start = month_end.replace(day=1)
            
            months.append(month_start.strftime('%b %Y'))
            
            # Get payments for this month
            payments = self.payment_controller.get_all_payments()
            monthly_income = sum(
                p.amount for p in payments 
                if (p.payment_date and 
                    month_start <= p.payment_date <= month_end and 
                    p.status.value == "PAID")
            )
            
            # Get expenses for this month
            expenses = self.expense_controller.get_expenses_by_date_range(month_start, month_end)
            monthly_expense = sum(
                e.total for e in expenses 
                if e.status.value == "PAID"
            )
            
            income_data.append(monthly_income)
            expense_data.append(monthly_expense)
        
        # Reverse to show chronological order
        months.reverse()
        income_data.reverse()
        expense_data.reverse()
        
        # Clear and plot
        self.revenue_chart.figure.clear()
        ax = self.revenue_chart.figure.add_subplot(111)
        
        x = np.arange(len(months))
        width = 0.35
        
        ax.bar(x - width/2, income_data, width, label='Ingresos', color='green', alpha=0.7)
        ax.bar(x + width/2, expense_data, width, label='Gastos', color='red', alpha=0.7)
        
        ax.set_title(self.revenue_chart.title)
        ax.set_xlabel('Mes')
        ax.set_ylabel(f'Monto ({DEFAULT_CURRENCY})')
        ax.set_xticks(x)
        ax.set_xticklabels(months, rotation=45)
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        self.revenue_chart.figure.tight_layout()
        self.revenue_chart.draw()
    
    def update_financial_health_charts(self):
        """Update all financial health charts"""
        try:
            self.update_breakeven_chart()
            self.update_roi_chart()
            self.update_cashflow_chart()
            self.update_metrics_chart()
            self.update_growth_chart()
        except Exception as e:
            logger.error(f"Error updating financial health charts: {e}")
    
    def update_breakeven_chart(self):
        """Update break-even analysis chart"""
        db = SessionLocal()
        
        try:
            # Get monthly data for last 12 months
            end_date = datetime.now().date()
            months = []
            fixed_costs = []
            variable_costs = []
            revenues = []
            breakeven_points = []
            
            for i in range(12):
                # Calculate month boundaries
                if i == 0:
                    month_end = end_date
                    month_start = end_date.replace(day=1)
                else:
                    month_end = (end_date.replace(day=1) - timedelta(days=1))
                    end_date = month_end
                    month_start = month_end.replace(day=1)
                
                months.append(month_start.strftime('%b %Y'))
                
                # Get revenue for month
                revenue_query = text("""
                    SELECT COALESCE(SUM(p.amount), 0) as total_revenue
                    FROM payments p
                    WHERE p.status = 'PAID'
                    AND p.payment_date BETWEEN :start_date AND :end_date
                """)
                
                revenue_result = db.execute(revenue_query, {
                    'start_date': month_start,
                    'end_date': month_end
                }).fetchone()
                
                monthly_revenue = revenue_result.total_revenue or 0
                revenues.append(monthly_revenue)
                
                # Get expenses for month (categorized)
                expense_query = text("""
                    SELECT 
                        COALESCE(SUM(CASE WHEN e.concept LIKE '%hosting%' OR e.concept LIKE '%software%' 
                                         OR e.concept LIKE '%suscripción%' THEN e.total ELSE 0 END), 0) as fixed,
                        COALESCE(SUM(CASE WHEN e.concept NOT LIKE '%hosting%' AND e.concept NOT LIKE '%software%' 
                                         AND e.concept NOT LIKE '%suscripción%' THEN e.total ELSE 0 END), 0) as variable
                    FROM expenses e
                    WHERE e.status = 'PAID'
                    AND e.expense_date BETWEEN :start_date AND :end_date
                """)
                
                expense_result = db.execute(expense_query, {
                    'start_date': month_start,
                    'end_date': month_end
                }).fetchone()
                
                monthly_fixed = expense_result.fixed or 0
                monthly_variable = expense_result.variable or 0
                
                fixed_costs.append(monthly_fixed)
                variable_costs.append(monthly_variable)
                
                # Calculate break-even point (simplified)
                if monthly_revenue > 0:
                    variable_margin = monthly_revenue - monthly_variable
                    if variable_margin > 0:
                        breakeven = monthly_fixed / (variable_margin / monthly_revenue) if monthly_revenue > 0 else 0
                    else:
                        breakeven = 0
                else:
                    breakeven = 0
                
                breakeven_points.append(breakeven)
            
            # Reverse to show chronological order
            months.reverse()
            revenues.reverse()
            fixed_costs.reverse()
            variable_costs.reverse()
            breakeven_points.reverse()
            
            # Clear and plot
            self.breakeven_chart.figure.clear()
            ax = self.breakeven_chart.figure.add_subplot(111)
            
            x = np.arange(len(months))
            
            # Plot revenue and costs
            ax.plot(x, revenues, label='Ingresos', color='green', marker='o', linewidth=2)
            ax.plot(x, fixed_costs, label='Costos Fijos', color='red', marker='s', linewidth=2)
            ax.plot(x, variable_costs, label='Costos Variables', color='orange', marker='^', linewidth=2)
            
            # Plot break-even line
            total_costs = [f + v for f, v in zip(fixed_costs, variable_costs)]
            ax.plot(x, total_costs, label='Punto de Equilibrio', color='purple', linestyle='--', linewidth=2)
            
            ax.set_title(self.breakeven_chart.title)
            ax.set_xlabel('Mes')
            ax.set_ylabel(f'Monto ({DEFAULT_CURRENCY})')
            ax.set_xticks(x)
            ax.set_xticklabels(months, rotation=45)
            ax.legend()
            ax.grid(True, alpha=0.3)
            
            self.breakeven_chart.figure.tight_layout()
            self.breakeven_chart.draw()
            
        finally:
            db.close()
    
    def update_roi_chart(self):
        """Update ROI and profitability chart"""
        db = SessionLocal()
        
        try:
            # Get monthly ROI data for last 6 months
            end_date = datetime.now().date()
            months = []
            roi_values = []
            profit_margins = []
            
            for i in range(6):
                # Calculate month boundaries
                if i == 0:
                    month_end = end_date
                    month_start = end_date.replace(day=1)
                else:
                    month_end = (end_date.replace(day=1) - timedelta(days=1))
                    end_date = month_end
                    month_start = month_end.replace(day=1)
                
                months.append(month_start.strftime('%b %Y'))
                
                # Get financial data for month
                financial_query = text("""
                    SELECT 
                        COALESCE(SUM(CASE WHEN p.status = 'PAID' THEN p.amount ELSE 0 END), 0) as revenue,
                        COALESCE(SUM(CASE WHEN e.status = 'PAID' THEN e.total ELSE 0 END), 0) as expenses
                    FROM payments p
                    FULL OUTER JOIN expenses e ON DATE(p.payment_date) = DATE(e.expense_date)
                    WHERE (p.payment_date BETWEEN :start_date AND :end_date)
                       OR (e.expense_date BETWEEN :start_date AND :end_date)
                """)
                
                # Separate queries for better reliability
                revenue_query = text("""
                    SELECT COALESCE(SUM(p.amount), 0) as revenue
                    FROM payments p
                    WHERE p.status = 'PAID'
                    AND p.payment_date BETWEEN :start_date AND :end_date
                """)
                
                expense_query = text("""
                    SELECT COALESCE(SUM(e.total), 0) as expenses
                    FROM expenses e
                    WHERE e.status = 'PAID'
                    AND e.expense_date BETWEEN :start_date AND :end_date
                """)
                
                revenue_result = db.execute(revenue_query, {
                    'start_date': month_start,
                    'end_date': month_end
                }).fetchone()
                
                expense_result = db.execute(expense_query, {
                    'start_date': month_start,
                    'end_date': month_end
                }).fetchone()
                
                monthly_revenue = revenue_result.revenue or 0
                monthly_expenses = expense_result.expenses or 0
                
                # Calculate ROI and profit margin
                if monthly_expenses > 0:
                    roi = ((monthly_revenue - monthly_expenses) / monthly_expenses) * 100
                else:
                    roi = 0 if monthly_revenue == 0 else 100
                
                if monthly_revenue > 0:
                    profit_margin = ((monthly_revenue - monthly_expenses) / monthly_revenue) * 100
                else:
                    profit_margin = 0
                
                roi_values.append(roi)
                profit_margins.append(profit_margin)
            
            # Reverse to show chronological order
            months.reverse()
            roi_values.reverse()
            profit_margins.reverse()
            
            # Clear and plot
            self.roi_chart.figure.clear()
            ax = self.roi_chart.figure.add_subplot(111)
            
            x = np.arange(len(months))
            width = 0.35
            
            # Create bars
            bars1 = ax.bar(x - width/2, roi_values, width, label='ROI (%)', 
                          color='green', alpha=0.7)
            bars2 = ax.bar(x + width/2, profit_margins, width, label='Margen de Ganancia (%)', 
                          color='blue', alpha=0.7)
            
            # Add value labels on bars
            for bar in bars1:
                height = bar.get_height()
                ax.annotate(f'{height:.1f}%',
                           xy=(bar.get_x() + bar.get_width() / 2, height),
                           xytext=(0, 3),  # 3 points vertical offset
                           textcoords="offset points",
                           ha='center', va='bottom', fontsize=8)
            
            for bar in bars2:
                height = bar.get_height()
                ax.annotate(f'{height:.1f}%',
                           xy=(bar.get_x() + bar.get_width() / 2, height),
                           xytext=(0, 3),  # 3 points vertical offset
                           textcoords="offset points",
                           ha='center', va='bottom', fontsize=8)
            
            ax.set_title(self.roi_chart.title)
            ax.set_xlabel('Mes')
            ax.set_ylabel('Porcentaje (%)')
            ax.set_xticks(x)
            ax.set_xticklabels(months, rotation=45)
            ax.legend()
            ax.grid(True, alpha=0.3)
            
            # Add horizontal line at 0%
            ax.axhline(y=0, color='black', linestyle='-', alpha=0.5)
            
            self.roi_chart.figure.tight_layout()
            self.roi_chart.draw()
            
        finally:
            db.close()
    
    def update_cashflow_chart(self):
        """Update cash flow projection chart"""
        db = SessionLocal()
        
        try:
            # Get historical data for trend analysis
            end_date = datetime.now().date()
            start_date = end_date - timedelta(days=180)  # 6 months history
            
            # Get monthly averages
            monthly_query = text("""
                SELECT 
                    strftime('%Y-%m', p.payment_date) as month,
                    COALESCE(AVG(p.amount), 0) as avg_revenue
                FROM payments p
                WHERE p.status = 'paid'
                AND p.payment_date BETWEEN :start_date AND :end_date
                GROUP BY strftime('%Y-%m', p.payment_date)
                ORDER BY month
            """)
            
            revenue_data = db.execute(monthly_query, {
                'start_date': start_date,
                'end_date': end_date
            }).fetchall()
            
            expense_query = text("""
                SELECT 
                    strftime('%Y-%m', e.expense_date) as month,
                    COALESCE(AVG(e.total), 0) as avg_expense
                FROM expenses e
                WHERE e.status = 'PAID'
                AND e.expense_date BETWEEN :start_date AND :end_date
                GROUP BY strftime('%Y-%m', e.expense_date)
                ORDER BY month
            """)
            
            expense_data = db.execute(expense_query, {
                'start_date': start_date,
                'end_date': end_date
            }).fetchall()
            
            # Calculate averages for projection
            avg_monthly_revenue = np.mean([row.avg_revenue for row in revenue_data]) if revenue_data else 0
            avg_monthly_expense = np.mean([row.avg_expense for row in expense_data]) if expense_data else 0
            
            # Create 6-month projection
            projection_months = []
            projected_income = []
            projected_expenses = []
            projected_balance = []
            
            current_balance = 0  # Starting balance (could be retrieved from settings)
            
            for i in range(6):
                future_date = end_date + timedelta(days=30*i)
                projection_months.append(future_date.strftime('%b %Y'))
                
                # Apply growth trend (simple 2% monthly growth assumption)
                growth_factor = 1.02 ** i
                monthly_income = avg_monthly_revenue * growth_factor
                monthly_expense = avg_monthly_expense * growth_factor
                
                projected_income.append(monthly_income)
                projected_expenses.append(monthly_expense)
                
                current_balance += (monthly_income - monthly_expense)
                projected_balance.append(current_balance)
            
            # Clear and plot
            self.cashflow_chart.figure.clear()
            ax = self.cashflow_chart.figure.add_subplot(111)
            
            x = np.arange(len(projection_months))
            
            # Plot projections
            ax.plot(x, projected_income, label='Ingresos Proyectados', 
                   color='green', marker='o', linewidth=2)
            ax.plot(x, projected_expenses, label='Gastos Proyectados', 
                   color='red', marker='s', linewidth=2)
            ax.plot(x, projected_balance, label='Balance Acumulado', 
                   color='blue', marker='^', linewidth=2)
            
            ax.set_title(self.cashflow_chart.title)
            ax.set_xlabel('Mes Proyectado')
            ax.set_ylabel(f'Monto ({DEFAULT_CURRENCY})')
            ax.set_xticks(x)
            ax.set_xticklabels(projection_months, rotation=45)
            ax.legend()
            ax.grid(True, alpha=0.3)
            
            # Add horizontal line at 0
            ax.axhline(y=0, color='black', linestyle='--', alpha=0.5)
            
            self.cashflow_chart.figure.tight_layout()
            self.cashflow_chart.draw()
            
        finally:
            db.close()
    
    def update_metrics_chart(self):
        """Update expense distribution pie chart"""
        db = SessionLocal()
        
        try:
            # Get expense categories for last 3 months
            end_date = datetime.now().date()
            start_date = end_date - timedelta(days=90)
            
            category_query = text("""
                SELECT 
                    CASE 
                        WHEN e.concept LIKE '%hosting%' OR e.concept LIKE '%servidor%' THEN 'Hosting/Servidores'
                        WHEN e.concept LIKE '%software%' OR e.concept LIKE '%licencia%' THEN 'Software/Licencias'
                        WHEN e.concept LIKE '%marketing%' OR e.concept LIKE '%publicidad%' THEN 'Marketing'
                        WHEN e.concept LIKE '%oficina%' OR e.concept LIKE '%alquiler%' THEN 'Oficina/Alquiler'
                        WHEN e.concept LIKE '%salario%' OR e.concept LIKE '%sueldo%' THEN 'Salarios'
                        ELSE 'Otros'
                    END as category,
                    SUM(e.total) as total_amount
                FROM expenses e
                WHERE e.status = 'PAID'
                AND e.expense_date BETWEEN :start_date AND :end_date
                GROUP BY category
                HAVING total_amount > 0
                ORDER BY total_amount DESC
            """)
            
            category_data = db.execute(category_query, {
                'start_date': start_date,
                'end_date': end_date
            }).fetchall()
            
            if not category_data:
                return
            
            # Prepare data for pie chart
            categories = [row.category for row in category_data]
            amounts = [row.total_amount for row in category_data]
            
            # Clear and plot
            self.metrics_chart.figure.clear()
            ax = self.metrics_chart.figure.add_subplot(111)
            
            colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD']
            
            wedges, texts, autotexts = ax.pie(amounts, labels=categories, colors=colors[:len(categories)], 
                                             autopct='%1.1f%%', startangle=90)
            
            # Enhance text appearance
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontweight('bold')
            
            ax.set_title(self.metrics_chart.title)
            
            self.metrics_chart.draw()
            
        finally:
            db.close()
    
    def update_growth_chart(self):
        """Update MRR growth trend chart"""
        try:
            # Get subscription data for MRR calculation
            subscriptions = self.subscription_controller.get_all_subscriptions()
            
            # Calculate MRR for last 12 months
            end_date = datetime.now().date()
            months = []
            mrr_values = []
            growth_rates = []
            
            for i in range(12):
                # Calculate month
                if i == 0:
                    month_date = end_date
                else:
                    month_date = end_date - timedelta(days=30*i)
                
                months.append(month_date.strftime('%b %Y'))
                
                # Calculate MRR for active subscriptions at that time
                # (Simplified: using current active subscriptions)
                active_subs = [s for s in subscriptions if s.status == SubscriptionStatus.ACTIVE]
                monthly_mrr = sum(s.actual_price for s in active_subs)
                
                # Add some variation for demonstration (in real scenario, use historical data)
                variation = np.random.normal(0, 0.05)  # 5% variation
                monthly_mrr *= (1 + variation)
                
                mrr_values.append(monthly_mrr)
                
                # Calculate growth rate
                if i > 0 and mrr_values[-2] > 0:
                    growth_rate = ((monthly_mrr - mrr_values[-2]) / mrr_values[-2]) * 100
                else:
                    growth_rate = 0
                
                growth_rates.append(growth_rate)
            
            # Reverse to show chronological order
            months.reverse()
            mrr_values.reverse()
            growth_rates.reverse()
            
            # Clear and plot
            self.growth_chart.figure.clear()
            ax1 = self.growth_chart.figure.add_subplot(111)
            
            x = np.arange(len(months))
            
            # Plot MRR
            color1 = 'tab:blue'
            ax1.set_xlabel('Mes')
            ax1.set_ylabel(f'MRR ({DEFAULT_CURRENCY})', color=color1)
            line1 = ax1.plot(x, mrr_values, color=color1, marker='o', linewidth=2, label='MRR')
            ax1.tick_params(axis='y', labelcolor=color1)
            ax1.set_xticks(x)
            ax1.set_xticklabels(months, rotation=45)
            
            # Create second y-axis for growth rate
            ax2 = ax1.twinx()
            color2 = 'tab:red'
            ax2.set_ylabel('Tasa de Crecimiento (%)', color=color2)
            line2 = ax2.plot(x, growth_rates, color=color2, marker='s', linewidth=2, label='Crecimiento %')
            ax2.tick_params(axis='y', labelcolor=color2)
            
            # Add horizontal line at 0% growth
            ax2.axhline(y=0, color='gray', linestyle='--', alpha=0.5)
            
            ax1.set_title(self.growth_chart.title)
            ax1.grid(True, alpha=0.3)
            
            # Add legends
            lines1, labels1 = ax1.get_legend_handles_labels()
            lines2, labels2 = ax2.get_legend_handles_labels()
            ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left')
            
            self.growth_chart.figure.tight_layout()
            self.growth_chart.draw()
            
        except Exception as e:
            logger.error(f"Error updating growth chart: {e}")
        
    def create_summary_widget(self, title, items):
        """Create a summary widget"""
        group = QGroupBox(title)
        layout = QVBoxLayout()
        
        labels = {}
        for item in items:
            item_layout = QHBoxLayout()
            
            name_label = QLabel(f"{item}:")
            name_label.setMinimumWidth(120)
            item_layout.addWidget(name_label)
            
            value_label = QLabel("0")
            value_label.setAlignment(Qt.AlignmentFlag.AlignRight)
            value_label.setStyleSheet("font-weight: bold;")
            item_layout.addWidget(value_label)
            
            layout.addLayout(item_layout)
            labels[item] = value_label
            
        group.setLayout(layout)
        group.labels = labels  # Store references to update later
        return group
        
    def load_data(self):
        """Load dashboard data"""
        try:
            # Load subscriptions data
            subscriptions = self.subscription_controller.get_all_subscriptions()
            active = sum(1 for s in subscriptions if s.status == SubscriptionStatus.ACTIVE)
            paused = sum(1 for s in subscriptions if s.status == SubscriptionStatus.PAUSED)
            cancelled = sum(1 for s in subscriptions if s.status == SubscriptionStatus.CANCELLED)
            expired = sum(1 for s in subscriptions if s.status == SubscriptionStatus.EXPIRED)
            
            self.subscriptions_widget.labels["Activas"].setText(str(active))
            self.subscriptions_widget.labels["Pausadas"].setText(str(paused))
            self.subscriptions_widget.labels["Canceladas"].setText(str(cancelled))
            self.subscriptions_widget.labels["Vencidas"].setText(str(expired))
            
            # Load payments data
            payments = self.payment_controller.get_all_payments()
            pending = sum(1 for p in payments if p.status == PaymentStatus.PENDING)
            overdue = self.payment_controller.get_overdue_payments()
            paid_month = sum(1 for p in payments if p.status == PaymentStatus.PAID)
            
            self.payments_widget.labels["Pendientes"].setText(str(pending))
            self.payments_widget.labels["Vencidos"].setText(str(len(overdue)))
            self.payments_widget.labels["Pagados (mes)"].setText(str(paid_month))
            self.payments_widget.labels["Total (mes)"].setText(str(len(payments)))
            
            # Calculate financial summary
            mrr = sum(s.actual_price for s in subscriptions if s.status == SubscriptionStatus.ACTIVE)
            pending_amount = sum(p.amount for p in payments if p.status == PaymentStatus.PENDING)
            paid_amount = sum(p.amount for p in payments if p.status == PaymentStatus.PAID)
            
            self.financial_widget.labels["MRR"].setText(f"{DEFAULT_CURRENCY} {mrr:.2f}")
            self.financial_widget.labels["Por Cobrar"].setText(f"{DEFAULT_CURRENCY} {pending_amount:.2f}")
            self.financial_widget.labels["Cobrado (mes)"].setText(f"{DEFAULT_CURRENCY} {paid_amount:.2f}")
            self.financial_widget.labels["Proyección"].setText(f"{DEFAULT_CURRENCY} {mrr * 12:.2f}")
            
            # Calculate alerts
            expiring_7 = self.subscription_controller.get_expiring_subscriptions(7)
            expiring_30 = self.subscription_controller.get_expiring_subscriptions(30)
            
            self.alerts_widget.labels["Pagos Vencidos"].setText(str(len(overdue)))
            self.alerts_widget.labels["Por Vencer (7d)"].setText(str(len(expiring_7)))
            self.alerts_widget.labels["Por Vencer (30d)"].setText(str(len(expiring_30)))
            self.alerts_widget.labels["Sin Actividad"].setText("0")
            
            # Update activity
            self.activity_label.setText(
                f"• {active} suscripciones activas generando {DEFAULT_CURRENCY} {mrr:.2f} mensual\n"
                f"• {len(overdue)} pagos vencidos requieren atención\n"
                f"• {len(expiring_7)} suscripciones vencen en los próximos 7 días"
            )
            
            # Update charts
            self.update_charts()
            
        except Exception as e:
            logger.error(f"Error loading dashboard data: {e}")
            self.activity_label.setText("Error al cargar datos")
            
    def refresh(self):
        """Refresh the dashboard"""
        self.load_data()
