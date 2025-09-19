import asyncio
import simpleobsws
import base64
from PIL import Image
from io import BytesIO
from typing import Dict, Tuple

# This file is a mess.
# I've not refactored the code since i made it ages ago
# I just add new stuff when I need it


class ConnectionManager:
    def __init__(self):
        self.connections: Dict[str, Tuple[asyncio.AbstractEventLoop, simpleobsws.WebSocketClient]] = {}
        
    def get_connection(self, conid: str = "0") -> Tuple[asyncio.AbstractEventLoop, simpleobsws.WebSocketClient]:
        if conid not in self.connections:
            loop = asyncio.new_event_loop()
            self.connections[conid] = (loop, None)
        return self.connections[conid]
    
    def set_websocket(self, conid: str, websocket: simpleobsws.WebSocketClient):
        loop, _ = self.get_connection(conid)
        self.connections[conid] = (loop, websocket)


connection_manager = ConnectionManager()


default_loop = asyncio.get_event_loop()
connection_manager.connections["0"] = (default_loop, None)


#Async functions
async def obsconnectid(port, host='127.0.0.1', authentication='', conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    parameters = simpleobsws.IdentificationParameters(ignoreNonFatalRequestChecks=True)
    ws = simpleobsws.WebSocketClient(
        url=f'ws://{host}:{port}',
        password=authentication,
        identification_parameters=parameters
    )
    await ws.connect()
    await ws.wait_until_identified()
    connection_manager.set_websocket(conid, ws)
    return ws

async def disconnectobsid(conid="0"):
    _, ws = connection_manager.get_connection(conid)
    if ws:
        await ws.disconnect()
    return


async def getversion(conid="0"):
    _, ws = connection_manager.get_connection(conid)
    request = simpleobsws.Request('GetVersion')
    return await ws.call(request)

async def getstats(conid="0"):
    _, ws = connection_manager.get_connection(conid)
    request = simpleobsws.Request('GetStats')
    data = await ws.call(request)
    return data.responseData

async def getpersisteddata(variable, getglobal=True, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    data = {'realm': getglobal, 'slotName': variable}
    request = simpleobsws.Request('GetPersistentData', data)
    try:
        response = await ws.call(request)
    except:
        return "Data Error"
    return response.responseData['data']

async def setpersisteddata(variable, value, getglobal=True, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    data = {'realm': getglobal, 'slotName': variable, 'slotValue': value}
    request = simpleobsws.Request('SetPersistentData', data)
    await ws.call(request)
    return

# Screenshot functions
async def getsc64obs(sn, format='jpg', quality=99, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    request = simpleobsws.Request('GetSourceScreenshot', {
        'sourceName': sn,
        'imageFormat': format,
        'imageCompressionQuality': quality
    })
    data = await ws.call(request)
    data = data.responseData['imageData']
    padding = 4 - (len(data) % 4)
    if padding != 4:
        data += "=" * padding
    data = data.replace(f"data:image/{format};base64,", "", 1)
    data = base64.b64decode(data)
    data = Image.open(BytesIO(data))
    return data

# Filter functions
async def setfiltervisibility(sn, fn, boo1, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    data = {'sourceName': sn, 'filterName': fn, 'filterEnabled': boo1}
    request = simpleobsws.Request('SetSourceFilterEnabled', data)
    await ws.call(request)
    return

async def setfilterdata(sn, fn, cx, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    data2 = {'sourceName': sn, 'filterName': fn, 'filterSettings': cx}
    request = simpleobsws.Request('SetSourceFilterSettings', data2)
    await ws.call(request)

async def getfilterdata(sn, fn, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    data2 = {'sourceName': sn, 'filterName': fn}
    request = simpleobsws.Request('GetSourceFilter', data2)
    data = await ws.call(request)
    return data.responseData['filterSettings']

# Text and source functions
async def textreplace(sn, text, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    request = simpleobsws.Request('SetInputSettings', {
        'inputName': sn,
        'inputSettings': {'text': text}
    })
    await ws.call(request)
    return

async def changeimage(sn, cx, conid="0"):
	_, ws = connection_manager.get_connection(conid)
	request = simpleobsws.Request('SetInputSettings', {'inputName': (sn), 'inputSettings': {'file': (cx)}})
	await ws.call(request)

async def hotswapsourcedata(sn, cx, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    request = simpleobsws.Request('SetInputSettings', {
        'inputName': sn,
        'inputSettings': {'Source.Mirror.Source': cx}
    })
    await ws.call(request)
    return

async def hotswapsourcedataclone(sn, cx, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    request = simpleobsws.Request('SetInputSettings', {
        'inputName': sn,
        'inputSettings': {'clone': cx}
    })
    await ws.call(request)
    return

async def getcurrentsourcemirror(sn, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    request = simpleobsws.Request('GetInputSettings', {'inputName': sn})
    data = await ws.call(request)
    try:
        data = data.responseData['inputSettings']['Source.Mirror.Source']
    except:
        return "Data Error"
    return data

async def getcurrentsourceclone(sn, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    request = simpleobsws.Request('GetInputSettings', {'inputName': sn})
    data = await ws.call(request)
    try:
        data = data.responseData['inputSettings']['clone']
    except:
        return "Data Error"
    return data

# Scene and item functions
async def getitemid(sn, sorname, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    request = simpleobsws.Request('GetSceneItemId', {'sceneName': sn, 'sourceName': sorname})
    itemid = await ws.call(request)
    itemid = itemid.responseData['sceneItemId']
    return itemid

async def sourcevisibility(sn, sorname, isvis, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    try:
        itemid = await getitemid(sn, sorname, conid)
        request = simpleobsws.Request('SetSceneItemEnabled', {
            'sceneName': sn,
            'sceneItemId': itemid,
            'sceneItemEnabled': isvis
        })
        await ws.call(request)
    except:
        pass

async def issourcevisibility(sn, sorname, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    try:
        itemid = await getitemid(sn, sorname, conid)
        request = simpleobsws.Request('GetSceneItemEnabled', {
            'sceneName': sn,
            'sceneItemId': itemid
        })
        data = await ws.call(request)
        return data.responseData['sceneItemEnabled']
    except:
        return "Data Error"

async def getsceneitemlist(sn, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    data2 = {'sceneName': sn}
    request = simpleobsws.Request('GetSceneItemList', data2)
    data = await ws.call(request)
    return data.responseData['sceneItems']

# Scene transition functions
async def getcurrentscene(conid="0"):
    _, ws = connection_manager.get_connection(conid)
    request = simpleobsws.Request('GetCurrentProgramScene')
    return await ws.call(request)

async def setcurrentscene(sn, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    request = simpleobsws.Request('SetCurrentProgramScene', {'sceneName': sn})
    await ws.call(request)

async def gettransitionprogress(conid="0"):
    _, ws = connection_manager.get_connection(conid)
    request = simpleobsws.Request('GetCurrentSceneTransitionCursor')
    return await ws.call(request)

async def setransition(sn, dr, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    request = simpleobsws.Request('SetCurrentSceneTransition', {'transitionName': sn})
    request1 = simpleobsws.Request('SetCurrentSceneTransitionDuration', {'transitionDuration': dr})
    await ws.call(request)
    await ws.call(request1)

# Media functions
async def getmediainfo(sn, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    request = simpleobsws.Request('GetMediaInputStatus', {'inputName': sn})
    return await ws.call(request)

async def setmediatimestamp(sn, time, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    request = simpleobsws.Request('SetMediaInputCursor', {
        'inputName': sn,
        "mediaCursor": time
    })
    await ws.call(request)

async def setmediaplaybackstate(sn, state, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    request = simpleobsws.Request('TriggerMediaInputAction', {
        'inputName': sn,
        "mediaAction": state
    })
    return await ws.call(request)

# Position and transform functions
async def getsourceposition(sn, sorname, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    request = simpleobsws.Request('GetSceneItemId', {'sceneName': sn, 'sourceName': sorname})
    itemid = await ws.call(request)
    try:
        itemid = itemid.responseData['sceneItemId']
        request = simpleobsws.Request('GetSceneItemTransform', {
            'sceneName': sn,
            'sceneItemId': itemid
        })
        return await ws.call(request)
    except:
        pass

async def setsourceposition(sn, sorname, xpos, ypos, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    request = simpleobsws.Request('GetSceneItemId', {'sceneName': sn, 'sourceName': sorname})
    itemid = await ws.call(request)
    try:
        itemid = itemid.responseData['sceneItemId']
        request = simpleobsws.Request('SetSceneItemTransform', {
            'sceneName': sn,
            'sceneItemId': itemid,
            'sceneItemTransform': {'positionX': xpos, 'positionY': ypos}
        })
        await ws.call(request)
    except:
        pass

async def setsourceposinlist(sn, sorname, index, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    request = simpleobsws.Request('GetSceneItemId', {'sceneName': sn, 'sourceName': sorname})
    itemid = await ws.call(request)
    try:
        itemid = itemid.responseData['sceneItemId']
        request = simpleobsws.Request('SetSceneItemIndex', {
            'sceneName': sn,
            'sceneItemId': itemid,
            'sceneItemIndex': index
        })
        await ws.call(request)
    except:
        pass

# Settings functions
async def getsettings(sn, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    request = simpleobsws.Request('GetInputSettings', {'inputName': sn})
    data = await ws.call(request)
    return data.responseData

async def setsettings(sn, cx, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    request = simpleobsws.Request('SetInputSettings', {
        'inputName': sn,
        'inputSettings': cx
    })
    await ws.call(request)

async def gettextfield(sn, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    request = simpleobsws.Request('GetInputSettings', {'inputName': sn})
    data = await ws.call(request)
    try:
        data = data.responseData['inputSettings']['text']
    except:
        return "Data Error"
    return data

# Screenshot saving function
async def savescreenshot(sn, fp, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    request = simpleobsws.Request('SaveSourceScreenshot', {
        'sourceName': sn,
        'imageFormat': 'png',
        'imageFilePath': fp
    })
    await ws.call(request)

# Event broadcasting
async def broadcastcustomevent(event, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    request = simpleobsws.Request('BroadcastCustomEvent', {'eventData': event})
    await ws.call(request)
    
async def GetCurrentSceneTransition(conid="0"):
    _, ws = connection_manager.get_connection(conid)
    request = simpleobsws.Request('GetCurrentSceneTransition')
    return await ws.call(request)

async def dobrowsertrefresh(sn, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    request = simpleobsws.Request('PressInputPropertiesButton', {'inputName': (sn), 'propertyName': 'refreshnocache'})
    return await ws.call(request)

async def GetInputAudioTracks(sn, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    request = simpleobsws.Request('GetInputAudioTracks', {'inputName': (sn)})
    return await ws.call(request)

async def SetInputAudioTracks(sn, atracks, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    request = simpleobsws.Request('SetInputAudioTracks', {'inputName': (sn), 'inputAudioTracks': atracks})
    return await ws.call(request)

async def SetInputMute(sn, mute, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    request = simpleobsws.Request('SetInputMute', {'inputName': (sn), 'inputMuted': mute})
    return await ws.call(request)

async def GetInputMute(sn, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    request = simpleobsws.Request('GetInputMute', {'inputName': (sn)})
    return await ws.call(request)

async def GetInputAudioMonitorType(sn, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    request = simpleobsws.Request('GetInputAudioMonitorType', {'inputName': (sn)})
    return await ws.call(request)

async def SetInputAudioMonitorType(sn, atype, conid="0"):
    _, ws = connection_manager.get_connection(conid)
    request = simpleobsws.Request('SetInputAudioMonitorType', {'inputName': (sn), 'monitorType': atype})
    return await ws.call(request)


#   Audio functions
def gettracks(sn, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    data = loop.run_until_complete(GetInputAudioTracks(sn, conid))
    return data.responseData['inputAudioTracks']

def settracks(sn, atracks, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    loop.run_until_complete(SetInputAudioTracks(sn, atracks, conid))

def setmute(sn, mute, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    loop.run_until_complete(SetInputMute(sn, mute, conid))

def getmute(sn, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    data = loop.run_until_complete(GetInputMute(sn, conid))
    return data.responseData['inputMuted']

def getmonitortype(sn, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    data = loop.run_until_complete(GetInputAudioMonitorType(sn, conid))
    return data.responseData['monitorType']

def setmonitortype(sn, atype, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    loop.run_until_complete(SetInputAudioMonitorType(sn, atype, conid))

def gettran(conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    data = loop.run_until_complete(GetCurrentSceneTransition(conid))
    return data.responseData['transitionName'], data.responseData['transitionDuration']

def refreshbrowser(sn, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    return loop.run_until_complete(dobrowsertrefresh(sn, conid="0"))


#region Synchronous wrapper functions
def obsconnect(port, host='127.0.0.1', authentication='', conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    return loop.run_until_complete(obsconnectid(port, host, authentication, conid))

def obsdisconnect(conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    return loop.run_until_complete(disconnectobsid(conid))

def verget(conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    return loop.run_until_complete(getversion(conid))

def statget(conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    return loop.run_until_complete(getstats(conid))

def getscene(conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    data = loop.run_until_complete(getcurrentscene(conid))
    return data.responseData['currentProgramSceneName']

def transstate(conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    data = loop.run_until_complete(gettransitionprogress(conid))
    return data.responseData['transitionCursor']

def setscene(sourcename, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    loop.run_until_complete(setcurrentscene(sourcename, conid))

def isvis(scenename, sourcename, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    return loop.run_until_complete(issourcevisibility(scenename, sourcename, conid))

def txtr(sourcename, text, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    loop.run_until_complete(textreplace(sourcename, text, conid))

def setimage(sourcename, filep, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    loop.run_until_complete(changeimage(sourcename, filep, conid))

def hotswapm(sourcemirror, sourcename, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    loop.run_until_complete(hotswapsourcedata(sourcemirror, sourcename, conid))

def getcsm(sourcemirror, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    return loop.run_until_complete(getcurrentsourceclone(sourcemirror, conid))

def hotswap(sourcemirror, sourcename, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    loop.run_until_complete(hotswapsourcedataclone(sourcemirror, sourcename, conid))

def getcsc(sourcemirror, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    return loop.run_until_complete(getcurrentsourceclone(sourcemirror, conid))

def gtext(textsource, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    return loop.run_until_complete(gettextfield(textsource, conid))

def setvis(scenename, sourcename, isvis, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    loop.run_until_complete(sourcevisibility(scenename, sourcename, isvis, conid))

def getsourcepos(scenename, sourcename, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    data = loop.run_until_complete(getsourceposition(scenename, sourcename, conid))
    return data.responseData

def setsourcepos(scenename, sourcename, xpos, ypos, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    loop.run_until_complete(setsourceposition(scenename, sourcename, xpos, ypos, conid))

def filteron(sourcename, filtername, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    loop.run_until_complete(setfiltervisibility(sourcename, filtername, True, conid))
    
def filteroff(sourcename, filtername, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    loop.run_until_complete(setfiltervisibility(sourcename, filtername, False, conid))

def gsettings(sourcename, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    return loop.run_until_complete(getsettings(sourcename, conid))

def ssettings(sourcename, setting, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    loop.run_until_complete(setsettings(sourcename, setting, conid))

def settran(transitionname, duration, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    loop.run_until_complete(setransition(transitionname, duration, conid))

def capturesnap(sourcename, filelocation, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    loop.run_until_complete(savescreenshot(sourcename, filelocation, conid))

def setfd(sourcename, filtername, filtersettings, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    loop.run_until_complete(setfilterdata(sourcename, filtername, filtersettings, conid))

def getfd(sourcename, filtername, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    return loop.run_until_complete(getfilterdata(sourcename, filtername, conid))

def getscenelist(scenename, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    return loop.run_until_complete(getsceneitemlist(scenename, conid))

def getpersisted(variable, getglobal=True, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    return loop.run_until_complete(getpersisteddata(variable, getglobal, conid))

def setpersisted(variable, value, getglobal=True, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    loop.run_until_complete(setpersisteddata(variable, value, getglobal, conid))

def getsc64(sn, format='jpg', quality=99, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    return loop.run_until_complete(getsc64obs(sn, format, quality, conid))

def mediainfo(scenename, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    response=loop.run_until_complete(getmediainfo(scenename, conid))
    return response.responseData

def setmediatime(scenename, time, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    loop.run_until_complete(setmediatimestamp(scenename, time, conid))

def setmediastate(scenename, state, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    return loop.run_until_complete(setmediaplaybackstate(scenename, state, conid))

def setsourceindex(scenename, sourcename, index, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    loop.run_until_complete(setsourceposinlist(scenename, sourcename, index, conid))

def broadcastevent(event, conid="0"):
    loop, _ = connection_manager.get_connection(conid)
    loop.run_until_complete(broadcastcustomevent(event, conid))

def fontset(dest, conid="0"):
    fontinfo = gsettings("setfont", conid)
    face = fontinfo['inputSettings']['font']['face']
    style = fontinfo['inputSettings']['font']['style']
    size = gsettings(dest, conid)
    size = size['inputSettings']['font']['size']
    ssettings(dest, {'font': {'face': face, 'size': size, 'style': style}}, conid)