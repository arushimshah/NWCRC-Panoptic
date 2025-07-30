import openpyxl
from openpyxl.styles import Font, Alignment, Border, Side
from datetime import datetime


class ExcelBook:
    def __init__(self):
        self.workbook = openpyxl.Workbook()
        self.sheet = self.workbook.active

    def name_sheet(self, name):
        self.sheet.title = name

    def add_header(self, date):
        self.sheet.append([f'Appointments for {date.strftime("%a %m/%d/%y")}'])
        self.sheet.append([
            'Patient Name', 'Initials', 'Birth Year', 'Pickup Time',
            'Start Time', 'Protocol', 'Coordinator', 'Rater',
            'Visit', 'Comments', 'Labs', 'Coord Initial'
        ])

    def add_row(self, row, apply_top_border=False):
        # Format birth year
        if row[2] is not None:
            if isinstance(row[2], datetime):
                row[2] = str(row[2].year)
            else:
                try:
                    row[2] = str(int(row[2]))
                except (ValueError, TypeError):
                    row[2] = str(row[2])

        # Format pickup time and start time
        for idx in [3, 4]:
            if isinstance(row[idx], datetime):
                row[idx] = row[idx].strftime('%I:%M %p').lstrip('0')

        self.sheet.append(row)

        if apply_top_border:
            last_row = self.sheet.max_row
            thick_border = Border(top=Side(style='thick'))
            for col in range(1, len(row) + 1):
                self.sheet.cell(row=last_row, column=col).border = thick_border

    def new_sheet(self, sheet_name):
        self.workbook.create_sheet(sheet_name)
        self.sheet = self.workbook[sheet_name]

    def save_as(self, file_name):
        self.workbook.save(file_name)

    def format_all(self):
        self.format_column_widths()
        self.format_header()

    def format_column_widths(self):
        self.sheet.column_dimensions['A'].width = 21
        self.sheet.column_dimensions['B'].width = 6
        self.sheet.column_dimensions['C'].width = 9
        self.sheet.column_dimensions['D'].width = 10.5
        self.sheet.column_dimensions['E'].width = 9.5
        self.sheet.column_dimensions['F'].width = 17
        self.sheet.column_dimensions['G'].width = 11
        self.sheet.column_dimensions['H'].width = 10
        self.sheet.column_dimensions['I'].width = 14
        self.sheet.column_dimensions['J'].width = 12
        self.sheet.column_dimensions['K'].width = 8
        self.sheet.column_dimensions['L'].width = 13

    def format_header(self):
        self.sheet.merge_cells('A1:L1')
        self.sheet['A1'].font = Font(bold=True, size=20)
        self.sheet['A1'].alignment = Alignment(horizontal='center', vertical='center')
        for col in range(1, 13):
            self.sheet.cell(row=2, column=col).font = Font(bold=True)
