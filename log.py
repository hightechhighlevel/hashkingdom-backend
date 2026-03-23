import xlwt
import xlrd
from xlutils.copy import copy

def write_data_to_xls(logs, color_index):
    # Open the existing XLS file
    file = 'log.xls'
    workbook = xlrd.open_workbook(file)

    # Create a copy of workbook
    new_workbook = copy(workbook)

    # Select the first sheet
    sheet = new_workbook.get_sheet(0)

    # Find the last row in the existing sheet
    last_row = workbook.sheet_by_index(0).nrows

    if color_index == 4:
        last_row += 1

    # Create a style
    style = xlwt.XFStyle()
    font = xlwt.Font()
    font.height = 14 * 14
    font.colour_index = color_index
    style.font = font

    for i, log in enumerate(logs):
        sheet.write(last_row, i, log, style)

    new_workbook.save('log.xls')
