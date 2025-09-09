#!/usr/bin/env python3
"""
Script to add charts to Dashboard
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def implement_dashboard_charts():
    """Add charts to Dashboard view"""
    
    file_path = "/home/dev1/Proyectos/CONTROL/subscription_manager/views/dashboard/dashboard_view.py"
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Add imports for charts
    old_imports = """from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QGroupBox,
    QGridLayout, QFrame
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from controllers.subscription_controller import SubscriptionController
from controllers.payment_controller import PaymentController
from config.settings import DEFAULT_CURRENCY
from models.subscription import SubscriptionStatus
from models.payment import PaymentStatus
import logging"""

    new_imports = """from PyQt6.QtWidgets import (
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
import logging
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.dates as mdates
from datetime import datetime, timedelta
import numpy as np"""

    new_content = content.replace(old_imports, new_imports)
    
    # Update constructor to include expense controller
    old_init = """    def __init__(self):
        super().__init__()
        self.subscription_controller = SubscriptionController()
        self.payment_controller = PaymentController()
        self.setup_ui()
        self.load_data()"""

    new_init = """    def __init__(self):
        super().__init__()
        self.subscription_controller = SubscriptionController()
        self.payment_controller = PaymentController()
        self.expense_controller = ExpenseController()
        self.setup_ui()
        self.load_data()"""

    new_content = new_content.replace(old_init, new_init)
    
    # Replace the setup_ui method to include charts
    old_setup = """    def setup_ui(self):
        \"\"\"Setup the UI\"\"\"
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("Dashboard - Resumen General")
        title.setStyleSheet("font-size: 20px; font-weight: bold; padding: 10px;")
        layout.addWidget(title)
        
        # Main grid layout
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
        
        layout.addLayout(grid)
        
        # Recent activity section
        activity_group = QGroupBox("Actividad Reciente")
        activity_layout = QVBoxLayout()
        
        self.activity_label = QLabel("Cargando actividad...")
        activity_layout.addWidget(self.activity_label)
        
        activity_group.setLayout(activity_layout)
        layout.addWidget(activity_group)
        
        layout.addStretch()
        
        self.setLayout(layout)"""

    new_setup = """    def setup_ui(self):
        \"\"\"Setup the UI\"\"\"
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("Dashboard - Resumen General")
        title.setStyleSheet("font-size: 20px; font-weight: bold; padding: 10px;")
        layout.addWidget(title)
        
        # Create tab widget for summary and charts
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
        
        layout.addWidget(tab_widget)
        
        self.setLayout(layout)
    
    def setup_charts(self, layout):
        \"\"\"Setup charts for dashboard\"\"\"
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
    
    def create_pie_chart(self, title):
        \"\"\"Create a pie chart widget\"\"\"
        figure = Figure(figsize=(6, 4), dpi=100)
        canvas = FigureCanvas(figure)
        
        # Store references for updating
        canvas.figure = figure
        canvas.title = title
        
        return canvas
    
    def create_line_chart(self, title):
        \"\"\"Create a line chart widget\"\"\"
        figure = Figure(figsize=(12, 4), dpi=100)
        canvas = FigureCanvas(figure)
        
        # Store references for updating
        canvas.figure = figure
        canvas.title = title
        
        return canvas
    
    def create_bar_chart(self, title):
        \"\"\"Create a bar chart widget\"\"\"
        figure = Figure(figsize=(12, 4), dpi=100)
        canvas = FigureCanvas(figure)
        
        # Store references for updating
        canvas.figure = figure
        canvas.title = title
        
        return canvas
    
    def update_charts(self):
        \"\"\"Update all charts with current data\"\"\"
        try:
            self.update_subscription_chart()
            self.update_payment_chart()
            self.update_financial_trend_chart()
            self.update_revenue_chart()
        except Exception as e:
            logger.error(f"Error updating charts: {e}")
    
    def update_subscription_chart(self):
        \"\"\"Update subscription status pie chart\"\"\"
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
        \"\"\"Update payment status pie chart\"\"\"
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
        \"\"\"Update financial trend line chart\"\"\"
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
        \"\"\"Update monthly revenue bar chart\"\"\"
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
        self.revenue_chart.draw()"""

    new_content = new_content.replace(old_setup, new_setup)
    
    # Update the load_data method to also update charts
    old_load_data_end = """            # Update activity
            self.activity_label.setText(
                f"• {active} suscripciones activas generando {DEFAULT_CURRENCY} {mrr:.2f} mensual\\n"
                f"• {len(overdue)} pagos vencidos requieren atención\\n"
                f"• {len(expiring_7)} suscripciones vencen en los próximos 7 días"
            )
            
        except Exception as e:
            logger.error(f"Error loading dashboard data: {e}")
            self.activity_label.setText("Error al cargar datos")"""

    new_load_data_end = """            # Update activity
            self.activity_label.setText(
                f"• {active} suscripciones activas generando {DEFAULT_CURRENCY} {mrr:.2f} mensual\\n"
                f"• {len(overdue)} pagos vencidos requieren atención\\n"
                f"• {len(expiring_7)} suscripciones vencen en los próximos 7 días"
            )
            
            # Update charts
            self.update_charts()
            
        except Exception as e:
            logger.error(f"Error loading dashboard data: {e}")
            self.activity_label.setText("Error al cargar datos")"""

    new_content = new_content.replace(old_load_data_end, new_load_data_end)
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print("✅ Gráficas agregadas al Dashboard")
    print("✅ Incluye gráficas de torta, líneas y barras")
    print("✅ Pestañas separadas para resumen y gráficas")

if __name__ == "__main__":
    implement_dashboard_charts()
