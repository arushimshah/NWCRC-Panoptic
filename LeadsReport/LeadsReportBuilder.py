import os
import re
from datetime import datetime

import openpyxl
import pyodbc
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table

from ConnectionLoader import ConnectionLoader


class Lead:
    def __init__(self, name, phone, received_date, indication, source, long_source, central, local, database):
        self.name = name
        self.phone = phone
        self.received_date = received_date
        self.indication = indication
        self.source = source
        self.long_source = long_source
        self.central = central
        self.local = local
        self.database = database

    def specific(self):
        if self.long_source is None:
            return ''

        if self.long_source.startswith('TrialPartners - '):
            return self.long_source.replace('TrialPartners - ', '')
        elif self.long_source.startswith('Autocruitment - '):
            return self.long_source.replace('Autocruitment - ', '')
        elif self.long_source.startswith('StudyTeam - '):
            return self.long_source.replace('StudyTeam - ', '')
        elif self.long_source.startswith('Facebook - '):
            return self.long_source.replace('Facebook - ', '')
        elif self.long_source.startswith('Splash - '):
            return self.long_source.replace('Splash - ', '')
        elif self.long_source.startswith('IQVIA - '):
            return self.long_source.replace('IQVIA - ', '')
        elif self.long_source.startswith('Subjectwell - '):
            return self.long_source.replace('Subjectwell - ', '')
        elif self.long_source.startswith('Clinlife - '):
            return self.long_source.replace('Clinlife - ', '')
        elif self.long_source.startswith('Acurian - '):
            return self.long_source.replace('Acurian - ', '')
        elif self.long_source.startswith('C6 - '):
            return self.long_source.replace('C6 - ', '')
        elif self.long_source.startswith('Citeline - '):
            return self.long_source.replace('Citeline - ', '')
        elif self.long_source.startswith('Landing Page - '):
            return self.long_source.replace('Landing Page - ', '')
        elif self.long_source.startswith('SiteRX - '):
            return self.long_source.replace('SiteRX - ', '')


    def CLD(self):
        if self.central == 1:
            return "Central"
        elif self.local == 1:
            return "Local"
        elif self.database == 1:
            return "Database"

        return ''


conn = ConnectionLoader()
connection = pyodbc.connect(conn.get_connection_string())
cursor = connection.cursor()

pattern = re.compile("\\d{1,2}/\\d{1,2}/\\d{2,4}")
start_date = ''
end_date = ''
while not pattern.match(start_date) and not pattern.match(end_date):
    start_date = input("Enter start date (format: MM/DD/YYYY): ")
    end_date = input("Enter end date (format: MM/DD/YYYY): ")
    if pattern.match(start_date) and end_date == 'today':
        end_date = datetime.now().strftime('%m/%d/%Y')
    print()

query = "EXEC sp_LeadsForDateRange @StartDate='{}', @EndDate='{}'".format(start_date, end_date)
cursor.execute(query)
raw_leads = cursor.fetchall()

leads = []
for row in raw_leads:
    leads.append(Lead(row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8]))

workbook = openpyxl.Workbook()
sheet = workbook.active

sheet.append(('Patient Name', 'Phone Number', 'Lead Date', 'Indication', 'Lead Source', 'Specific Source', 'Local/Central/Database'))
for lead in leads:
    sheet.append([lead.name, lead.phone, lead.received_date, lead.indication, lead.source, lead.specific(), lead.CLD()])

sheet.column_dimensions['A'].width = 35
sheet.column_dimensions['B'].width = 15
sheet.column_dimensions['C'].width = 12
sheet.column_dimensions['D'].width = 30
sheet.column_dimensions['E'].width = 15
sheet.column_dimensions['F'].width = 18
sheet.column_dimensions['G'].width = 22

for cell in sheet['C']:
    cell.number_format = 'YYYY/MM/DD'

table = Table(displayName="Data", ref="A1:" + get_column_letter(sheet.max_column) + str(sheet.max_row))
sheet.add_table(table)

workbook.save('Lead Data.xlsx')
os.startfile('Lead Data.xlsx')