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
        return self.source_name.__hash__() if self.source_name else 0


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
            source.total_leads += indication.lead_count or 0
            source.total_appointments += indication.appointment_count or 0
            source.total_screens += indication.screen_count or 0
            source.total_randos += indication.rando_count or 0

            grand_total_leads += indication.lead_count or 0
            grand_total_appointments += indication.appointment_count or 0
            grand_total_screens += indication.screen_count or 0
            grand_total_randos += indication.rando_count or 0

    return results, [grand_total_leads, grand_total_appointments, grand_total_screens, grand_total_randos]


conn = ConnectionLoader()
connection = pyodbc.connect(conn.get_connection_string())
cursor = connection.cursor()
query = "EXEC sp_GetRecruitmentCountsForWeek @WeekStart=?, @WeekEnd=?"

week = datetime.today() - timedelta(weeks=2)
week_start = week - timedelta(days=week.weekday())
week_end = week_start + timedelta(days=6)
cursor.execute(query, week_start, week_end)
previous_week_data, previous_totals = fill_results(cursor.fetchall())

week_start = week_start + timedelta(days=7)
week_end = week_end + timedelta(days=7)
cursor.execute(query, week_start, week_end)
data, grand_totals = fill_results(cursor.fetchall())

facebook_spend = {}
for source in data:
    if source.source_name and "facebook" in source.source_name.lower():
        for ind in data[source]:
            prompt = f"Enter $ spent (*{source.source_name} – {ind.indication_name}*): $"
            while True:
                try:
                    amount = float(input(prompt))
                    facebook_spend[(source.source_name, ind.indication_name)] = amount
                    break
                except ValueError:
                    print("Invalid number. Please enter a valid amount.")

while True:
    try:
        prev_fb_total = float(input("Enter total $ spent on Facebook last week: $"))
        break
    except ValueError:
        print("Invalid input. Please enter a valid amount.")

this_week_fb_total = sum(facebook_spend.values())
change_in_fb_spend = this_week_fb_total - prev_fb_total

trialpartners_days_run = {}
for source in data:
    if source.source_name and "trialpartners" in source.source_name.lower():
        for ind in data[source]:
            prompt = f"Enter # of days run for (*{source.source_name} – {ind.indication_name}*): "
            while True:
                try:
                    days = int(input(prompt))
                    trialpartners_days_run[(source.source_name, ind.indication_name)] = days
                    break
                except ValueError:
                    print("Invalid number. Please enter a valid integer.")

book = ExcelBook4()
book.add_week_header(week_start, week_end)

totals_rows = []
for source in data:
    top_row = book.add_source_header(source.source_name or "Unknown")

    is_facebook = source.source_name and "facebook" in source.source_name.lower()
    is_trialpartners = source.source_name and "trialpartners" in source.source_name.lower()

    for ind in data[source]:
        key = (source.source_name, ind.indication_name)
        fb_spent = facebook_spend.get(key)
        days_run = trialpartners_days_run.get(key)
        include_price = is_trialpartners

        book.add_indication(ind, include_price, fb_spent=fb_spent, days_run=days_run)

    previous_week_source = next((s for s in previous_week_data if s == source), None)

    if previous_week_source:
        diff = [
            source.total_leads - previous_week_source.total_leads,
            source.total_appointments - previous_week_source.total_appointments,
            source.total_screens - previous_week_source.total_screens,
            source.total_randos - previous_week_source.total_randos
        ]
    else:
        diff = [
            source.total_leads,
            source.total_appointments,
            source.total_screens,
            source.total_randos
        ]

    totals_rows.append(book.add_totals(top_row))

    if is_facebook:
        book.add_comparison(diff, change_in_spend=change_in_fb_spend)
    else:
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
