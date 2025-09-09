"""
Projections Report View
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QTableWidget, QTableWidgetItem, QMessageBox, QSpinBox,
    QGroupBox, QGridLayout
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor
from controllers.subscription_controller import SubscriptionController
from controllers.expense_controller import ExpenseController
from config.settings import DEFAULT_CURRENCY
from datetime import date
from dateutil.relativedelta import relativedelta
import logging

logger = logging.getLogger(__name__)

class ProjectionsReportView(QWidget):
    """Financial projections report view"""
    
    refresh_signal = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.subscription_controller = SubscriptionController()
        self.expense_controller = ExpenseController()
        self.setup_ui()
        self.load_report()
    
    def setup_ui(self):
        """Setup the UI"""
        layout = QVBoxLayout()
        
        # Header
        header_layout = QHBoxLayout()
        
        # Title
        title = QLabel("📈 Proyecciones Financieras")
        title.setStyleSheet("font-size: 20px; font-weight: bold;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # Months selector
        header_layout.addWidget(QLabel("Proyectar:"))
        self.months_spin = QSpinBox()
        self.months_spin.setRange(1, 12)
        self.months_spin.setValue(3)
        self.months_spin.setSuffix(" meses")
        self.months_spin.valueChanged.connect(self.load_report)
        header_layout.addWidget(self.months_spin)
        
        # Export button
        export_button = QPushButton("📥 Exportar")
        export_button.clicked.connect(self.export_report)
        header_layout.addWidget(export_button)
        
        layout.addLayout(header_layout)
        
        # Summary cards
        cards_layout = QHBoxLayout()
        
        # Current MRR card
        self.mrr_card = self.create_card("💎 MRR ACTUAL", "0.00", "Monthly Recurring Revenue")
        cards_layout.addWidget(self.mrr_card)
        
        # Projected income card
        self.projected_income_card = self.create_card("📊 INGRESOS PROYECTADOS", "0.00", "Próximos meses")
        cards_layout.addWidget(self.projected_income_card)
        
        # Growth rate card
        self.growth_card = self.create_card("📈 CRECIMIENTO", "0%", "vs. mes anterior")
        cards_layout.addWidget(self.growth_card)
        
        layout.addLayout(cards_layout)
        
        # Projections table
        projections_group = QGroupBox("Proyección Mensual")
        projections_layout = QVBoxLayout()
        
        self.projections_table = QTableWidget()
        self.projections_table.setColumnCount(6)
        self.projections_table.setHorizontalHeaderLabels([
            "Mes", "Ingresos Esperados", "Gastos Estimados", 
            "Balance", "Suscripciones Activas", "Churn Risk"
        ])
        self.projections_table.horizontalHeader().setStretchLastSection(True)
        self.projections_table.setAlternatingRowColors(True)
        
        projections_layout.addWidget(self.projections_table)
        projections_group.setLayout(projections_layout)
        layout.addWidget(projections_group)
        
        # Insights
        self.insights_label = QLabel()
        self.insights_label.setStyleSheet("""
            QLabel {
                padding: 15px;
                background-color: #e8f4f8;
                border: 1px solid #b8dae8;
                border-radius: 5px;
            }
        """)
        self.insights_label.setWordWrap(True)
        layout.addWidget(self.insights_label)
        
        self.setLayout(layout)
    
    def create_card(self, title, value, subtitle):
        """Create a metric card"""
        card = QGroupBox()
        card.setStyleSheet("""
            QGroupBox {
                border: 2px solid #ddd;
                border-radius: 10px;
                padding: 10px;
                background-color: white;
            }
        """)
        
        layout = QVBoxLayout()
        
        title_label = QLabel(title)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet("font-size: 12px; font-weight: bold; color: #666;")
        layout.addWidget(title_label)
        
        value_label = QLabel(f"{DEFAULT_CURRENCY} {value}")
        value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        value_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #333;")
        layout.addWidget(value_label)
        
        subtitle_label = QLabel(subtitle)
        subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle_label.setStyleSheet("font-size: 10px; color: #999;")
        layout.addWidget(subtitle_label)
        
        card.setLayout(layout)
        card.value_label = value_label  # Store reference
        card.subtitle_label = subtitle_label
        
        return card
    
    def load_report(self):
        """Load projections report"""
        try:
            months_to_project = self.months_spin.value()
            today = date.today()
            
            # Get active subscriptions
            active_subs = self.subscription_controller.get_active_subscriptions()
            
            # Calculate MRR (Monthly Recurring Revenue)
            mrr = sum(sub.actual_price for sub in active_subs)
            self.mrr_card.value_label.setText(f"{DEFAULT_CURRENCY} {mrr:,.2f}")
            
            # Get monthly expenses average
            last_3_months = today - relativedelta(months=3)
            expenses = self.expense_controller.get_expenses_by_date_range(last_3_months, today)
            monthly_expense_avg = sum(e.total for e in expenses) / 3 if expenses else 0
            
            # Project income and expenses
            projections = []
            total_projected_income = 0
            
            for month in range(months_to_project):
                projection_date = today + relativedelta(months=month+1)
                month_name = projection_date.strftime("%B %Y")
                
                # Estimate active subscriptions (simple model - 95% retention)
                estimated_active = int(len(active_subs) * (0.95 ** (month+1)))
                churn_risk = len(active_subs) - estimated_active
                
                # Project income
                projected_income = mrr * (0.95 ** (month+1))  # 5% churn rate
                total_projected_income += projected_income
                
                # Project expenses (with 2% monthly inflation)
                projected_expenses = monthly_expense_avg * (1.02 ** (month+1))
                
                # Calculate balance
                balance = projected_income - projected_expenses
                
                projections.append({
                    'month': month_name,
                    'income': projected_income,
                    'expenses': projected_expenses,
                    'balance': balance,
                    'active_subs': estimated_active,
                    'churn_risk': churn_risk
                })
            
            # Update cards
            self.projected_income_card.value_label.setText(f"{DEFAULT_CURRENCY} {total_projected_income:,.2f}")
            self.projected_income_card.subtitle_label.setText(f"Próximos {months_to_project} meses")
            
            # Calculate growth
            if mrr > 0:
                growth_rate = ((projections[-1]['income'] - mrr) / mrr) * 100
                self.growth_card.value_label.setText(f"{growth_rate:.1f}%")
                if growth_rate > 0:
                    self.growth_card.value_label.setStyleSheet("font-size: 24px; font-weight: bold; color: green;")
                else:
                    self.growth_card.value_label.setStyleSheet("font-size: 24px; font-weight: bold; color: red;")
            
            # Populate table
            self.projections_table.setRowCount(len(projections))
            
            for row, proj in enumerate(projections):
                # Month
                self.projections_table.setItem(row, 0, QTableWidgetItem(proj['month']))
                
                # Income
                income_item = QTableWidgetItem(f"{DEFAULT_CURRENCY} {proj['income']:,.2f}")
                income_item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
                income_item.setForeground(QColor(0, 150, 0))
                self.projections_table.setItem(row, 1, income_item)
                
                # Expenses
                expense_item = QTableWidgetItem(f"{DEFAULT_CURRENCY} {proj['expenses']:,.2f}")
                expense_item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
                expense_item.setForeground(QColor(200, 0, 0))
                self.projections_table.setItem(row, 2, expense_item)
                
                # Balance
                balance_item = QTableWidgetItem(f"{DEFAULT_CURRENCY} {proj['balance']:,.2f}")
                balance_item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
                if proj['balance'] > 0:
                    balance_item.setForeground(QColor(0, 100, 0))
                else:
                    balance_item.setForeground(QColor(150, 0, 0))
                self.projections_table.setItem(row, 3, balance_item)
                
                # Active subs
                self.projections_table.setItem(row, 4, QTableWidgetItem(str(proj['active_subs'])))
                
                # Churn risk
                churn_item = QTableWidgetItem(str(proj['churn_risk']))
                if proj['churn_risk'] > 2:
                    churn_item.setForeground(Qt.GlobalColor.red)
                self.projections_table.setItem(row, 5, churn_item)
            
            # Generate insights
            avg_balance = sum(p['balance'] for p in projections) / len(projections)
            total_churn = sum(p['churn_risk'] for p in projections)
            
            insights = f"💡 <b>Insights:</b><br>"
            insights += f"• MRR actual: {DEFAULT_CURRENCY} {mrr:,.2f}<br>"
            insights += f"• Balance promedio proyectado: {DEFAULT_CURRENCY} {avg_balance:,.2f}<br>"
            insights += f"• Riesgo de pérdida: {total_churn} suscripciones en {months_to_project} meses<br>"
            
            if avg_balance > 0:
                insights += "• ✅ Proyección financiera positiva<br>"
            else:
                insights += "• ⚠️ Atención: Balance negativo proyectado<br>"
            
            if total_churn > len(active_subs) * 0.1:
                insights += "• ⚠️ Alto riesgo de churn - Implementar estrategias de retención"
            
            self.insights_label.setText(insights)
            
        except Exception as e:
            logger.error(f"Error loading projections report: {e}")
            QMessageBox.critical(self, "Error", f"Error al cargar proyecciones: {str(e)}")
    
    def export_report(self):
        """Export report to file"""
        QMessageBox.information(self, "Exportar", "Función de exportación en desarrollo")
    
    def refresh(self):
        """Refresh the report"""
        self.load_report()
