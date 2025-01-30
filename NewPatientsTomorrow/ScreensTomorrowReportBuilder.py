import os
from datetime import datetime, timedelta

import pyodbc

from ConnectionLoader import ConnectionLoader
from ExcelBook2 import ExcelBook2


def is_date_saturday(date):
    return date.weekday() == 5


def is_date_sunday(date):
    return date.weekday() == 6


def increment_date(date):
    date += timedelta(days=1)

    if is_date_saturday(date):
        date += timedelta(days=2)
    elif is_date_sunday(date):
        date += timedelta(days=1)

    return date


conn = ConnectionLoader()
connection = pyodbc.connect(conn.get_connection_string())
cursor = connection.cursor()

date = increment_date(datetime.now())

book = ExcelBook2()
book.name_sheet(f'{date.strftime('%m-%d-%y')}')

query  = "EXEC sp_ScreenAppointmentsReportByDay @Date=?"

cursor.execute(query, date)
appointments = cursor.fetchall()

while len(appointments) < 1:
    date = increment_date(date)
    cursor.execute(query, date)
    appointments = cursor.fetchall()

book.add_header(date)
for appointment in appointments:
    book.add_row(list(appointment))

book.format_all()

book.save_as(f'Screens{date.strftime('%m-%d-%y')}.xlsx')
os.startfile(f'Screens{date.strftime('%m-%d-%y')}.xlsx')