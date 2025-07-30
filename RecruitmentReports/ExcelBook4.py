import openpyxl
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Font, Alignment, PatternFill


class ExcelBook4:
    red_fill = PatternFill('solid', start_color='c24040', end_color='c24040')
    green_fill = PatternFill('solid', start_color='4fc240', end_color='4fc240')

    def __init__(self):
        self.workbook = openpyxl.Workbook()
        self.sheet = self.workbook.active
        self.row_num = 1

    def save_as(self, file_name):
        self.workbook.save(file_name)

    def add_week_header(self, week_start, week_end):
        self.add_row([f'Week: {week_start.strftime("%m/%d/%Y")} - {week_end.strftime("%m/%d/%Y")}'])
        self.sheet.merge_cells('A1:G1')
        self.sheet['A1'].font = Font(size=16, bold=True)
        self.sheet['A1'].alignment = Alignment(horizontal='center', vertical='center')

    def add_source_header(self, source_name):
        self.add_row([f'{source_name}'])
        added_row = self.row_num - 1
        self.sheet.merge_cells(f'A{added_row}:G{added_row}')
        self.sheet[f'A{added_row}'].font = Font(size=12, bold=True)
        self.sheet[f'A{added_row}'].alignment = Alignment(horizontal='center', vertical='center')

        if source_name.lower() == 'trialpartners':
            self.add_row(['Indication', '# of Leads', '# of Appointments', '# of Screens', '# of Randomizations', '$ Spent', '# Days Run'])
        else:
            self.add_row(['Indication', '# of Leads', '# of Appointments', '# of Screens', '# of Randomizations', '$ Spent'])
        for cell in self.sheet[f'{self.row_num - 1}']:
            cell.font = Font(size=12, bold=True)
            cell.alignment = Alignment(horizontal='center', vertical='center')

        return self.row_num

    def add_indication(self, indication, include_price, fb_spent=None, days_run=None):
        if include_price:
            # For TrialPartners, include days run and $ spent (fb_spent arg can be None)
            spent_formula = f'=((1850/30)*G{self.row_num})' if fb_spent is None else fb_spent
            self.add_row([
                indication.indication_name,
                indication.lead_count,
                indication.appointment_count,
                indication.screen_count,
                indication.rando_count,
                spent_formula,
                days_run if days_run is not None else ''
            ])
        else:
            # For other sources, include $ spent if given, else formula
            spent_val = fb_spent if fb_spent is not None else f'=((1850/30)*G{self.row_num})'
            self.add_row([
                indication.indication_name,
                indication.lead_count,
                indication.appointment_count,
                indication.screen_count,
                indication.rando_count,
                spent_val
            ])

    def add_comparison(self, diffs, change_in_spend=None):
        new_row_num = self.row_num
        # Compose the row:  A - E are diffs, F is spend change if given
        row = ['Change since last:', diffs[0], diffs[1], diffs[2], diffs[3]]
        if change_in_spend is not None:
            row.append(change_in_spend)
        else:
            row.append('')

        self.add_row(row)
        self.sheet[f'A{self.row_num - 1}'].alignment = Alignment(horizontal='right')

        # Apply conditional formatting on B:F columns (adjusted to include column F)
        self.sheet.conditional_formatting.add(
            f'B{new_row_num}:F{new_row_num}',
            CellIsRule(operator='lessThan', formula=['0'], stopIfTrue=True, fill=self.red_fill)
        )
        self.sheet.conditional_formatting.add(
            f'B{new_row_num}:F{new_row_num}',
            CellIsRule(operator='greaterThan', formula=['0'], stopIfTrue=True, fill=self.green_fill)
        )

        for cell in self.sheet[f'{self.row_num - 1}']:
            cell.font = Font(bold=True)

    def add_totals(self, top_row_num):
        last_row = self.row_num - 1
        self.add_row([
            'Totals:',
            f'=SUM(B{top_row_num}:B{last_row})',
            f'=SUM(C{top_row_num}:C{last_row})',
            f'=SUM(D{top_row_num}:D{last_row})',
            f'=SUM(E{top_row_num}:E{last_row})',
            f'=SUM(F{top_row_num}:F{last_row})',
            f'=SUM(G{top_row_num}:G{last_row})'  # For TrialPartners column; will be blank for others
        ])
        self.sheet[f'A{self.row_num - 1}'].alignment = Alignment(horizontal='right')
        for cell in self.sheet[f'{self.row_num - 1}']:
            cell.font = Font(bold=True)

        return self.row_num - 1

    def add_grand_totals(self, totals_rows, diffs):
        leads_str = '=SUM('
        appoints_str = '=SUM('
        screen_str = '=SUM('
        rando_str = '=SUM('
        spent_str = '=SUM('
        days_run_str = '=SUM('

        for row in totals_rows:
            leads_str += f'B{row},'
            appoints_str += f'C{row},'
            screen_str += f'D{row},'
            rando_str += f'E{row},'
            spent_str += f'F{row},'
            days_run_str += f'G{row},'

        leads_str = leads_str[:-1] + ')'
        appoints_str = appoints_str[:-1] + ')'
        screen_str = screen_str[:-1] + ')'
        rando_str = rando_str[:-1] + ')'
        spent_str = spent_str[:-1] + ')'
        days_run_str = days_run_str[:-1] + ')'

        self.add_row([
            'Grand Totals:',
            leads_str,
            appoints_str,
            screen_str,
            rando_str,
            spent_str,
            days_run_str
        ])
        self.sheet[f'A{self.row_num - 1}'].alignment = Alignment(horizontal='right')
        for cell in self.sheet[f'{self.row_num - 1}']:
            cell.font = Font(bold=True)

        self.add_row([
            'Change since last:',
            diffs[0],
            diffs[1],
            diffs[2],
            diffs[3],
            '',  # No spend diff here; that is shown per source
            ''
        ])
        self.sheet[f'A{self.row_num - 1}'].alignment = Alignment(horizontal='right')
        for cell in self.sheet[f'{self.row_num - 1}']:
            cell.font = Font(bold=True)

        self.sheet.conditional_formatting.add(
            f'B{self.row_num - 1}:E{self.row_num - 1}',
            CellIsRule(operator='lessThan', formula=['0'], stopIfTrue=True, fill=self.red_fill)
        )
        self.sheet.conditional_formatting.add(
            f'B{self.row_num - 1}:E{self.row_num - 1}',
            CellIsRule(operator='greaterThan', formula=['0'], stopIfTrue=True, fill=self.green_fill)
        )

        self.add_row([''])

    def add_empty(self):
        self.add_row([])
        self.sheet.row_dimensions[self.row_num - 1].height = 8

    def add_spacer(self):
        self.add_empty()
        self.sheet.merge_cells(f'A{self.row_num - 1}:G{self.row_num - 1}')
        self.sheet[f'A{self.row_num - 1}'].fill = PatternFill(fill_type='solid', start_color='00000000', end_color='00000000')
        self.sheet.row_dimensions[self.row_num - 1].height = 4

    def add_row(self, row):
        self.sheet.append(row)
        self.row_num += 1

    def delete_days_run_column(self):
        # Delete column G (# Days Run) if present (TrialPartners)
        self.sheet.delete_cols(7)

    def format_all(self):
        self.sheet.column_dimensions['A'].width = 26
        self.sheet.column_dimensions['B'].width = 10.5
        self.sheet.column_dimensions['C'].width = 18.5
        self.sheet.column_dimensions['D'].width = 12.5
        self.sheet.column_dimensions['E'].width = 20.5
        self.sheet.column_dimensions['F'].width = 10
        self.sheet.column_dimensions['G'].width = 12.5

        for cell in self.sheet['F']:
            cell.number_format = '$#,##0.00'
