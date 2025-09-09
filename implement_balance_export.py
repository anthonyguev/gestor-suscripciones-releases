#!/usr/bin/env python3
"""
Script to implement export functionality in Balance General
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def implement_balance_export():
    """Add export functionality to Balance General"""
    
    file_path = "/home/dev1/Proyectos/CONTROL/subscription_manager/views/reports/balance_report.py"
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Add imports for export functionality
    old_imports = """from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QDateEdit, QTableWidget, QTableWidgetItem, QMessageBox,
    QHeaderView, QGroupBox, QGridLayout
)
from PyQt6.QtCore import Qt, QDate, pyqtSignal
from PyQt6.QtGui import QFont
from controllers.payment_controller import PaymentController
from controllers.expense_controller import ExpenseController
from config.settings import DEFAULT_CURRENCY
from datetime import date
import logging"""

    new_imports = """from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QDateEdit, QTableWidget, QTableWidgetItem, QMessageBox,
    QHeaderView, QGroupBox, QGridLayout, QFileDialog
)
from PyQt6.QtCore import Qt, QDate, pyqtSignal
from PyQt6.QtGui import QFont
from controllers.payment_controller import PaymentController
from controllers.expense_controller import ExpenseController
from config.settings import DEFAULT_CURRENCY
from datetime import date
import logging
import csv
import json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment"""

    new_content = content.replace(old_imports, new_imports)
    
    # Replace the export_report method
    old_export = """    def export_report(self):
        \"\"\"Export report to file\"\"\"
        QMessageBox.information(self, "Exportar", "Función de exportación en desarrollo")"""

    new_export = """    def export_report(self):
        \"\"\"Export report to file\"\"\"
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
            
            # Get data
            payments = self.payment_controller.get_all_payments()
            income_payments = [
                p for p in payments 
                if p.payment_date and start_date <= p.payment_date <= end_date 
                and p.status.value == "PAID"
            ]
            
            expenses = self.expense_controller.get_expenses_by_date_range(start_date, end_date)
            paid_expenses = [e for e in expenses if e.status.value == "PAID"]
            
            # Calculate totals
            total_income = sum(p.amount for p in income_payments)
            total_expenses = sum(e.total for e in paid_expenses)
            balance = total_income - total_expenses
            
            if file_path.endswith('.xlsx'):
                self._export_to_excel(file_path, income_payments, paid_expenses, total_income, total_expenses, balance, start_date, end_date)
            elif file_path.endswith('.csv'):
                self._export_to_csv(file_path, income_payments, paid_expenses, total_income, total_expenses, balance)
            elif file_path.endswith('.json'):
                self._export_to_json(file_path, income_payments, paid_expenses, total_income, total_expenses, balance, start_date, end_date)
            
            QMessageBox.information(self, "Éxito", f"Reporte exportado exitosamente a:\\n{file_path}")
            
        except Exception as e:
            logger.error(f"Error exporting report: {e}")
            QMessageBox.critical(self, "Error", f"Error al exportar reporte: {str(e)}")
    
    def _export_to_excel(self, file_path, income_payments, paid_expenses, total_income, total_expenses, balance, start_date, end_date):
        \"\"\"Export to Excel file\"\"\"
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
            ws_income.cell(row=row, column=2, value=payment.client.display_name)
            ws_income.cell(row=row, column=3, value="Pago suscripción")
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
            ws_expense.cell(row=row, column=2, value=expense.provider.display_name if expense.provider else "-")
            ws_expense.cell(row=row, column=3, value=expense.concept)
            ws_expense.cell(row=row, column=4, value=expense.total)
        
        wb.save(file_path)
    
    def _export_to_csv(self, file_path, income_payments, paid_expenses, total_income, total_expenses, balance):
        \"\"\"Export to CSV file\"\"\"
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
                    payment.client.display_name,
                    "Pago suscripción",
                    f"{DEFAULT_CURRENCY} {payment.amount:.2f}"
                ])
            
            writer.writerow([])
            
            # Expense details
            writer.writerow(["DETALLE DE GASTOS"])
            writer.writerow(["Fecha", "Proveedor", "Concepto", "Monto"])
            for expense in paid_expenses:
                writer.writerow([
                    expense.expense_date.strftime("%d/%m/%Y"),
                    expense.provider.display_name if expense.provider else "-",
                    expense.concept,
                    f"{DEFAULT_CURRENCY} {expense.total:.2f}"
                ])
    
    def _export_to_json(self, file_path, income_payments, paid_expenses, total_income, total_expenses, balance, start_date, end_date):
        \"\"\"Export to JSON file\"\"\"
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
                        "cliente": p.client.display_name,
                        "concepto": "Pago suscripción",
                        "monto": p.amount
                    }
                    for p in income_payments
                ],
                "gastos": [
                    {
                        "fecha": e.expense_date.strftime("%Y-%m-%d"),
                        "proveedor": e.provider.display_name if e.provider else None,
                        "concepto": e.concept,
                        "monto": e.total
                    }
                    for e in paid_expenses
                ]
            }
        }
        
        with open(file_path, 'w', encoding='utf-8') as jsonfile:
            json.dump(data, jsonfile, indent=2, ensure_ascii=False)"""

    new_content = new_content.replace(old_export, new_export)
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print("✅ Funcionalidad de exportar implementada en Balance General")
    print("✅ Soporta exportación a Excel, CSV y JSON")

if __name__ == "__main__":
    implement_balance_export()
