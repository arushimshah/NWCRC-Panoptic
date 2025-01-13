import pyodbc

from ConnectionLoader import ConnectionLoader

conn = ConnectionLoader()
connection = pyodbc.connect(conn.get_connection_string())
cursor = connection.cursor()
query = "EXEC sps_GetNewPatientTransportationAppointments @CompareDate=?"


def process_patient(patient):
    if patient[2] is True or patient[3]:
        return f'\t{patient[0]} {patient[1]} - Cancel/No-Show'

    return f'\t{patient[0]} {patient[1]}'


def get_transportation_for(date):
    transportation = [f'Transportation for {date.strftime('%A - %m/%d')}:']
    cursor.execute(query, date.strftime('%m/%d/%Y %H:%M'))
    for patient in cursor.fetchall():
        transportation.append(process_patient(patient))

    return transportation
