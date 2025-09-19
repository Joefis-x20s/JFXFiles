from jfxwebsocket import *
import time

print("Hotswap Demo")
# Needed OBS Plugins:
# (Move) - https://obsproject.com/forum/resources/move.913/

obsconnect(4455) # Connects to OBS WebSocket on port 4455

lasttime = ""

while True:
    time.sleep(0.01667) # 60 FPS loop

    currenttime = time.strftime("%H:%M:%S")

    if currenttime != lasttime: # Update OBS only if the time has changed

        filteron("CTime", "togreen") # Enables Move Value filteron in CTime to True

        txtr("CTime", currenttime) # Sets the Text Source of CTime to the current time

    lasttime = currenttime