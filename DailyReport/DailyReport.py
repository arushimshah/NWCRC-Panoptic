import os
from datetime import timedelta, datetime

from GetNewPatientApptCount import get_prescreen_count
from GetNewPatientTransportAppts import *


def is_date_monday(date):
    return date.weekday() == 0

def is_date_tuesday(date):
    return date.weekday() == 1

def is_date_wednesday(date):
    return date.weekday() == 2

def is_date_thursday(date):
    return date.weekday() == 3

def is_date_friday(date):
    return date.weekday() == 4

def next_weekday(date):
    next_d = date + timedelta(days=1)
    while next_d.weekday() >= 5:  # 5=Saturday, 6=Sunday
        next_d += timedelta(days=1)
    return next_d

def get_transport_walking(start_date, max_weeks=2):
    """Starting from start_date, walk forward weekday by weekday until a day
    with transport patients is found. Returns a list of transport results for
    every day checked — all empty days plus the first non-empty day (or all
    empty if cap is reached). Always uses the ResourceID-filtered stored proc."""
    date = start_date
    results = []
    for _ in range(max_weeks * 5):
        transport = get_transportation_for(date)
        results.append(transport)
        if len(transport) > 1:
            return results
        date = next_weekday(date)
    return results

runtime = datetime.now()
report = ""

if is_date_thursday(runtime):
    friday = next_weekday(runtime)
    monday = next_weekday(friday)
    target_dates = [runtime, friday, monday]
elif is_date_friday(runtime):
    monday = next_weekday(runtime)
    target_dates = [runtime, monday]
elif is_date_monday(runtime) or is_date_tuesday(runtime) or is_date_wednesday(runtime):
    target_dates = [runtime, next_weekday(runtime)]
else:
    report = f"No report needed today ({runtime.strftime('%A')}).\n"
    with open('daily_report.txt', 'w') as file:
        file.write(report)
    os.startfile('daily_report.txt')
    exit()

report += f"***** Report for {target_dates[0].strftime('%A %m/%d')} *****\n\n"
report += get_prescreen_count(target_dates[0])
report += '\n\n'

for i, date in enumerate(target_dates):
    if is_date_friday(date):
        transport = get_friday_transport(date)
    else:
        transport = get_transportation_for(date)
    if len(transport) <= 1:
        report += transport[0] + '\n'
        report += '\t(none)\n'
        if i > 0:
            # Expected day is empty — walk forward showing each day until patients found
            walked = get_transport_walking(next_weekday(date))
            if walked:
                report += '\nSearching for next available transportation...\n'
                for j, next_transport in enumerate(walked):
                    is_last = (j == len(walked) - 1)
                    report += '\n'
                    if is_last and len(next_transport) > 1:
                        # Found a day with patients — use special header
                        day_header = next_transport[0].replace('Transportation for ', 'Next screen transportation appointments found on ')
                        report += day_header + '\n'
                        for patient in next_transport[1:]:
                            report += patient + '\n'
                    else:
                        if len(next_transport) <= 1:
                            report += next_transport[0] + '\n'
                            report += '\t(none)\n'
                        else:
                            for patient in next_transport:
                                report += patient + '\n'
    else:
        for patient in transport:
            report += patient + '\n'
    report += '\n'

with open('daily_report.txt', 'w') as file:
    file.write(report)

os.startfile('daily_report.txt')
