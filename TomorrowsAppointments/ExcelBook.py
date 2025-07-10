import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill


class ExcelBook:
    def __init__(self):
        self.workbook = openpyxl.Workbook()
        self.sheet = self.workbook.active

    def name_sheet(self, name):
        self.sheet.title = name

    def add_header(self, date):
        self.sheet.append([f'Appointments for {date.strftime("%a %m/%d/%y")}'])
        self.sheet.append(['Patient Name', 'Initials', 'Birth Year', 'Pickup Time', 'Start Time', 'Protocol', 'Coordinator', 'Rater', 'Visit', 'Comments', 'Labs', 'Coord Initial'])

    def add_row(self, row):
        self.sheet.append(row)

    def add_spacer_row(self, row_number):
        self.sheet.append([])
        self.sheet['A' + str(row_number)].fill = PatternFill(fill_type='solid', start_color='00000000', end_color='00000000')
        self.sheet['B' + str(row_number)].fill = PatternFill(fill_type='solid', start_color='00000000', end_color='00000000')
        self.sheet['C' + str(row_number)].fill = PatternFill(fill_type='solid', start_color='00000000', end_color='00000000')
        self.sheet['D' + str(row_number)].fill = PatternFill(fill_type='solid', start_color='00000000', end_color='00000000')
        self.sheet['E' + str(row_number)].fill = PatternFill(fill_type='solid', start_color='00000000', end_color='00000000')
        self.sheet['F' + str(row_number)].fill = PatternFill(fill_type='solid', start_color='00000000', end_color='00000000')
        self.sheet['G' + str(row_number)].fill = PatternFill(fill_type='solid', start_color='00000000', end_color='00000000')
        self.sheet['H' + str(row_number)].fill = PatternFill(fill_type='solid', start_color='00000000', end_color='00000000')
        self.sheet['I' + str(row_number)].fill = PatternFill(fill_type='solid', start_color='00000000', end_color='00000000')
        self.sheet['J' + str(row_number)].fill = PatternFill(fill_type='solid', start_color='00000000', end_color='00000000')
        self.sheet['K' + str(row_number)].fill = PatternFill(fill_type='solid', start_color='00000000', end_color='00000000')
        self.sheet['L' + str(row_number)].fill = PatternFill(fill_type='solid', start_color='00000000', end_color='00000000')
        self.sheet.row_dimensions[row_number].height = 4

    def new_sheet(self, sheet_name):
        self.workbook.create_sheet(sheet_name)
        self.sheet = self.workbook[sheet_name]

    def save_as(self, file_name):
        self.workbook.save(file_name)

    def format_all(self):
        self.format_column_widths()
        self.format_header()
        self.format_date_rows()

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
        self.sheet['A2'].font = Font(bold=True)
        self.sheet['B2'].font = Font(bold=True)
        self.sheet['C2'].font = Font(bold=True)
        self.sheet['D2'].font = Font(bold=True)
        self.sheet['E2'].font = Font(bold=True)
        self.sheet['F2'].font = Font(bold=True)
        self.sheet['G2'].font = Font(bold=True)
        self.sheet['H2'].font = Font(bold=True)
        self.sheet['I2'].font = Font(bold=True)
        self.sheet['J2'].font = Font(bold=True)
        self.sheet['K2'].font = Font(bold=True)
        self.sheet['L2'].font = Font(bold=True)

    def format_date_rows(self):
        for cell in self.sheet['C']:
            cell.number_format = 'YY'
        for cell in self.sheet['D']:
            cell.number_format = 'HH:mm'
        for cell in self.sheet['E']:
            cell.number_format = 'HH:mm'