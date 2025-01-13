import os
from datetime import datetime, timedelta
from pathlib import Path

import pyodbc

from ConnectionLoader import ConnectionLoader
from ExcelBook import ExcelBook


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


def write_appointments(appointments):
    row = 3
    prev_coord = appointments[0][6]
    for appointment in appointments:
        if appointment[6] != prev_coord:
            book.add_spacer_row(row)
            prev_coord = appointment[6]
            row += 1
        book.add_row(list(appointment))
        row += 1


def archive_previous_file(filename):
    destination = Path('./MorningAppointmentReportArchive/')
    src_file = Path(filename)

    if src_file.is_file():
        new_path = destination / filename
        src_file.rename(new_path)


conn = ConnectionLoader()
connection = pyodbc.connect(conn.get_connection_string())
cursor = connection.cursor()

date = datetime.now()
archive_previous_file(f'Appointments{date.strftime('%m-%d-%y')}.xlsx')
date = increment_date(date)

book = ExcelBook()
book.name_sheet(f'{date.strftime('%m-%d-%y')}')

query  = "EXEC sp_AppointmentReportByDay @Date=?"

cursor.execute(query, date)
appointments = cursor.fetchall()

while len(appointments) < 1:
    date = increment_date(date)
    cursor.execute(query, date)
    appointments = cursor.fetchall()

book.add_header(date)
write_appointments(appointments)


book.format_all()

book.save_as(f'Appointments{date.strftime('%m-%d-%y')}.xlsx')
os.startfile(f'Appointments{date.strftime('%m-%d-%y')}.xlsx')