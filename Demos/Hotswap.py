from jfxwebsocket import *
import time

print("Hotswap Demo")
# Needed OBS Plugins:
# (Source Clone) - https://obsproject.com/forum/resources/source-clone.1632/

obsconnect(4455) # Connects to OBS WebSocket on port 4455



while True:
    hotswap("Source Clone", "Red Source") # Makes Source Clone view the Red Source
    time.sleep(2)
    hotswap("Source Clone", "Green Source") # Makes Source Clone view the Green Source
    time.sleep(2)
    hotswap("Source Clone", "Blue Source") # Makes Source Clone view the Blue Source
    time.sleep(2)