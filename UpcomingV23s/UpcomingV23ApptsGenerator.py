import os

import openpyxl
import pyodbc
from openpyxl.styles import Alignment, Font

from ConnectionLoader import ConnectionLoader

conn = ConnectionLoader()
connection = pyodbc.connect(conn.get_connection_string())
cursor = connection.cursor()

cursor.execute("SELECT FirstName + ' ' + LastName AS Name, StartTime AS AppointmentDateTime, StudySelection AS Study FROM (SELECT PatientId, StartTime, StudySelection, ROW_NUMBER() OVER (PARTITION BY PatientId ORDER BY StartTime) AS RowNumber FROM PatientAppointment WHERE CAST(StartTime AS DATE) >= CAST(GETDATE() AS DATE) AND (StudySelection LIKE '%GZBJ%' OR StudySelection LIKE 'GOA1') AND VisitIdList LIKE '%4238%' AND RowStatus = 'A' ) AS AllAppointments INNER JOIN Patient ON AllAppointments.PatientId = Patient.PatientId WHERE RowNumber = 1")
appointments = cursor.fetchall()

workbook = openpyxl.Workbook()
sheet = workbook.active

sheet.append(['UPCOMING V23s'])
sheet.append(['Patient Name', 'Appointment Date & Time', 'Study'])

for appointment in appointments:
    sheet.append(list(appointment))

sheet.column_dimensions['A'].width = 14
sheet.column_dimensions['B'].width = 23
sheet.column_dimensions['C'].width = 12

sheet.merge_cells('A1:C1')
sheet['A1'].font = Font(bold=True, size=20)
sheet['A1'].alignment = Alignment(horizontal='center', vertical='center')
sheet['A2'].font = Font(bold=True)
sheet['B2'].font = Font(bold=True)
sheet['C2'].font = Font(bold=True)

for cell in sheet['B']:
    cell.number_format = 'YYYY/MM/DD HH:mm'

workbook.save('UpcomingV23Report.xlsx')
os.startfile('UpcomingV23Report.xlsx')