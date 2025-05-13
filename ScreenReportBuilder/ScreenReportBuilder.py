import os
import re
from datetime import datetime

import openpyxl
import pyodbc
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table

from ConnectionLoader import ConnectionLoader


conn = ConnectionLoader()
connection = pyodbc.connect(conn.get_connection_string())
cursor = connection.cursor()


class Patient:
    def __init__(self, patient_id, name, protocol, screen_date, study_status, comment):
        self.patient_id = patient_id
        self.name = name
        self.protocol = protocol
        self.screen_date = screen_date
        self.study_status = study_status
        self.comment = comment
        self.indication = None

    def set_indication(self, indication):
        self.indication = indication


class Indication:
    def __init__(self, name, source, received_date, specific, bucket):
        self.name = name
        self.source = source
        self.received_date = received_date
        self.specific = specific
        self.bucket = bucket

    def parse_specific(self):
        if self.specific is None:
            self.specific = ''
            return

        if self.specific.startswith('TrialPartners - '):
            self.specific = self.specific.replace('TrialPartners - ', '')
        elif self.specific.startswith('Autocruitment - '):
            self.specific = self.specific.replace('Autocruitment - ', '')
        elif self.specific.startswith('StudyTeam - '):
            self.specific = self.specific.replace('StudyTeam - ', '')
        elif self.specific.startswith('Facebook - '):
            self.specific = self.specific.replace('Facebook - ', '')
        elif self.specific.startswith('Splash - '):
            self.specific = self.specific.replace('Splash - ', '')
        elif self.specific.startswith('IQVIA - '):
            self.specific = self.specific.replace('IQVIA - ', '')
        elif self.specific.startswith('Subjectwell - '):
            self.specific = self.specific.replace('Subjectwell - ', '')
        elif self.specific.startswith('Clinlife - '):
            self.specific = self.specific.replace('Clinlife - ', '')
        elif self.specific.startswith('Acurian - '):
            self.specific = self.specific.replace('Acurian - ', '')
        elif self.specific.startswith('C6 - '):
            self.specific = self.specific.replace('C6 - ', '')
        elif self.specific.startswith('Citeline - '):
            self.specific = self.specific.replace('Citeline - ', '')
        elif self.specific.startswith('Landing Page - '):
            self.specific = self.specific.replace('Landing Page - ', '')
        elif self.specific.startswith('SiteRX - '):
            self.specific = self.specific.replace('SiteRX - ', '')
        else:
            self.specific = ''


get_screens_query = "SELECT PatientStudy.PatientId, FirstName + ' ' + LastName AS Name, ProtocolNumber, ScreenDate, ItemValue, LabComment FROM PatientStudy INNER JOIN Patient ON PatientStudy.PatientId = Patient.PatientId INNER JOIN Protocol ON PatientStudy.ProtocolId = Protocol.ProtocolId INNER JOIN ApplicationList ON PatientStudy.StudyStatusId = ApplicationList.ApplicationListId WHERE CAST(ScreenDate AS DATE) >= CAST('{}' AS DATE) AND CAST(ScreenDate AS DATE) <= CAST('{}' AS DATE) AND Rollover = 0 ORDER BY ScreenDate"
get_indications_query = "SELECT IndicationName, LeadSourceName, CAST(ReceivedDate AS DATE) AS ReceivedDate, ItemValue, IsCentral, IsLocal, IsDatabase FROM PatientIndication LEFT JOIN IndicationAdapter ON PatientIndication.IndicationId = IndicationAdapter.PM360IndicationId LEFT JOIN Indication ON IndicationAdapter.IndicationId = Indication.IndicationID LEFT JOIN LeadSourceAdapter ON PatientIndication.ReferralSourceId = LeadSourceAdapter.ReferralSourceId LEFT JOIN LeadSource on LeadSourceAdapter.LeadSourceId = LeadSource.LeadSourceId LEFT JOIN ApplicationList ON PatientIndication.ReferralSourceId = ApplicationList.ApplicationListId WHERE PatientId = {} AND PatientIndication.RowStatus = 'A' ORDER BY ReceivedDate DESC"

workbook = openpyxl.Workbook()
sheet = workbook.active


def get_time_period():
    pattern = re.compile("\\d{1,2}/\\d{1,2}/\\d{2,4}")
    start = ''
    end = ''
    while not pattern.match(start) and not pattern.match(end):
        start = input("Enter start date (format: MM/DD/YYYY): ")
        if start == 'test':
            start = '1/1/2024'
            end = datetime.now().strftime('%m/%d/%Y')
            return start, end
        end = input("Enter end date (format: MM/DD/YYYY): ")
        if pattern.match(start) and end == 'today':
            end = datetime.now().strftime('%m/%d/%Y')
        print()

    return start, end


def get_screened_patients(start, end):
    query = get_screens_query.format(start, end)
    cursor.execute(query)

    patients = []
    for row in cursor.fetchall():
        patients.append(Patient(row[0], row[1], row[2], row[3], row[4], row[5]))

    return patients


def get_indications_for_patient(patient_id):
    query = get_indications_query.format(patient_id)
    cursor.execute(query)

    inds = []
    for row in cursor.fetchall():
        bucket = ''
        if row[4] == 1:
            bucket = 'Central'
        elif row[5] == 1:
            bucket = 'Local'
        elif row[6] == 1:
            bucket = 'Database'

        inds.append(Indication(row[0], row[1], row[2], row[3], bucket))

    return inds


def add_header(data):
    sheet.append(data)
    for cell in sheet['1']:
        cell.font = Font(size=13, bold=True)


def format_data():
    sheet.column_dimensions['A'].width = 30
    sheet.column_dimensions['B'].width = 15
    sheet.column_dimensions['C'].width = 16
    sheet.column_dimensions['D'].width = 18
    sheet.column_dimensions['E'].width = 35
    sheet.column_dimensions['F'].width = 15
    sheet.column_dimensions['G'].width = 26
    sheet.column_dimensions['H'].width = 11
    sheet.column_dimensions['I'].width = 12
    sheet.column_dimensions['J'].width = 230

    for cell in sheet['C']:
        cell.number_format = 'YYYY/MM/DD'
    for cell in sheet['f']:
        cell.number_format = 'YYYY/MM/DD'

    table = Table(displayName="Data", ref="A1:" + get_column_letter(sheet.max_column) + str(sheet.max_row))
    sheet.add_table(table)


def new_count_sheet(name):
    workbook.create_sheet(f'Counts By {name}')
    s = workbook[f'Counts By {name}']

    return s


def write_data(var, length):
    add_header([var, 'Count'])
    sheet.append([f'=_xlfn.UNIQUE(_xlfn.FILTER(Data[{var}], Data[{var}]<>""))'])
    for i in range(2, length):
        sheet[f'B{i}'] = f'=COUNTIF(Data[{var}],A{i})'
        sheet[f'C{i}'] = f'=B{i}/B{length}'
        sheet[f'c{i}'].number_format = '0.0%'

    sheet.append(['Total', f'=SUM(B2:B{length - 1})'])
    for cell in sheet[f'{length}']:
        cell.font = Font(bold=True)


start_date, end_date = get_time_period()
screened_patients = get_screened_patients(start_date, end_date)

unique_sources = set()
unique_protocols = set()
unique_indications = set()
complete_screens = []
for patient in screened_patients:
    indications = get_indications_for_patient(patient.patient_id)

    for ind in indications:
        if datetime.strptime(ind.received_date, '%Y-%m-%d') <= patient.screen_date:
            ind.parse_specific()
            patient.set_indication(ind)
            break

    if patient.indication is not None:
        complete_screens.append([patient.name, patient.indication.received_date, patient.indication.source,
                                 patient.indication.specific, patient.protocol, patient.screen_date,
                                 patient.indication.name, patient.indication.bucket, patient.study_status, patient.comment])
        unique_sources.add(patient.indication.source)
        unique_indications.add(patient.indication.name)
    else:
        complete_screens.append([patient.name, None, None, None, patient.protocol, patient.screen_date, None, None,
                                 patient.study_status, patient.comment])

    unique_protocols.add(patient.protocol)

sheet.title = 'Data'
add_header(['Patient Name', 'Date Added', 'Lead Source', 'Specific', 'Protocol', 'Screen Date', 'Indication', 'Bucket', 'Status', 'Comment'])
for row in complete_screens:
    sheet.append(row)
format_data()

var_name = 'Indication'
sheet = new_count_sheet(var_name)
write_data(var_name, len(unique_indications) + 2)
sheet.column_dimensions['A'].width = 30

var_name = 'Lead Source'
sheet = new_count_sheet(var_name)
write_data(var_name, len(unique_sources) + 1)
sheet.column_dimensions['A'].width = 15

var_name = 'Protocol'
sheet = new_count_sheet(var_name)
write_data(var_name, len(unique_protocols) + 2)
sheet.column_dimensions['A'].width = 38

var_name = 'Bucket'
sheet = new_count_sheet(var_name)
write_data(var_name, 5)
sheet.column_dimensions['A'].width = 10

workbook.save('Screen Data.xlsx')
os.startfile('Screen Data.xlsx')