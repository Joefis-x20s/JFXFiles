from jfxwebsocket import *
from jfxsheets import * # Need To Add Service Account JSON for Google Sheets API
import time
print("Sheets Demo")
# Needed OBS Plugins:
# No Plugins Needed

obsconnect(4454)



while True:
    sheet = pullsheet("DUS Data Sheet", "Player Lookup") 
    # Pulls the Google Sheet "DUS Data Sheet" and the tab "Player Lookup"
    # Need to also share the sheet to the service account email you made.

    for i in range(0,5): # Loops through rows 8-12 (0-4 in code) to get player names and ranks
        txtr(f"player_{i}", getcell(sheet, f"C{i+8}"))
        txtr(f"rank_{i}", getcell(sheet, f"F{i+8}"))

    writecell("B15", getscene()) # Writes current OBS scene to cell B15
    writecell("C15", gtext("tosheet")) # Writes the text from source "tosheet" to cell C15

    pushsheet() # Pushes changes back to the Google Sheet (uses last pulled sheet)
    
    time.sleep(0.3) # Waits 0.3 seconds before repeating