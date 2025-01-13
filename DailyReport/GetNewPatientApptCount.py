import pyodbc

from ConnectionLoader import ConnectionLoader


def get_prescreen_count(date):
    conn = ConnectionLoader()
    connection = pyodbc.connect(conn.get_connection_string())
    cursor = connection.cursor()

    query = """SELECT COUNT(*)
               FROM PatientAppointment
               WHERE
                    StartTime > DATEADD(DAY, 0, DATEDIFF(DAY, 0, '{}')) AND
                    StartTime < DATEADD(DAY, 1, DATEDIFF(DAY, 0, '{}')) AND
                    CalendarTabPageId = 1 AND
                    ResourceID IN (49, 50, 51, 52) AND
                    RowStatus = 'A'""".format(date.strftime('%m/%d/%Y %H:%M'), date.strftime('%m/%d/%Y %H:%M'))
    cursor.execute(query)
    result = cursor.fetchone()[0]

    return f'There are {result} new patient appointments'
