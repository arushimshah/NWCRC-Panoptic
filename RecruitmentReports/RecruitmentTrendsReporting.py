import os
from datetime import datetime, timedelta

import openpyxl
import pyodbc
from dateutil.relativedelta import relativedelta
from openpyxl.styles import Font

from ConnectionLoader import ConnectionLoader

workbook = openpyxl.Workbook()
sheet = workbook.active


def sum_data(data):
    lead_count = 0
    screen_count = 0
    for row in data:
        lead_count += row[2] if row[2] else 0
        screen_count += row[4] if row[4] else 0

    return lead_count, screen_count


def add_header():
    sheet.append(['Month', 'Year', 'Metric', 'Value'])


def add_entry(data):
    sheet.append([datetime.strftime(data[0], '%B'), datetime.strftime(data[0], '%Y'), 'Leads', data[1]])
    sheet.append([datetime.strftime(data[0], '%B'), datetime.strftime(data[0], '%Y'), 'Screens', data[2]])


def format_all():
    sheet.column_dimensions['A'].width = 13
    for cell in sheet['1']:
        cell.font = Font(bold=True)


conn = ConnectionLoader()
connection = pyodbc.connect(conn.get_connection_string())
cursor = connection.cursor()
month_query = "EXEC sp_GetRecruitmentCountsForMonth @CompareDate=?"

offset = ''
while not offset.isnumeric():
    offset = input(f'How many months back would you like to view? ')

date = datetime.today() - relativedelta(months=int(offset))
add_header()

while date < datetime.today():
    cursor.execute(month_query, date)
    total_leads, total_screens = sum_data(cursor.fetchall())
    add_entry([date, total_leads, total_screens])

    date += relativedelta(months=1)

format_all()
workbook.save('RecruitmentTrends.xlsx')
os.startfile('RecruitmentTrends.xlsx')