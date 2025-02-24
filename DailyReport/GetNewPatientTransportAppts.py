import pyodbc

from ConnectionLoader import ConnectionLoader

conn = ConnectionLoader()
connection = pyodbc.connect(conn.get_connection_string())
cursor = connection.cursor()
query = "EXEC sps_GetNewPatientTransportationAppointments @CompareDate=?"


def process_patient(patient):
    if patient[2] is True or patient[3]:
        return f'\t{patient[0].strip()} {patient[1].strip()} - Cancel/No-Show'

    if patient[1] is None:
        return f'\t{patient[0].strip()}'

    return f'\t{patient[0].strip()} {patient[1].strip()}'


def get_transportation_for(date):
    transportation = [f'Transportation for {date.strftime('%A - %m/%d')}:']
    cursor.execute(query, date.strftime('%m/%d/%Y %H:%M'))
    for patient in cursor.fetchall():
        transportation.append(process_patient(patient))

    return transportation


def get_friday_transport(date):
    transportation = []
    friday_query = "SELECT p.FirstName + ' ' + p.LastName AS Patient FROM TransportationAppointment AS ta INNER JOIN TransportationAppointmentPatient AS tap ON ta.TransportationAppointmentId = tap.TransportationAppointmentId INNER JOIN Patient AS p ON tap.PatientId = p.PatientId WHERE CAST(ta.StartTime AS DATE) = CAST(? AS DATE) AND ta.RowStatus = 'A' ORDER BY ta.StartTime"
    cursor.execute(friday_query, date.strftime('%m/%d/%Y %H:%M'))
    appointments = cursor.fetchall()
    if len(appointments) > 0:
        transportation = [f'Transportation for {date.strftime('%A - %m/%d')}:']
        for patient in appointments:
            transportation.append(f'\t{patient[0]}')

    return transportation