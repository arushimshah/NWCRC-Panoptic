import os
from datetime import datetime, timedelta

import pyodbc

from ConnectionLoader import ConnectionLoader
from ExcelBook4 import ExcelBook4


class LeadSourceData:
    def __init__(self, source_name, indications):
        self.source_name = source_name
        self.indications = indications
        self.total_leads = 0
        self.total_appointments = 0
        self.total_screens = 0
        self.total_randos = 0

    def __eq__(self, __value):
        if isinstance(__value, LeadSourceData):
            return self.source_name == __value.source_name
        return False

    def __hash__(self):
        return self.source_name.__hash__()


class Indication:
    def __init__(self, indication_name):
        self.indication_name = indication_name
        self.lead_count = None
        self.appointment_count = None
        self.screen_count = None
        self.rando_count = None


def fill_results(raw_data):
    results = {}
    grand_total_leads = 0
    grand_total_appointments = 0
    grand_total_screens = 0
    grand_total_randos = 0

    for row in raw_data:
        indication = Indication(row[1])
        indication.lead_count = row[2]
        indication.appointment_count = row[3]
        indication.screen_count = row[4]
        indication.rando_count = row[5]

        source = LeadSourceData(row[0], indication)

        if source not in results:
            results[source] = [indication]
        else:
            results[source].append(indication)

    for source in results:
        for indication in results[source]:
            source.total_leads += indication.lead_count if indication.lead_count else 0
            source.total_appointments += indication.appointment_count if indication.appointment_count else 0
            source.total_screens += indication.screen_count if indication.screen_count else 0
            source.total_randos += indication.rando_count if indication.rando_count else 0

            grand_total_leads += indication.lead_count if indication.lead_count else 0
            grand_total_appointments += indication.appointment_count if indication.appointment_count else 0
            grand_total_screens += indication.screen_count if indication.screen_count else 0
            grand_total_randos += indication.rando_count if indication.rando_count else 0

    return results, [grand_total_leads, grand_total_appointments, grand_total_screens, grand_total_randos]


# Prompt for custom week range
while True:
    try:
        start_input = input("Enter start date (MM/DD/YYYY): ")
        end_input = input("Enter end date (MM/DD/YYYY): ")
        week_start = datetime.strptime(start_input, "%m/%d/%Y")
        week_end = datetime.strptime(end_input, "%m/%d/%Y")
        break
    except ValueError:
        print("Invalid format. Please enter dates in MM/DD/YYYY format.")

# Load data from SQL Server
conn = ConnectionLoader()
connection = pyodbc.connect(conn.get_connection_string())
cursor = connection.cursor()
query = "EXEC sp_GetRecruitmentCountsForWeek @WeekStart=?, @WeekEnd=?"

# Get previous week
prev_week_start = week_start - timedelta(days=7)
prev_week_end = week_end - timedelta(days=7)
cursor.execute(query, prev_week_start, prev_week_end)
previous_week_data, previous_totals = fill_results(cursor.fetchall())

# Get current week
cursor.execute(query, week_start, week_end)
data, grand_totals = fill_results(cursor.fetchall())

book = ExcelBook4()
book.add_week_header(week_start, week_end)

totals_rows = []
for source in data:
    top_row = book.add_source_header(source.source_name)
    for ind in data[source]:
        if source.source_name == 'TrialPartners':
            book.add_indication(ind, True)
        else:
            book.add_indication(ind, False)

    if source in previous_week_data:
        prev_source = list(previous_week_data.keys())[list(previous_week_data.keys()).index(source)]
        diff = [
            source.total_leads - prev_source.total_leads,
            source.total_appointments - prev_source.total_appointments,
            source.total_screens - prev_source.total_screens,
            source.total_randos - prev_source.total_randos
        ]
    else:
        diff = [source.total_leads, source.total_appointments, source.total_screens, source.total_randos]

    totals_rows.append(book.add_totals(top_row))
    book.add_comparison(diff)
    book.add_empty()
    book.add_spacer()
    book.add_empty()

total_diffs = [
    grand_totals[0] - previous_totals[0],
    grand_totals[1] - previous_totals[1],
    grand_totals[2] - previous_totals[2],
    grand_totals[3] - previous_totals[3]
]

book.add_grand_totals(totals_rows, total_diffs)
book.format_all()

file_name = f'WeeklyRecruitmentReport{datetime.strftime(week_start, "%m%d%y")}-{datetime.strftime(week_end, "%m%d%y")}.xlsx'
book.save_as(file_name)
os.startfile(file_name)
