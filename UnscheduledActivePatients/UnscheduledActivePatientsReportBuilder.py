import os

import openpyxl
import pyodbc
from openpyxl.styles import Font, Alignment

from ConnectionLoader import ConnectionLoader

conn = ConnectionLoader()
connection = pyodbc.connect(conn.get_connection_string())
cursor = connection.cursor()

cursor.execute("SELECT * FROM rpt_PatientsInActiveStudiesWithNoFutureAppointments ORDER BY Coordinator")

workbook = openpyxl.Workbook()
sheet = workbook.active

sheet.append(['UNSCHEDULED PATIENTS'])
sheet.append(['Patient Name', 'Coordinator', 'Protocol', 'Patient Status', 'Latest Appointment Time', 'Latest Appointment Type'])

for row in cursor.fetchall():
    sheet.append(list(row))

sheet.column_dimensions['A'].width = 22.5
sheet.column_dimensions['B'].width = 11.5
sheet.column_dimensions['C'].width = 19.5
sheet.column_dimensions['D'].width = 12.5
sheet.column_dimensions['E'].width = 22.5
sheet.column_dimensions['F'].width = 22.5

sheet.merge_cells('A1:F1')
sheet['A1'].font = Font(bold=True, size=20)
sheet['A1'].alignment = Alignment(horizontal='center', vertical='center')
sheet['A2'].font = Font(bold=True)
sheet['B2'].font = Font(bold=True)
sheet['C2'].font = Font(bold=True)
sheet['D2'].font = Font(bold=True)
sheet['E2'].font = Font(bold=True)
sheet['F2'].font = Font(bold=True)

for cell in sheet['E']:
    cell.number_format = 'YYYY/MM/DD HH:mm'

workbook.save('UnscheduledActivePatientsReport.xlsx')
os.startfile('UnscheduledActivePatientsReport.xlsx')