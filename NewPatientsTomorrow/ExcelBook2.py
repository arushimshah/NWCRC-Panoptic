import openpyxl
from openpyxl.styles import Font, Alignment


class ExcelBook2:
    def __init__(self):
        self.workbook = openpyxl.Workbook()
        self.sheet = self.workbook.active

    def name_sheet(self, name):
        self.sheet.title = name

    def add_header(self, date):
        self.sheet.append([f'Appointments for {date.strftime("%a %m/%d/%y")}'])
        self.sheet.append(['Initials', 'Birth Year', 'Start Time', 'Indication', 'Coord Initial', 'Lab Initial', 'Notes'])

    def add_row(self, row):
        self.sheet.append(row)

    def save_as(self, file_name):
        self.workbook.save(file_name)

    def format_all(self):
        self.format_column_widths()
        self.format_header()
        self.format_date_rows()

    def format_column_widths(self):
        self.sheet.column_dimensions['A'].width = 6
        self.sheet.column_dimensions['B'].width = 9
        self.sheet.column_dimensions['C'].width = 10
        self.sheet.column_dimensions['D'].width = 35
        self.sheet.column_dimensions['e'].width = 15
        self.sheet.column_dimensions['F'].width = 15
        self.sheet.column_dimensions['G'].width = 15

    def format_header(self):
        self.sheet.merge_cells('A1:G1')
        self.sheet['A1'].font = Font(bold=True, size=20)
        self.sheet['A1'].alignment = Alignment(horizontal='center', vertical='center')
        self.sheet['A2'].font = Font(bold=True)
        self.sheet['B2'].font = Font(bold=True)
        self.sheet['C2'].font = Font(bold=True)
        self.sheet['D2'].font = Font(bold=True)
        self.sheet['E2'].font = Font(bold=True)
        self.sheet['F2'].font = Font(bold=True)
        self.sheet['G2'].font = Font(bold=True)

    def format_date_rows(self):
        for cell in self.sheet['B']:
            cell.number_format = 'YY'
        for cell in self.sheet['C']:
            cell.number_format = 'HH:mm'
