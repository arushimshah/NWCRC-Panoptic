import os
from datetime import datetime, timedelta

import pyodbc

from ConnectionLoader import ConnectionLoader
from ExcelBook4 import ExcelBook4


conn = ConnectionLoader()
connection = pyodbc.connect(conn.get_connection_string())
cursor = connection.cursor()

book = ExcelBook4()


class LeadSourceData:
    def __init__(self, source_name, indications):
        self.source_name = source_name
        self.indications = indications


class Indication:
    def __init__(self, indication_name):
        self.indication_name = indication_name
        self.lead_count = None
        self.appointment_count = None
        self.screen_count = None
        self.rando_count = None

    def add_lead_count(self, lead_count):
        self.lead_count = lead_count

    def add_appointment_count(self, appointment_count):
        self.appointment_count = appointment_count

    def add_screen_count(self, screen_count):
        self.screen_count = screen_count

    def add_rando_count(self, rando_count):
        self.rando_count = rando_count


sources = []
cursor.execute("SELECT * FROM dbo.LeadSource WHERE LeadSourceId NOT IN (1, 3, 4, 5, 8, 14, 23)")
for row in cursor.fetchall():
    sources.append(row[1])

book.add_week_header()

cursor.execute("SELECT * FROM rpt_LastWeeksLeadCounts ORDER BY LeadSourceName, IndicationName")
database_results = cursor.fetchall()

data = {}
found_sources = []
name = database_results[0][0]
ind_maps = {}
for row in database_results:
    if name != row[0]:
        if name is None:
            name = 'None'
        data[name] = ind_maps
        found_sources.append(name)
        name = row[0]
        ind_maps = {}

    ind = Indication(row[1])
    ind.add_lead_count(row[2])
    ind_maps[ind.indication_name] = ind

data[name] = ind_maps
found_sources.append(name)

cursor.execute("SELECT * FROM rpt_LastWeeksAppointmentCounts ORDER BY LeadSourceName, IndicationName")
database_results = cursor.fetchall()

for row in database_results:
    found = False
    source = row[0]
    if source is None:
        source = 'None'
    if data.keys().__contains__(source):
        for ind in data[source]:
            if ind == row[1]:
                data[source][ind].add_appointment_count(row[2])
                found = True
    if not found:
        if not data.keys().__contains__(source):
            data[source] = {}
            found_sources.append(source)
        data[source][row[1]] = Indication(row[1])
        data[source][row[1]].add_appointment_count(row[2])

cursor.execute("SELECT * FROM rpt_LastWeeksScreenCounts ORDER BY LeadSourceName, IndicationName")
database_results = cursor.fetchall()

for row in database_results:
    found = False
    source = row[0]
    if source is None:
        source = 'None'
    if data.keys().__contains__(source):
        for ind in data[source]:
            if ind == row[1]:
                data[source][ind].add_screen_count(row[2])
                found = True
    if not found:
        if not data.keys().__contains__(source):
            data[source] = {}
            found_sources.append(source)
        data[source][row[1]] = Indication(row[1])
        data[source][row[1]].add_screen_count(row[2])

cursor.execute("SELECT * FROM rpt_LastWeeksRandoCounts ORDER BY LeadSourceName, IndicationName")
database_results = cursor.fetchall()

for row in database_results:
    found = False
    source = row[0]
    if source is None:
        source = 'None'
    if data.keys().__contains__(source):
        for ind in data[source]:
            if ind == row[1]:
                data[source][ind].add_rando_count(row[2])
                found = True
    if not found:
        if not data.keys().__contains__(source):
            data[source] = {}
            found_sources.append(source)
        data[source][row[1]] = Indication(row[1])
        data[source][row[1]].add_rando_count(row[2])

totals_rows = []
for d in data:
    top_row = book.add_source_header(d)
    for ind in data[d]:
        if d == 'TrialPartners':
            book.add_indication(data[d][ind], True)
        else:
            book.add_indication(data[d][ind], False)

    totals_rows.append(book.add_totals(top_row))
    book.add_empty()
    book.add_spacer()
    book.add_empty()

for source in sources:
    if source not in found_sources:
        top_row = book.add_source_header(source)
        totals_rows.append(top_row)
        book.add_empty()
        book.add_empty()
        book.add_spacer()
        book.add_empty()

book.add_grand_totals(totals_rows)
book.format_all()

today = datetime.now()
week_start = (today - timedelta(days=today.weekday())) - timedelta(days=7)
week_end = week_start + timedelta(days=6)

file_name = f'WeeklyRecruitmentReport{datetime.strftime(week_start, '%m%d%y')}-{datetime.strftime(week_end, '%m%d%y')}.xlsx'

book.save_as(file_name)
os.startfile(file_name)