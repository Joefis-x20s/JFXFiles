from jfxwebsocket import *
import time

print(f"Lower Third Demo")
# Needed OBS Plugins:
# (Move) - https://obsproject.com/forum/resources/move.913/
# (Advanced Mask) - https://obsproject.com/forum/resources/advanced-masks.1856/

obsconnect(4455) # Connects to OBS WebSocket on port 4455


lasttext = gtext("LowerThird_Text") # Gets the current text of the source "Lower Third"
while True:
    ltext = f'  {input("Enter Lower Third Text: ")}  ' # Set lower third text with padding spaces from user input

    if ltext == "    ": # If nothing is entered by user, hide lower third
        setvis("LowerThird", "LowerThird_Text", False)
        time.sleep(0.15)
        setvis("LowerThird", "LowerThird_Tag", False)
        setvis("LowerThird", "LowerThird_BG", False)

    elif ltext != lasttext and isvis("LowerThird", "LowerThird_BG"): # checks if their is text and that the lower third is showing
        setvis("LowerThird", "LowerThird_Text", False)
        time.sleep(0.3) # wait for text to hide
        filteron("LowerThird_Tag", "Random Colour Fade") # changes the colour of the tag with a fade
        txtr("LowerThird_Text", ltext)
        setvis("LowerThird", "LowerThird_Text", True)

    elif ltext != lasttext and not isvis("LowerThird", "LowerThird_BG"): # if theres text then show the lower third
        filteron("LowerThird_Tag", "Random Colour") # changes the colour of the tag
        txtr("LowerThird_Text", ltext)
        setvis("LowerThird", "LowerThird_BG", True)
        setvis("LowerThird", "LowerThird_Tag", True)
        time.sleep(0.2)
        setvis("LowerThird", "LowerThird_Text", True)
    lasttext = ltext