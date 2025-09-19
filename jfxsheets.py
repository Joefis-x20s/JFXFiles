import gspread
from oauth2client.service_account import ServiceAccountCredentials
from gspread.utils import rowcol_to_a1

#
scope = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']
credentials = ServiceAccountCredentials.from_json_keyfile_name('ADD_JSON_FILE_PATH_HERE', scope)

usecurrentwks = False
allvalues = None
pending_updates = []

def pullsheet(sheetname, sheettab):
    global usecurrentwks, allvalues
    if usecurrentwks != False:
        wks = usecurrentwks
    else:
        gc = gspread.authorize(credentials)
        spreadsheet = gc.open(sheetname)
        wks = spreadsheet.worksheet(sheettab)
        usecurrentwks = wks
    allvalues = wks.get_all_values()
    return allvalues

def cell_to_indices(cell):
    col_part = ''.join(filter(str.isalpha, cell)).upper()
    row_part = ''.join(filter(str.isdigit, cell))
    col_index = 0
    for i, c in enumerate(reversed(col_part)):
        col_index += (ord(c) - ord('A') + 1) * (26 ** i)
    col_index -= 1  # Adjusting the entire column index after the loop
    row_index = int(row_part) - 1
    return row_index, col_index


def getcell(values, cell):
    if "-" in cell:
        start_cell, end_cell = cell.split('-')
        start_row, start_col = cell_to_indices(start_cell)
        end_row, end_col = cell_to_indices(end_cell)
        result = []
        for row in range(start_row, end_row + 1):
            for col in range(start_col, end_col + 1):
                result.append(values[row][col])
        return result
    else:
        row, col = cell_to_indices(cell)
        return values[row][col]

def writecell(cell, value):
    global allvalues, pending_updates
    if allvalues is not None:
        row, col = cell_to_indices(cell)
        allvalues[row][col] = value
    pending_updates.append((cell, value))


def pushsheet():
    global usecurrentwks, pending_updates
    if not usecurrentwks:
        print("No worksheet loaded. Call pullsheet() first.")
        return
    if not pending_updates:
        return
    data = [{'range': cell, 'values': [[val]]} for cell, val in pending_updates]
    usecurrentwks.batch_update(data, value_input_option='RAW')
    pending_updates.clear()