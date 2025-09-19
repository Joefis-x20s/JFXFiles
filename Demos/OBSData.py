from jfxwebsocket import *
import time

print("OBS Data Demo")
# Needed OBS Plugins:
# (Source Clone) - https://obsproject.com/forum/resources/source-clone.1632/

obsconnect(4455) # Connects to OBS WebSocket on port 4455



while True:
    # Gets the current scene and sets it to the text source "CurrentScene"
    txtr("CurrentScene", getscene())

    # Gets the source that Source Clone is viewing and sets it to the text source "CurrentSourceClone"
    txtr("CurrentSourceClone", getcsc("Source Clone"))

    # Gets the settings of the source that Source Clone is viewing and sets it to the text source "CurrentRedSourceSettings"
    txtr("CurrentRedSourceSettings", str(gsettings(getcsc("Source Clone"))))

    # Gets the current transition and its duration and sets it to the text source "CurrentTransition"
    # in the format "Transition Name - Duration - Transition Position"
    txtr("CurrentTransition", f"{gettran()[0]} - {gettran()[1]} - {round(transstate(), 3)}")

    time.sleep(0.01667) # 60 FPS loop