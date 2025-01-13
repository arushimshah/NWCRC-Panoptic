import os

import openpyxl
import pyodbc
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table
from ConnectionLoader import ConnectionLoader

conn = ConnectionLoader()
connection = pyodbc.connect(conn.get_connection_string())

cursor = connection.cursor()

cursor.execute("SELECT PatientStudy.PatientId, FirstName, LastName, ProtocolNumber, ScreenDate, ItemValue, LabComment FROM PatientStudy INNER JOIN Patient ON PatientStudy.PatientId = Patient.PatientId INNER JOIN Protocol ON PatientStudy.ProtocolId = Protocol.ProtocolId INNER JOIN ApplicationList ON PatientStudy.StudyStatusId = ApplicationList.ApplicationListId WHERE CAST(ScreenDate AS DATE) >= '1/1/2024' AND Rollover = 0 ORDER BY ScreenDate")
screens = cursor.fetchall()

complete_screen = []
for s in screens:
    query = "SELECT IndicationName, LeadSourceName, DATEADD(DAY, DATEDIFF(DAY, 0, ReceivedDate), 0) AS ReceivedDate, ItemValue, IsCentral, IsLocal, IsDatabase FROM PatientIndication LEFT JOIN IndicationAdapter ON PatientIndication.IndicationId = IndicationAdapter.PM360IndicationId LEFT JOIN Indication ON IndicationAdapter.IndicationId = Indication.IndicationID LEFT JOIN LeadSourceAdapter ON PatientIndication.ReferralSourceId = LeadSourceAdapter.ReferralSourceId LEFT JOIN LeadSource on LeadSourceAdapter.LeadSourceId = LeadSource.LeadSourceId LEFT JOIN ApplicationList ON PatientIndication.ReferralSourceId = ApplicationList.ApplicationListId WHERE PatientId = {} AND PatientIndication.RowStatus = 'A' ORDER BY ReceivedDate DESC".format(s[0])
    cursor.execute(query)

    indication = None
    indications = cursor.fetchall()
    for r in indications:
        if r[2] <= s[4]:
            indication = r
            break

    specific = ''
    LCD = ''
    if indication is not None:
        lead_source = indication[1]
        if indication[3] is not None and indication[3].startswith('TrialPartners - '):
            specific = indication[3].replace('TrialPartners - ', '')
        elif indication[3] is not None and indication[3].startswith('Autocruitment - '):
            specific = indication[3].replace('Autocruitment - ', '')
        elif indication[3] is not None and indication[3].startswith('StudyTeam - '):
            specific = indication[3].replace('StudyTeam - ', '')
        elif indication[3] is not None and indication[3].startswith('Facebook - '):
            specific = indication[3].replace('Facebook - ', '')
        elif indication[3] is not None and indication[3].startswith('Splash - '):
            specific = indication[3].replace('Splash - ', '')
        elif indication[3] is not None and indication[3].startswith('IQVIA - '):
            specific = indication[3].replace('IQVIA - ', '')
        elif indication[3] is not None and indication[3].startswith('Subjectwell - '):
            specific = indication[3].replace('Subjectwell - ', '')
        elif indication[3] is not None and indication[3].startswith('Clinlife - '):
            specific = indication[3].replace('Clinlife - ', '')
        elif indication[3] is not None and indication[3].startswith('Acurian - '):
            specific = indication[3].replace('Acurian - ', '')
        elif indication[3] is not None and indication[3].startswith('C6 - '):
            specific = indication[3].replace('C6 - ', '')
        elif indication[3] is not None and indication[3].startswith('Citeline - '):
            specific = indication[3].replace('Citeline - ', '')
        elif indication[3] is not None and indication[3].startswith('Landing Page - '):
            specific = indication[3].replace('Landing Page - ', '')
        elif indication[3] is not None and indication[3].startswith('SiteRX - '):
            specific = indication[3].replace('SiteRX - ', '')

        if indication[4] == 1:
            LCD = 'Central'
        elif indication[5] == 1:
            LCD = 'Local'
        elif indication[6] == 1:
            LCD = 'Database'

    if indication is not None:
        complete_screen.append([s[1], s[2], indication[2], lead_source, specific, s[3], s[4], indication[0], LCD, s[5], s[6]])
    else:
        complete_screen.append([s[1], s[2], None, None, None, s[3], s[4], None, None, s[5], s[6]])

workbook = openpyxl.Workbook()
sheet = workbook.active

sheet.append(('First', 'Last', 'Date Added', 'Lead Source', 'Specific', 'Protocol Id', 'Screen Date', 'Indication', 'Local, Central, or Database', 'Status', 'Comment'))
for row in complete_screen:
    sheet.append(row)

sheet.column_dimensions['A'].width = 18
sheet.column_dimensions['B'].width = 22
sheet.column_dimensions['C'].width = 12.5
sheet.column_dimensions['D'].width = 14
sheet.column_dimensions['E'].width = 18
sheet.column_dimensions['F'].width = 35
sheet.column_dimensions['G'].width = 13
sheet.column_dimensions['H'].width = 26
sheet.column_dimensions['I'].width = 25
sheet.column_dimensions['J'].width = 16
sheet.column_dimensions['K'].width = 230

for cell in sheet['C']:
    cell.number_format = 'YYYY/MM/DD'
for cell in sheet['G']:
    cell.number_format = 'YYYY/MM/DD'

table = Table(displayName="Data", ref="A1:" + get_column_letter(sheet.max_column) + str(sheet.max_row))
sheet.add_table(table)

workbook.save('Screen Data.xlsx')

os.startfile('Screen Data.xlsx')