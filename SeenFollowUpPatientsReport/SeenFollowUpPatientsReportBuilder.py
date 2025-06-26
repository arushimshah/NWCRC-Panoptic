import os
from datetime import datetime, timedelta

import openpyxl
import pyodbc
from openpyxl.styles import Font, Alignment

from ConnectionLoader import ConnectionLoader


conn = ConnectionLoader()
connection = pyodbc.connect(conn.get_connection_string())
cursor = connection.cursor()
query = "EXEC sp_GetSeenFollowUpPatientsFor @StartDate=?, @EndDate=?"

workbook = openpyxl.Workbook()
sheet = workbook.active

week = datetime.today() - timedelta(weeks=1)
start_date = week - timedelta(days=week.weekday())
end_date = start_date + timedelta(days=4)

cursor.execute(query, start_date, end_date)

sheet.append([f'Appointments for week of {start_date.strftime('%m-%d-%y')}'])
sheet.append(['Patient Name', 'Coordinator', 'Date Seen', 'Visit', 'ECG', 'Labs', 'Imaging'])

for row in cursor.fetchall():
    sheet.append([row[0], row[3], row[1], row[2]])

sheet.merge_cells('A1:G1')
sheet['A1'].alignment = Alignment(horizontal='center', vertical='center')
sheet['A1'].font = Font(bold=True, size=20)
for cell in sheet['2']:
    cell.font = Font(bold=True)

sheet.column_dimensions['A'].width = 18
sheet.column_dimensions['B'].width = 13
sheet.column_dimensions['C'].width = 14
sheet.column_dimensions['D'].width = 17

workbook.save(f'FollowUpAppointments{start_date.strftime('%m-%d-%y')}.xlsx')
os.startfile(f'FollowUpAppointments{start_date.strftime('%m-%d-%y')}.xlsx')