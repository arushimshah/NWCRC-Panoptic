import sys
import pyodbc
import json
import datetime
import os
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch

from ConnectionLoader import ConnectionLoader

def get_case_load_query_results():
    try:
        with pyodbc.connect(conn_string) as conn:
            with conn.cursor() as cursor:
                cursor.execute(query)
                return (cursor.fetchall())
    except pyodbc.Error as e:
        print(f"Error executing case_load query: {e}")

def draw_coordinator_data(c, data, x, y, page_width, page_height):
    for coordinator, details in data.items():
        protocols = details.get("Protocols", {})
        total = details.get("Total: ", 0)
        block_height = 15 * (len(protocols) + 2) + 15  # height of the block including coordinator name, total, and protocols

        # check if the block fits in the current column
        if y - block_height < 1 * inch:
            x += 3.4 * inch
            y = page_height - 1 * inch
            if x > page_width - 3 * inch:
                c.showPage()
                x = 1 * inch
                y = page_height - 1 * inch

        c.drawString(x, y, f"Coordinator: {coordinator}")
        y -= 15
        c.drawString(x, y, f"Total: {total}")
        y -= 15

        for protocol, count in protocols.items():
            c.drawString(x + 8, y, f"{protocol}: {count}")
            y -= 15

        y -= 15  # add whitespace after each coordinator block

    return x, y

def generate_pdf(json_data, pdf_file):
    data = json.loads(json_data)

    c = canvas.Canvas(pdf_file, pagesize=letter)
    width, height = letter

    x = 1 * inch
    y = height - 1 * inch

    draw_coordinator_data(c, data, x, y, page_width=width, page_height=height)
    c.save()

# database connection string and query to get each coordinator's protocol case load
conn = ConnectionLoader()
conn_string = pyodbc.connect(conn.get_connection_string())
query = '''
SELECT COUNT(Employee.FirstName), Employee.FirstName, Protocol.ListAlias
FROM PatientStudy
         JOIN Patient ON PatientStudy.PatientId = Patient.PatientId
         JOIN Protocol ON PatientStudy.ProtocolId = Protocol.ProtocolId
         JOIN Employee ON PatientStudy.CoordinatorId = Employee.EmployeeId
         JOIN ApplicationList patient_status ON PatientStudy.StudyStatusId = patient_status.ApplicationListId
         JOIN ApplicationList protocol_status ON Protocol.StudyStatusId = protocol_status.ApplicationListId
WHERE PatientStudy.RowStatus = 'A'
    AND protocol_status.ItemValue IN ('Active', 'Enrolling', 'Pending')
    AND patient_status.ItemValue IN ('Active', 'In Screen')
GROUP BY Employee.FirstName, Protocol.ListAlias
ORDER BY Employee.FirstName
'''

Eval_query = '''
SELECT Coordinator.DisplayName, PatientStudy.ChangedBy, Editor.DisplayName AS Editor, patient_status.ItemValue AS Status, Patient.FirstName AS Patient_First, Patient.LastName AS Patient_Last, PatientStudy.ChangedDate, Protocol.ListAlias
FROM PatientStudy
    JOIN dbo.Employee Coordinator ON PatientStudy.CoordinatorId = Coordinator.EmployeeId
    JOIN dbo.Employee Editor ON PatientStudy.ChangedBy = Editor.EmployeeId
    JOIN Patient ON PatientStudy.PatientId = Patient.PatientId
    JOIN Protocol ON PatientStudy.ProtocolId = Protocol.ProtocolId
    JOIN ApplicationList patient_status ON PatientStudy.StudyStatusId = patient_status.ApplicationListId
WHERE PatientStudy.ChangedDate > '2024-12-26' AND PatientStudy.ChangedDate < '2024-12-28'
'''

input_file = "THEY FORGOT TO GIVE INPUT FILE NAME"
working_file = ""

if __name__ == "__main__":
    if len(sys.argv) != 1:
        print("Usage: python case_load_report_generator.py <input_file>")
        sys.exit(1)
    
    now = datetime.datetime.now()
    date_str = now.strftime("%m-%d-%Y")
    input_file = "CaseLoadReport" + date_str
    working_file = input_file + "_working"

    # create a subdirectory named for the current date
    if not os.path.exists(date_str):
        os.makedirs(date_str)

    # get data from PM360Db and store it in the working_file
    result_list = get_case_load_query_results()

    # this is the map where each coordinator's protocol data is stored
    case_load = {"Fatima" : {"Protocols" : {}, "Total: " : 0}, "Kaycee" : {"Protocols" : {}, "Total: " : 0}, 
            "Neha" : {"Protocols" : {}, "Total: " : 0}, "Swetha" : {"Protocols" : {}, "Total: " : 0}, 
            "Olga" : {"Protocols" : {}, "Total: " : 0}, "Sasha" : {"Protocols" : {}, "Total: " : 0}, 
            "Nirzary" : {"Protocols" : {}, "Total: " : 0}, "Sarnah" : {"Protocols" : {}, "Total: " : 0},
            "Lydia" : {"Protocols" : {}, "Total: " : 0},}

    # read through all the results and write them to the map
    for item in result_list:
        count = item[0]
        name = item[1]
        protocol = item[2]

        case_load[name]["Protocols"][protocol] = count
        case_load[name]["Total: "] += count

    # generate the PDF in the subdirectory
    pdf_file_path = os.path.join(date_str, input_file + ".pdf")
    generate_pdf(json.dumps(case_load), pdf_file_path)