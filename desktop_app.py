import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QTabWidget, QWidget, QVBoxLayout, 
                           QLabel, QPushButton, QTableWidget, QTableWidgetItem, QFormLayout, 
                           QLineEdit, QDateEdit, QComboBox, QMessageBox, QHBoxLayout)
from PyQt6.QtCore import Qt, QDate
from src.models.patient import Patient
from src.models.expense import Expense
from src.models.database import create_tables
import locale

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("نظام إدارة نفقات المرضى")
        self.setGeometry(100, 100, 1200, 800)
        
        # Set Arabic locale
        locale.setlocale(locale.LC_ALL, 'ar_SA.UTF-8')
        
        # Create main widget and layout
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QVBoxLayout(main_widget)
        
        # Create tab widget
        tabs = QTabWidget()
        layout.addWidget(tabs)
        
        # Create tabs
        patients_tab = QWidget()
        expenses_tab = QWidget()
        reports_tab = QWidget()
        
        tabs.addTab(patients_tab, "المرضى")
        tabs.addTab(expenses_tab, "النفقات")
        tabs.addTab(reports_tab, "التقارير")
        
        # Setup patients tab
        self.setup_patients_tab(patients_tab)
        self.setup_expenses_tab(expenses_tab)
        self.setup_reports_tab(reports_tab)
        
        # Initialize database
        create_tables()
        
        # Load initial data
        self.load_patients()

    def setup_patients_tab(self, tab):
        layout = QVBoxLayout(tab)
        
        # Form for adding new patients
        form_layout = QFormLayout()
        
        self.patient_name = QLineEdit()
        self.arrival_date = QDateEdit()
        self.arrival_date.setDate(QDate.currentDate())
        self.country = QLineEdit()
        self.treatment_type = QLineEdit()
        
        form_layout.addRow("اسم المريض:", self.patient_name)
        form_layout.addRow("تاريخ الوصول:", self.arrival_date)
        form_layout.addRow("البلد:", self.country)
        form_layout.addRow("نوع العلاج:", self.treatment_type)
        
        add_button = QPushButton("إضافة مريض")
        add_button.clicked.connect(self.add_patient)
        form_layout.addRow(add_button)
        
        layout.addLayout(form_layout)
        
        # Table for displaying patients
        self.patients_table = QTableWidget()
        self.patients_table.setColumnCount(5)
        self.patients_table.setHorizontalHeaderLabels(["الاسم", "تاريخ الوصول", "البلد", "نوع العلاج", "إجمالي النفقات"])
        layout.addWidget(self.patients_table)

    def setup_expenses_tab(self, tab):
        layout = QVBoxLayout(tab)
        
        # Form for adding new expenses
        form_layout = QFormLayout()
        
        self.expense_patient = QComboBox()
        self.expense_type = QComboBox()
        self.expense_type.addItems(["سكن", "شخصي", "علاج"])
        self.expense_amount = QLineEdit()
        self.expense_date = QDateEdit()
        self.expense_date.setDate(QDate.currentDate())
        self.expense_description = QLineEdit()
        
        form_layout.addRow("المريض:", self.expense_patient)
        form_layout.addRow("نوع النفقة:", self.expense_type)
        form_layout.addRow("المبلغ:", self.expense_amount)
        form_layout.addRow("التاريخ:", self.expense_date)
        form_layout.addRow("الوصف:", self.expense_description)
        
        add_button = QPushButton("إضافة نفقة")
        add_button.clicked.connect(self.add_expense)
        form_layout.addRow(add_button)
        
        layout.addLayout(form_layout)
        
        # Table for displaying expenses
        self.expenses_table = QTableWidget()
        self.expenses_table.setColumnCount(5)
        self.expenses_table.setHorizontalHeaderLabels(["المريض", "النوع", "المبلغ", "التاريخ", "الوصف"])
        layout.addWidget(self.expenses_table)

    def setup_reports_tab(self, tab):
        layout = QVBoxLayout(tab)
        
        # Patient selection for reports
        form_layout = QFormLayout()
        self.report_patient = QComboBox()
        form_layout.addRow("المريض:", self.report_patient)
        
        # Export button
        export_button = QPushButton("تصدير التقرير")
        export_button.clicked.connect(self.export_report)
        form_layout.addRow(export_button)
        
        layout.addLayout(form_layout)
        
        # Report content
        self.report_content = QWidget()
        report_layout = QVBoxLayout(self.report_content)
        self.report_summary = QLabel()
        report_layout.addWidget(self.report_summary)
        
        layout.addWidget(self.report_content)

    def add_patient(self):
        try:
            patient = Patient(
                name=self.patient_name.text(),
                arrival_date=self.arrival_date.date().toString(Qt.DateFormat.ISODate),
                country_of_origin=self.country.text(),
                treatment_type=self.treatment_type.text()
            )
            patient.save()
            self.load_patients()
            self.patient_name.clear()
            self.country.clear()
            self.treatment_type.clear()
            QMessageBox.information(self, "نجاح", "تمت إضافة المريض بنجاح")
        except Exception as e:
            QMessageBox.critical(self, "خطأ", f"حدث خطأ: {str(e)}")

    def add_expense(self):
        try:
            patient_id = self.expense_patient.currentData()
            expense = Expense(
                patient_id=patient_id,
                expense_type=self.expense_type.currentText(),
                amount=float(self.expense_amount.text()),
                expense_date=self.expense_date.date().toString(Qt.DateFormat.ISODate),
                description=self.expense_description.text()
            )
            expense.save()
            self.load_expenses()
            self.expense_amount.clear()
            self.expense_description.clear()
            self.load_patients()  # Refresh patients to update totals
            QMessageBox.information(self, "نجاح", "تمت إضافة النفقة بنجاح")
        except Exception as e:
            QMessageBox.critical(self, "خطأ", f"حدث خطأ: {str(e)}")

    def load_patients(self):
        patients = Patient.get_all()
        self.patients_table.setRowCount(len(patients))
        self.expense_patient.clear()
        self.report_patient.clear()
        
        for i, patient in enumerate(patients):
            self.patients_table.setItem(i, 0, QTableWidgetItem(patient.name))
            self.patients_table.setItem(i, 1, QTableWidgetItem(patient.arrival_date))
            self.patients_table.setItem(i, 2, QTableWidgetItem(patient.country_of_origin))
            self.patients_table.setItem(i, 3, QTableWidgetItem(patient.treatment_type))
            total = patient.get_total_expenses()
            self.patients_table.setItem(i, 4, QTableWidgetItem(f"{total:,.2f} ر.س"))
            
            self.expense_patient.addItem(patient.name, patient.id)
            self.report_patient.addItem(patient.name, patient.id)

    def load_expenses(self):
        expenses = Expense.get_all()
        self.expenses_table.setRowCount(len(expenses))
        
        for i, expense in enumerate(expenses):
            patient = Patient.get_by_id(expense.patient_id)
            self.expenses_table.setItem(i, 0, QTableWidgetItem(patient.name if patient else ""))
            self.expenses_table.setItem(i, 1, QTableWidgetItem(expense.expense_type))
            self.expenses_table.setItem(i, 2, QTableWidgetItem(f"{expense.amount:,.2f} ر.س"))
            self.expenses_table.setItem(i, 3, QTableWidgetItem(expense.expense_date))
            self.expenses_table.setItem(i, 4, QTableWidgetItem(expense.description))

    def export_report(self):
        try:
            from openpyxl import Workbook
            from datetime import datetime
            
            wb = Workbook()
            ws = wb.active
            ws.title = "تقرير النفقات"
            
            # Add headers
            headers = ["اسم المريض", "نوع النفقة", "المبلغ", "التاريخ", "الوصف"]
            for col, header in enumerate(headers, 1):
                ws.cell(row=1, column=col, value=header)
            
            # Add data
            row = 2
            patient_id = self.report_patient.currentData()
            if patient_id:
                patient = Patient.get_by_id(patient_id)
                expenses = Expense.get_by_patient(patient_id)
                
                for expense in expenses:
                    ws.cell(row=row, column=1, value=patient.name)
                    ws.cell(row=row, column=2, value=expense.expense_type)
                    ws.cell(row=row, column=3, value=expense.amount)
                    ws.cell(row=row, column=4, value=expense.expense_date)
                    ws.cell(row=row, column=5, value=expense.description)
                    row += 1
            
            # Save file
            filename = f"تقرير_النفقات_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            wb.save(filename)
            QMessageBox.information(self, "نجاح", f"تم تصدير التقرير إلى {filename}")
        except Exception as e:
            QMessageBox.critical(self, "خطأ", f"حدث خطأ أثناء تصدير التقرير: {str(e)}")

def main():
    app = QApplication(sys.argv)
    
    # Set application style to fusion for better cross-platform appearance
    app.setStyle('Fusion')
    
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == '__main__':
    main()