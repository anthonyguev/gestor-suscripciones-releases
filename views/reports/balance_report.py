"""
Balance General Report View
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QDateEdit, QTableWidget, QTableWidgetItem, QMessageBox,
    QHeaderView, QGroupBox, QGridLayout, QFileDialog
)
from PyQt6.QtCore import Qt, QDate, pyqtSignal
from PyQt6.QtGui import QFont
from controllers.payment_controller import PaymentController
from controllers.expense_controller import ExpenseController
from config.settings import DEFAULT_CURRENCY
from datetime import date, datetime
from models.base import SessionLocal
from sqlalchemy import text
import logging
import csv
import json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment

logger = logging.getLogger(__name__)

class BalanceReportView(QWidget):
    """Balance general report view"""
    
    refresh_signal = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.payment_controller = PaymentController()
        self.expense_controller = ExpenseController()
        self.setup_ui()
        self.load_report()
    
    def setup_ui(self):
        """Setup the UI"""
        layout = QVBoxLayout()
        
        # Header
        header_layout = QHBoxLayout()
        
        # Title
        title = QLabel("📊 Balance General")
        title.setStyleSheet("font-size: 20px; font-weight: bold;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # Date filters
        header_layout.addWidget(QLabel("Desde:"))
        self.date_from = QDateEdit()
        self.date_from.setCalendarPopup(True)
        # Cambiar a 6 meses atrás para incluir más datos históricos
        self.date_from.setDate(QDate.currentDate().addMonths(-6))
        self.date_from.dateChanged.connect(self.load_report)
        header_layout.addWidget(self.date_from)
        
        header_layout.addWidget(QLabel("Hasta:"))
        self.date_to = QDateEdit()
        self.date_to.setCalendarPopup(True)
        # Cambiar a 3 meses adelante para incluir pagos futuros
        self.date_to.setDate(QDate.currentDate().addMonths(3))
        self.date_to.dateChanged.connect(self.load_report)
        header_layout.addWidget(self.date_to)
        
        # Export button
        export_button = QPushButton("📥 Exportar")
        export_button.clicked.connect(self.export_report)
        header_layout.addWidget(export_button)
        
        layout.addLayout(header_layout)
        
        # Summary cards
        cards_layout = QHBoxLayout()
        
        # Income card
        self.income_card = self.create_card("💚 INGRESOS", "0.00", Qt.GlobalColor.green)
        cards_layout.addWidget(self.income_card)
        
        # Expense card
        self.expense_card = self.create_card("💔 GASTOS", "0.00", Qt.GlobalColor.red)
        cards_layout.addWidget(self.expense_card)
        
        # Balance card
        self.balance_card = self.create_card("💰 BALANCE", "0.00", Qt.GlobalColor.blue)
        cards_layout.addWidget(self.balance_card)
        
        layout.addLayout(cards_layout)
        
        # Detail tables
        tables_layout = QHBoxLayout()
        
        # Income table
        income_group = QGroupBox("Detalle de Ingresos")
        income_layout = QVBoxLayout()
        
        self.income_table = QTableWidget()
        self.income_table.setColumnCount(4)
        self.income_table.setHorizontalHeaderLabels(["Fecha", "Cliente", "Concepto", "Monto"])
        self.income_table.horizontalHeader().setStretchLastSection(True)
        self.income_table.setAlternatingRowColors(True)
        income_layout.addWidget(self.income_table)
        
        income_group.setLayout(income_layout)
        tables_layout.addWidget(income_group)
        
        # Expense table
        expense_group = QGroupBox("Detalle de Gastos")
        expense_layout = QVBoxLayout()
        
        self.expense_table = QTableWidget()
        self.expense_table.setColumnCount(4)
        self.expense_table.setHorizontalHeaderLabels(["Fecha", "Proveedor", "Concepto", "Monto"])
        self.expense_table.horizontalHeader().setStretchLastSection(True)
        self.expense_table.setAlternatingRowColors(True)
        expense_layout.addWidget(self.expense_table)
        
        expense_group.setLayout(expense_layout)
        tables_layout.addWidget(expense_group)
        
        layout.addLayout(tables_layout)
        
        self.setLayout(layout)
    
    def create_card(self, title, value, color):
        """Create a summary card"""
        card = QGroupBox()
        card.setStyleSheet(f"""
            QGroupBox {{
                border: 2px solid {color.name};
                border-radius: 10px;
                padding: 10px;
                background-color: white;
            }}
        """)
        
        layout = QVBoxLayout()
        
        title_label = QLabel(title)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        layout.addWidget(title_label)
        
        self.value_label = QLabel(f"{DEFAULT_CURRENCY} {value}")
        self.value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.value_label.setStyleSheet(f"font-size: 24px; font-weight: bold; color: {color.name};")
        layout.addWidget(self.value_label)
        
        card.setLayout(layout)
        card.value_label = self.value_label  # Store reference for updates
        
        return card
    
    def load_report(self):
        """Load balance report data using integrated transaction system"""
        try:
            start_date = self.date_from.date().toPyDate()
            end_date = self.date_to.date().toPyDate()
            
            logger.info(f"Loading balance report from {start_date} to {end_date}")
            
            # Use database session to get transaction data
            db = SessionLocal()
            
            try:
                # First check if we have any payments at all
                all_payments_query = text("SELECT COUNT(*) as count FROM payments")
                payment_count = db.execute(all_payments_query).fetchone().count
                logger.info(f"Total payments in database: {payment_count}")
                
                # Check paid payments
                paid_payments_query = text("SELECT COUNT(*) as count FROM payments WHERE status = 'PAID'")
                paid_count = db.execute(paid_payments_query).fetchone().count
                logger.info(f"Paid payments in database: {paid_count}")
                
                # Get income transactions (from payments) - simplified query first
                income_query = text("""
                    SELECT p.payment_date, c.business_name as client_name, 
                           'Pago suscripción' as concept, p.amount
                    FROM payments p
                    JOIN clients c ON p.client_id = c.id
                    WHERE p.status = 'PAID'
                    AND p.payment_date IS NOT NULL
                    ORDER BY p.payment_date DESC
                """)
                
                all_income_results = db.execute(income_query).fetchall()
                logger.info(f"All paid payments found: {len(all_income_results)}")
                
                # Filter by date range - convert string dates to date objects
                income_results = []
                for row in all_income_results:
                    try:
                        if isinstance(row.payment_date, str):
                            payment_date = datetime.strptime(row.payment_date, '%Y-%m-%d').date()
                        else:
                            payment_date = row.payment_date
                        
                        if start_date <= payment_date <= end_date:
                            income_results.append(row)
                    except (ValueError, TypeError) as e:
                        logger.warning(f"Invalid payment date format: {row.payment_date}, error: {e}")
                        continue
                logger.info(f"Payments in date range {start_date} to {end_date}: {len(income_results)}")
                
                # Check expenses
                all_expenses_query = text("SELECT COUNT(*) as count FROM expenses")
                expense_count = db.execute(all_expenses_query).fetchone().count
                logger.info(f"Total expenses in database: {expense_count}")
                
                # Get expense transactions - simplified query first
                expense_query = text("""
                    SELECT e.expense_date, pr.business_name as provider_name,
                           e.concept, e.total
                    FROM expenses e
                    JOIN providers pr ON e.provider_id = pr.id
                    WHERE e.status = 'PAID'
                    AND e.expense_date IS NOT NULL
                    ORDER BY e.expense_date DESC
                """)
                
                all_expense_results = db.execute(expense_query).fetchall()
                logger.info(f"All paid expenses found: {len(all_expense_results)}")
                
                # Filter by date range - convert string dates to date objects
                expense_results = []
                for row in all_expense_results:
                    try:
                        if isinstance(row.expense_date, str):
                            expense_date = datetime.strptime(row.expense_date, '%Y-%m-%d').date()
                        else:
                            expense_date = row.expense_date
                        
                        if start_date <= expense_date <= end_date:
                            expense_results.append(row)
                    except (ValueError, TypeError) as e:
                        logger.warning(f"Invalid expense date format: {row.expense_date}, error: {e}")
                        continue
                logger.info(f"Expenses in date range {start_date} to {end_date}: {len(expense_results)}")
                
                # Calculate totals
                total_income = sum(row.amount for row in income_results)
                total_expenses = sum(row.total for row in expense_results)
                balance = total_income - total_expenses
                
                logger.info(f"Calculated totals - Income: {total_income}, Expenses: {total_expenses}, Balance: {balance}")
                
            finally:
                db.close()
            
            # Update cards
            self.income_card.value_label.setText(f"{DEFAULT_CURRENCY} {total_income:,.2f}")
            self.expense_card.value_label.setText(f"{DEFAULT_CURRENCY} {total_expenses:,.2f}")
            
            # Update balance card with color
            self.balance_card.value_label.setText(f"{DEFAULT_CURRENCY} {balance:,.2f}")
            if balance > 0:
                self.balance_card.value_label.setStyleSheet("font-size: 24px; font-weight: bold; color: green;")
            elif balance < 0:
                self.balance_card.value_label.setStyleSheet("font-size: 24px; font-weight: bold; color: red;")
            else:
                self.balance_card.value_label.setStyleSheet("font-size: 24px; font-weight: bold; color: blue;")
            
            # Populate income table
            self.income_table.setRowCount(len(income_results))
            for row, result in enumerate(income_results):
                # Format date properly - handle both string and date objects
                if isinstance(result.payment_date, str):
                    try:
                        date_obj = datetime.strptime(result.payment_date, '%Y-%m-%d').date()
                        formatted_date = date_obj.strftime("%d/%m/%Y")
                    except ValueError:
                        formatted_date = result.payment_date
                else:
                    formatted_date = result.payment_date.strftime("%d/%m/%Y")
                
                self.income_table.setItem(row, 0, QTableWidgetItem(formatted_date))
                self.income_table.setItem(row, 1, QTableWidgetItem(result.client_name))
                self.income_table.setItem(row, 2, QTableWidgetItem(result.concept))
                
                amount_item = QTableWidgetItem(f"{DEFAULT_CURRENCY} {result.amount:.2f}")
                amount_item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
                self.income_table.setItem(row, 3, amount_item)
            
            # Populate expense table
            self.expense_table.setRowCount(len(expense_results))
            for row, result in enumerate(expense_results):
                # Format date properly - handle both string and date objects
                if isinstance(result.expense_date, str):
                    try:
                        date_obj = datetime.strptime(result.expense_date, '%Y-%m-%d').date()
                        formatted_date = date_obj.strftime("%d/%m/%Y")
                    except ValueError:
                        formatted_date = result.expense_date
                else:
                    formatted_date = result.expense_date.strftime("%d/%m/%Y")
                
                self.expense_table.setItem(row, 0, QTableWidgetItem(formatted_date))
                self.expense_table.setItem(row, 1, QTableWidgetItem(result.provider_name or "-"))
                self.expense_table.setItem(row, 2, QTableWidgetItem(result.concept))
                
                amount_item = QTableWidgetItem(f"{DEFAULT_CURRENCY} {result.total:.2f}")
                amount_item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
                self.expense_table.setItem(row, 3, amount_item)
            
        except Exception as e:
            logger.error(f"Error loading balance report: {e}")
            QMessageBox.critical(self, "Error", f"Error al cargar reporte: {str(e)}")
    
    def export_report(self):
        """Export report to file"""
        try:
            # Get file path from user
            file_path, file_type = QFileDialog.getSaveFileName(
                self,
                "Exportar Balance General",
                f"balance_general_{self.date_from.date().toString('yyyy-MM-dd')}_to_{self.date_to.date().toString('yyyy-MM-dd')}",
                "Excel Files (*.xlsx);;CSV Files (*.csv);;JSON Files (*.json)"
            )
            
            if not file_path:
                return
            
            start_date = self.date_from.date().toPyDate()
            end_date = self.date_to.date().toPyDate()
            
            # Get data using same method as load_report
            db = SessionLocal()
            
            try:
                # Get income transactions
                income_query = text("""
                    SELECT p.payment_date, c.business_name as client_name, 
                           'Pago suscripción' as concept, p.amount
                    FROM payments p
                    JOIN clients c ON p.client_id = c.id
                    WHERE p.status = 'paid'
                    AND p.payment_date BETWEEN :start_date AND :end_date
                    ORDER BY p.payment_date DESC
                """)
                
                income_payments = db.execute(income_query, {
                    'start_date': start_date,
                    'end_date': end_date
                }).fetchall()
                
                # Get expense transactions
                expense_query = text("""
                    SELECT e.expense_date, pr.business_name as provider_name,
                           e.concept, e.total
                    FROM expenses e
                    JOIN providers pr ON e.provider_id = pr.id
                    WHERE e.status = 'paid'
                    AND e.expense_date BETWEEN :start_date AND :end_date
                    ORDER BY e.expense_date DESC
                """)
                
                paid_expenses = db.execute(expense_query, {
                    'start_date': start_date,
                    'end_date': end_date
                }).fetchall()
                
                # Calculate totals
                total_income = sum(row.amount for row in income_payments)
                total_expenses = sum(row.total for row in paid_expenses)
                balance = total_income - total_expenses
                
            finally:
                db.close()
            
            if file_path.endswith('.xlsx'):
                self._export_to_excel(file_path, income_payments, paid_expenses, total_income, total_expenses, balance, start_date, end_date)
            elif file_path.endswith('.csv'):
                self._export_to_csv(file_path, income_payments, paid_expenses, total_income, total_expenses, balance)
            elif file_path.endswith('.json'):
                self._export_to_json(file_path, income_payments, paid_expenses, total_income, total_expenses, balance, start_date, end_date)
            
            QMessageBox.information(self, "Éxito", f"Reporte exportado exitosamente a:\n{file_path}")
            
        except Exception as e:
            logger.error(f"Error exporting report: {e}")
            QMessageBox.critical(self, "Error", f"Error al exportar reporte: {str(e)}")
    
    def _export_to_excel(self, file_path, income_payments, paid_expenses, total_income, total_expenses, balance, start_date, end_date):
        """Export to Excel file"""
        wb = Workbook()
        
        # Summary sheet
        ws_summary = wb.active
        ws_summary.title = "Resumen"
        
        # Header
        ws_summary['A1'] = "BALANCE GENERAL"
        ws_summary['A1'].font = Font(size=16, bold=True)
        ws_summary['A2'] = f"Período: {start_date.strftime('%d/%m/%Y')} - {end_date.strftime('%d/%m/%Y')}"
        
        # Summary data
        ws_summary['A4'] = "RESUMEN FINANCIERO"
        ws_summary['A4'].font = Font(size=14, bold=True)
        
        ws_summary['A6'] = "Total Ingresos:"
        ws_summary['B6'] = f"{DEFAULT_CURRENCY} {total_income:,.2f}"
        ws_summary['B6'].fill = PatternFill(start_color="90EE90", end_color="90EE90", fill_type="solid")
        
        ws_summary['A7'] = "Total Gastos:"
        ws_summary['B7'] = f"{DEFAULT_CURRENCY} {total_expenses:,.2f}"
        ws_summary['B7'].fill = PatternFill(start_color="FFB6C1", end_color="FFB6C1", fill_type="solid")
        
        ws_summary['A8'] = "Balance:"
        ws_summary['B8'] = f"{DEFAULT_CURRENCY} {balance:,.2f}"
        if balance > 0:
            ws_summary['B8'].fill = PatternFill(start_color="90EE90", end_color="90EE90", fill_type="solid")
        elif balance < 0:
            ws_summary['B8'].fill = PatternFill(start_color="FFB6C1", end_color="FFB6C1", fill_type="solid")
        
        # Income sheet
        ws_income = wb.create_sheet("Ingresos")
        ws_income['A1'] = "DETALLE DE INGRESOS"
        ws_income['A1'].font = Font(size=14, bold=True)
        
        headers = ["Fecha", "Cliente", "Concepto", "Monto"]
        for col, header in enumerate(headers, 1):
            cell = ws_income.cell(row=3, column=col, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="E6E6FA", end_color="E6E6FA", fill_type="solid")
        
        for row, payment in enumerate(income_payments, 4):
            ws_income.cell(row=row, column=1, value=payment.payment_date.strftime("%d/%m/%Y"))
            ws_income.cell(row=row, column=2, value=payment.client_name)
            ws_income.cell(row=row, column=3, value=payment.concept)
            ws_income.cell(row=row, column=4, value=payment.amount)
        
        # Expense sheet
        ws_expense = wb.create_sheet("Gastos")
        ws_expense['A1'] = "DETALLE DE GASTOS"
        ws_expense['A1'].font = Font(size=14, bold=True)
        
        for col, header in enumerate(headers, 1):
            cell = ws_expense.cell(row=3, column=col, value=header.replace("Cliente", "Proveedor"))
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="E6E6FA", end_color="E6E6FA", fill_type="solid")
        
        for row, expense in enumerate(paid_expenses, 4):
            ws_expense.cell(row=row, column=1, value=expense.expense_date.strftime("%d/%m/%Y"))
            ws_expense.cell(row=row, column=2, value=expense.provider_name or "-")
            ws_expense.cell(row=row, column=3, value=expense.concept)
            ws_expense.cell(row=row, column=4, value=expense.total)
        
        wb.save(file_path)
    
    def _export_to_csv(self, file_path, income_payments, paid_expenses, total_income, total_expenses, balance):
        """Export to CSV file"""
        with open(file_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Summary
            writer.writerow(["BALANCE GENERAL"])
            writer.writerow([])
            writer.writerow(["RESUMEN"])
            writer.writerow(["Total Ingresos", f"{DEFAULT_CURRENCY} {total_income:,.2f}"])
            writer.writerow(["Total Gastos", f"{DEFAULT_CURRENCY} {total_expenses:,.2f}"])
            writer.writerow(["Balance", f"{DEFAULT_CURRENCY} {balance:,.2f}"])
            writer.writerow([])
            
            # Income details
            writer.writerow(["DETALLE DE INGRESOS"])
            writer.writerow(["Fecha", "Cliente", "Concepto", "Monto"])
            for payment in income_payments:
                writer.writerow([
                    payment.payment_date.strftime("%d/%m/%Y"),
                    payment.client_name,
                    payment.concept,
                    f"{DEFAULT_CURRENCY} {payment.amount:.2f}"
                ])
            
            writer.writerow([])
            
            # Expense details
            writer.writerow(["DETALLE DE GASTOS"])
            writer.writerow(["Fecha", "Proveedor", "Concepto", "Monto"])
            for expense in paid_expenses:
                writer.writerow([
                    expense.expense_date.strftime("%d/%m/%Y"),
                    expense.provider_name or "-",
                    expense.concept,
                    f"{DEFAULT_CURRENCY} {expense.total:.2f}"
                ])
    
    def _export_to_json(self, file_path, income_payments, paid_expenses, total_income, total_expenses, balance, start_date, end_date):
        """Export to JSON file"""
        data = {
            "balance_general": {
                "periodo": {
                    "inicio": start_date.strftime("%Y-%m-%d"),
                    "fin": end_date.strftime("%Y-%m-%d")
                },
                "resumen": {
                    "total_ingresos": total_income,
                    "total_gastos": total_expenses,
                    "balance": balance
                },
                "ingresos": [
                    {
                        "fecha": p.payment_date.strftime("%Y-%m-%d"),
                        "cliente": p.client_name,
                        "concepto": p.concept,
                        "monto": p.amount
                    }
                    for p in income_payments
                ],
                "gastos": [
                    {
                        "fecha": e.expense_date.strftime("%Y-%m-%d"),
                        "proveedor": e.provider_name,
                        "concepto": e.concept,
                        "monto": e.total
                    }
                    for e in paid_expenses
                ]
            }
        }
        
        with open(file_path, 'w', encoding='utf-8') as jsonfile:
            json.dump(data, jsonfile, indent=2, ensure_ascii=False)
    
    def refresh(self):
        """Refresh the report"""
        self.load_report()
