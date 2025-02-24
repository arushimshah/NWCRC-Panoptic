import csv
import logging
import re
from datetime import datetime
from pathlib import Path

import pyodbc

logger = logging.getLogger(__name__)

# Files
upload_file_name = 'upload_me.csv'
log_file = f'./log/{datetime.now().strftime('%Y%m%d-%H%M%S')}log.log'

# DBs
pm360_connection_string = "Driver={SQL Server};Server=NWCRC-SQL;Database=PM360Db;UID=PM360User;PWD=ilove1980#"
transfer_connection_string = "Driver={SQL Server};Server=NWCRC-SQL;Database=ContactTransfer;UID=PM360User;PWD=ilove1980#"

# DTO
class Patient:
    def __init__(self, patient_id, phone_number, first_name, last_name, coordinator, upload_flag):
        self.patient_id = patient_id
        self.phone_number = phone_number
        self.first_name = first_name
        self.last_name = last_name
        self.coordinator = coordinator
        self.upload_flag = upload_flag

    def is_to_upload(self):
        return self.upload_flag

    def __str__(self):
        return f'{self.patient_id}: {self.first_name} {self.last_name} - {self.phone_number} - {self.upload_flag}'


# Helper methods
def archive_previous_upload_file(runtime):
    new_file_name = f'{runtime.strftime('%Y%m%d-%H%M%S')}{upload_file_name}'
    destination = Path('./archive/')
    src_file = Path(upload_file_name)

    try:
        if src_file.is_file():
            new_path = destination / new_file_name
            src_file.rename(new_path)
            logger.info(f'Archived old upload file as {new_file_name}')
        else:
            logger.warning(f'Unable to archive old file, data from run at {runtime} possibly lost')
    except WindowsError:
        logger.info('Not overriding archived file. Assuming last upload was empty')

def get_true_name(first_name, last_name):
    match = re.search('[(\'\"][a-zA-Z]+[\"\')]', first_name)
    if match:
        first_name = first_name[:len(match.group(0))-2].strip()
        last_name = f'{match.group(0)} {last_name}'

    return first_name, last_name

def create_patient_from_pm360_record(record):
    patient_id = record[0]
    first_name = record[1].strip()

    if record[2] is None or record[2] == '':
        last_name = ''
    else:
        last_name = record[2].strip()

    first_name, last_name = get_true_name(first_name, last_name)

    if record[3] is None or record[3] == '':
        phone_number = ''
        upload_flag = False
    else:
        phone_number = record[3].strip().replace('-', '')
        upload_flag = True

    coordinator = 'New Patient'

    return Patient(patient_id, phone_number, first_name, last_name, coordinator, upload_flag)

def format_ids(not_uploaded):
    all_ids = []
    for entry in not_uploaded:
        all_ids.append(entry[0])

    return tuple(all_ids)

def try_fix_records(records):
    fixed = []
    for r in records:
        if r[3] is not None and r[3] != '':
            fixed.append(create_patient_from_pm360_record(r))

    return fixed


def main():
    logging.basicConfig(filename=log_file, level=logging.INFO)
    logger.info('Start up')

    pm360_connection = pyodbc.connect(pm360_connection_string)
    pm360_cursor = pm360_connection.cursor()
    transfer_connection = pyodbc.connect(transfer_connection_string)
    transfer_cursor = transfer_connection.cursor()
    logger.info('Connected to DBs')

    transfer_cursor.execute("SELECT MAX(ChangedDate) FROM ComparisonLog")
    last_execution_time = transfer_cursor.fetchone()[0]
    logger.info(f'Fetched last run time: {last_execution_time}')

    archive_previous_upload_file(last_execution_time)

    transfer_cursor.execute("SELECT PatientId FROM ComparisonLog WHERE IsUploaded = 0")
    not_uploaded = transfer_cursor.fetchall()
    logger.info(f'Fetched {len(not_uploaded)} patient(s) in transfer table not yet uploaded')

    new_patients_query = "EXEC sps_NewPatientSubmissions @StartDate=?"
    pm360_cursor.execute(new_patients_query, last_execution_time)
    new_patients = pm360_cursor.fetchall()
    logger.info(f'Fetched {len(new_patients)} new lead submissions')

    to_save = [] # Will go to DB
    to_upload = [] # Gets written to csv for textedly
    count = 0
    for record in new_patients:
        patient = create_patient_from_pm360_record(record)
        if patient.is_to_upload():
            count += 1
            to_upload.append(patient)
        to_save.append(patient)
    logger.info(f'{count}/{len(new_patients)} new lead submissions able to be uploaded')

    count = 0
    if len(not_uploaded) > 0:
        ids = format_ids(not_uploaded)
        query = "SELECT PatientId, FirstName, LastName, PrimaryPhone FROM Patient WHERE PatientId IN {}".format(ids)
        pm360_cursor.execute(query)
        fixed_patients = try_fix_records(pm360_cursor.fetchall())
        for patient in fixed_patients:
            transfer_cursor.execute(
                "UPDATE ComparisonLog SET PhoneNumber = ?, IsUploaded = 1 WHERE PatientId = ?",
                patient.phone_number, patient.patient_id)
            transfer_cursor.commit()
            to_upload.append(patient)
            count += 1
            logger.info(f'Fixed patient {patient.patient_id}: {patient.first_name} {patient.last_name}')
    logger.info(f'{count}/{len(not_uploaded)} patient(s) not uploaded fixed for upload')

    count = 0
    with open(upload_file_name, 'w', newline='', encoding='UTF-8') as file:
        writer = csv.writer(file)
        writer.writerow(['Phone', 'First Name', 'Last Name', 'Tags'])

        for patient in to_upload:
            writer.writerow([patient.phone_number, patient.first_name, patient.last_name, patient.coordinator])
            count += 1
    logger.info(f'Wrote {count} patient(s) to {upload_file_name}')

    count = 0
    for patient in to_save:
        try:
            transfer_cursor.execute(
                "INSERT INTO ComparisonLog VALUES (?, ?, ?, ?, ?, ?, GETDATE(), GETDATE())",
                patient.patient_id, patient.phone_number, patient.first_name, patient.last_name,
                patient.upload_flag, patient.coordinator)
            transfer_cursor.commit()
            count += 1
        except Exception as ex:
            logger.error(ex)
    logger.info(f'{count}/{len(to_save)} patient(s) added to transfer table')


if __name__  == '__main__':
    main()
