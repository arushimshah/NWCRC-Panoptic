import os
from datetime import datetime, timedelta
from pathlib import Path

import pyodbc

from ConnectionLoader import ConnectionLoader
from ExcelBook import ExcelBook


conn = ConnectionLoader()
connection = pyodbc.connect(conn.get_connection_string())
cursor = connection.cursor()
query  = "EXEC sp_AppointmentReportByDay @Date=?"


def is_date_friday(date):
    return date.weekday() == 4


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

    try:
        if src_file.is_file():
            new_path = destination / filename
            src_file.rename(new_path)
    except PermissionError:
        print("Someone has the file open")


def next_appointments(day):
    cursor.execute(query, day)
    apts = cursor.fetchall()

    while len(apts) < 1:
        day = increment_date(day)
        cursor.execute(query, day)
        apts = cursor.fetchall()

    return apts, day


password = ""
while password != "0404":
    password = input("Enter password: ")

date = datetime.now()
archive_previous_file(f'Appointments{date.strftime('%m-%d-%y')}.xlsx')
date = increment_date(date)

book = ExcelBook()

appointments, date = next_appointments(date)

book.name_sheet(f'{date.strftime('%A %m-%d-%y')}')
book.add_header(date)
write_appointments(appointments)
book.format_all()

if is_date_friday(date):
    date = increment_date(date)
    appointments, date = next_appointments(date)

    book.new_sheet(f'{date.strftime('%A %m-%d-%y')}')
    book.add_header(date)
    write_appointments(appointments)
    book.format_all()

try:
    book.save_as(f'Appointments{date.strftime('%m-%d-%y')}.xlsx')
    os.startfile(f'Appointments{date.strftime('%m-%d-%y')}.xlsx')
except PermissionError:
    print("Someone has the file open, new one not generated")
