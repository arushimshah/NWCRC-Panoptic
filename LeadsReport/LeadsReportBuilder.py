import os
import re
from datetime import datetime, timedelta

import openpyxl
import pyodbc
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.formula import ArrayFormula
from openpyxl.worksheet.table import Table

from ConnectionLoader import ConnectionLoader

conn = ConnectionLoader()
connection = pyodbc.connect(conn.get_connection_string())
cursor = connection.cursor()


class Lead:
    def __init__(self, patient_id, name, phone, received_date, indication, source, long_source, central, local, database):
        self.patient_id = patient_id
        self.name = name
        self.phone = phone
        self.received_date = received_date
        self.indication = indication
        self.source = source
        self.long_source = long_source
        self.central = central
        self.local = local
        self.database = database
        self.outcome = None

    def __str__(self):
        return f'{self.name} - {self.received_date}'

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

    def bucket(self):
        if self.central == 1:
            return "Central"
        elif self.local == 1:
            return "Local"
        elif self.database == 1:
            return "Database"

        return ''

    def add_outcome(self, outcome):
        self.outcome = outcome


def get_action_log(patient_id, referral_date):
    date = datetime.strftime(referral_date, "%Y-%m-%d")
    log_query = "EXEC sp_ActionLogForPatient @StartDate='{}', @Patient={}"
    log_query = log_query.format(date, str(patient_id))

    cursor.execute(log_query)
    return cursor.fetchall()


# noinspection DuplicatedCode
def get_time_period():
    pattern = re.compile("\\d{1,2}/\\d{1,2}/\\d{2,4}")
    start = ''
    end = ''
    while not pattern.match(start) and not pattern.match(end):
        start = input("Enter start date (format: MM/DD/YYYY): ")
        if start == 'test':
            start = '1/1/2025'
            end = datetime.now().strftime('%m/%d/%Y')
            return start, end
        end = input("Enter end date (format: MM/DD/YYYY): ")
        if pattern.match(start) and end == 'today':
            end = datetime.now().strftime('%m/%d/%Y')
        print()

    return start, end


def add_header(data):
    sheet.append(data)
    for cell in sheet['1']:
        cell.font = Font(size=13, bold=True)


# noinspection DuplicatedCode
def new_count_sheet(name):
    workbook.create_sheet(f'Counts By {name}')
    s = workbook[f'Counts By {name}']

    return s


# noinspection DuplicatedCode
def write_calculations(var, length):
    add_header([var, 'Count'])
    sheet.append([f'=_xlfn.UNIQUE(_xlfn.FILTER(Data[{var}], Data[{var}]<>""))'])
    for i in range(2, length):
        sheet[f'B{i}'] = f'=COUNTIF(Data[{var}],A{i})'
        sheet[f'C{i}'] = f'=B{i}/B{length}'
        sheet[f'c{i}'].number_format = '0.0%'

    sheet.append(['Total', f'=SUM(B2:B{length - 1})'])
    for cell in sheet[f'{length}']:
        cell.font = Font(bold=True)


def write_combined_calculations(var1, var2, length):
    add_header([f'{var1} & {var2}', 'Count'])
    sheet.append([f'=_xlfn.SORT(_xlfn.UNIQUE(Data[{var1}]&" - "&Data[{var2}]))'])
    for i in range(2, length):
        formula = f'=SUMPRODUCT(IF(CONCATENATE(Data[{var1}]," - ",Data[{var2}])=A{i},1,0))'
        sheet[f'B{i}'].value = ArrayFormula(ref=f'B{i}', text=formula)
        sheet[f'C{i}'] = f'=B{i}/B{length}'
        sheet[f'c{i}'].number_format = '0.0%'

    sheet.append(['Total', f'=SUM(B2:B{length - 1})'])
    for cell in sheet[f'{length}']:
        cell.font = Font(bold=True)


start_date, end_date = get_time_period()
query = "EXEC sp_LeadsForDateRange @StartDate='{}', @EndDate='{}'".format(start_date, end_date)
cursor.execute(query)
raw_leads = cursor.fetchall()

unique_indications = set()
unique_sources = set()
unique_outcomes = set()
unique_src_and_out = set()
unique_ind_and_src = set()
unique_ind_and_out = set()
leads = []
for row in raw_leads:
    lead = Lead(row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9])
    leads.append(lead)

    log = get_action_log(lead.patient_id, lead.received_date)

    has_final = False
    has_future = False
    has_dnc = False
    has_cancel = False
    has_eval = False
    has_eval_no_show = False
    has_upcoming_screen = False

    if len(log) == 0 and datetime.strftime(lead.received_date, '%m/%d/%Y') != datetime.now().strftime('%m/%d/%Y'):
        lead.add_outcome('Lead Lost')
    if len(log) == 0 and datetime.strftime(lead.received_date, '%m/%d/%Y') == datetime.now().strftime('%m/%d/%Y'):
        lead.add_outcome('Contacting')

    for item in log:
        if item[1] == 'Randomization':
            lead.add_outcome('Randomization')
            break

        if item[1] == 'Screen' and item[2] == 'Screen Fail':
            lead.add_outcome('Screen Fail')
            break

        if item[1] == 'Screen':
            lead.add_outcome('Screen')
            break

        if item[2] == 'PS Fail':
            lead.add_outcome('PS Fail')
            break

        if item[2] == 'Pre-Screen':
            lead.add_outcome('Pre-Screen')
            break

        if item[2] in ('X3', 'Final'):
            has_final = True
        if item[2] == 'Do Not Contact':
            has_dnc = True
        if item[2] in ('Future Studies', 'Call Back'):
            has_future = True
        if item[2] == 'Cancel':
            has_cancel = True
        if item[2] == 'Seen - Screen':
            has_eval = True
        if item[2] == 'No Show - Screen':
            has_eval_no_show = True
        if item[2] == 'Future - Screen':
            has_upcoming_screen = True

    if lead.outcome is None:
        if has_final:
            lead.add_outcome('Final')
        if has_eval_no_show:
            lead.add_outcome('No Show')
        if has_eval:
            lead.add_outcome('PS Fail')
        if has_future:
            lead.add_outcome('Future Follow up')
        if has_cancel:
            lead.add_outcome('Cancel')
        if has_upcoming_screen:
            lead.add_outcome('Future Screen')
        if has_dnc:
            lead.add_outcome('Do Not Contact')
        if len(log) > 0 and (log[0][2] in ('X1', 'X2') and datetime.strftime(log[0][0], '%m/%d/%Y') == datetime.now().strftime('%m/%d/%Y')):
            lead.add_outcome('Contacting')
        if len(log) > 0 and (log[0][2] in ('X1', 'X2') and datetime.strftime(log[0][0], '%m/%d/%Y') == (datetime.now() + timedelta(days=-1)).strftime('%m/%d/%Y')):
            lead.add_outcome('Contacting')
        if len(log) > 0 and log[0][2] is None:
            lead.add_outcome('Contacting')

    if lead.outcome is None:
        lead.add_outcome('Lead Lost')

    unique_indications.add(lead.indication)
    unique_sources.add(lead.source)
    unique_outcomes.add(lead.outcome)
    unique_src_and_out.add((lead.source, lead.outcome))
    unique_ind_and_src.add((lead.indication, lead.source))
    unique_ind_and_out.add((lead.indication, lead.outcome))

workbook = openpyxl.Workbook()
sheet = workbook.active
sheet.title = 'Data'

sheet.append(('Patient Name', 'Phone Number', 'Lead Date', 'Indication', 'Lead Source', 'Specific Source', 'Bucket', 'Outcome'))
previous_lead = Lead(-1, 'Null/Fake Lead', None, datetime.now() - timedelta(days=-99999), None, None, None, None, None, None)
for lead in leads:
    if lead.name != previous_lead.name and lead.received_date != previous_lead.received_date:
        sheet.append([lead.name, lead.phone, lead.received_date, lead.indication, lead.source, lead.specific(), lead.bucket(), lead.outcome])
    previous_lead = lead

sheet.column_dimensions['A'].width = 35
sheet.column_dimensions['B'].width = 17
sheet.column_dimensions['C'].width = 13
sheet.column_dimensions['D'].width = 30
sheet.column_dimensions['E'].width = 15
sheet.column_dimensions['F'].width = 18
sheet.column_dimensions['G'].width = 10
sheet.column_dimensions['H'].width = 15

for cell in sheet['C']:
    cell.number_format = 'YYYY/MM/DD'

for cell in sheet['1']:
    cell.font = Font(size=12, bold=True)

table = Table(displayName="Data", ref="A1:" + get_column_letter(sheet.max_column) + str(sheet.max_row))
sheet.add_table(table)

var_name = 'Indication'
sheet = new_count_sheet(var_name)
write_calculations(var_name, len(unique_indications) + 2)
sheet.column_dimensions['A'].width = 30

var_name = 'Lead Source'
sheet = new_count_sheet(var_name)
write_calculations(var_name, len(unique_sources) + 1)
sheet.column_dimensions['A'].width = 15

var_name = 'Outcome'
sheet = new_count_sheet(var_name)
write_calculations(var_name, len(unique_outcomes) + 2)
sheet.column_dimensions['A'].width = 15

var_name = 'Source & Outcome'
sheet = new_count_sheet(var_name)
write_combined_calculations('Lead Source', 'Outcome', len(unique_src_and_out) + 2)
sheet.column_dimensions['A'].width = 32

var_name = 'Indication & Source'
sheet = new_count_sheet(var_name)
write_combined_calculations('Indication', 'Lead Source', len(unique_ind_and_src) + 2)
sheet.column_dimensions['A'].width = 40

var_name = 'Indication & Outcome'
sheet = new_count_sheet(var_name)
write_combined_calculations('Indication', 'Outcome', len(unique_ind_and_out) + 2)
sheet.column_dimensions['A'].width = 40

workbook.save('Lead Data.xlsx')
os.startfile('Lead Data.xlsx')