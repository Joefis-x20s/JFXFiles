from jfxwebsocket import *
import multiprocessing

# This is a demo to see how fast multiple connections can update text sources in OBS
# Each connection is in its own multithread and updates its own text source independently

# Needed OBS Plugins:
# No Plugins Needed

# Examples of obsconnect:
# obsconnect(4455, "127.0.0.1")
# obsconnect(4455, auth="password")
# obsconnect(4455, "<ip_address>", "<AuthCode>", <conid>)

# This can also be used for more OBS connections
# obsconnect(4475, conid=OBS2)


def threaded_0():
    obsconnect(4455) # Connects to OBS WebSocket on port 4455
    number = 0
    txtr("Thread_0", f"Thread_0: {number}")
    while True:
        number += 1
        txtr("Thread_0", f"Thread_0: {number}")

def threaded_1():
    obsconnect(4455) # Connects to OBS WebSocket on port 4455 with a second connection
    number = 0
    txtr("Thread_1", f"Thread_1: {number}")
    while True:
        number += 1
        txtr("Thread_1", f"Thread_1: {number}")

def threaded_2():
    obsconnect(4455) # Connects to OBS WebSocket on port 4455 with a third connection
    number = 0
    txtr("Thread_2", f"Thread_2: {number}")
    while True:
        number += 1
        txtr("Thread_2", f"Thread_2: {number}")

def threaded_3():
    obsconnect(4455) # Connects to OBS WebSocket on port 4455 with a fourth connection
    number = 0
    txtr("Thread_3", f"Thread_3: {number}")
    while True:
        number += 1
        txtr("Thread_3", f"Thread_3: {number}")

def threaded_4():
    obsconnect(4455) # Connects to OBS WebSocket on port 4455 with a fourth connection
    number = 0
    txtr("Thread_4", f"Thread_4: {number}")
    while True:
        number += 1
        txtr("Thread_4", f"Thread_4: {number}")

# Here we pull from direct from OBS the values from the other threads and add them together
def totalthread():
    obsconnect(4455) # Connects to OBS WebSocket on port 4455 with a fifth connection
    txtr("Thread_Total", f"Total Requests: 0")
    while True:
        number0 = int(gtext("Thread_0").replace("Thread_0: ", ""))
        number1 = int(gtext("Thread_1").replace("Thread_1: ", ""))
        number2 = int(gtext("Thread_2").replace("Thread_2: ", ""))
        number3 = int(gtext("Thread_3").replace("Thread_3: ", ""))
        number4 = int(gtext("Thread_4").replace("Thread_4: ", ""))
        txtr("Thread_Total", f"Total Requests: {number0 + number1 + number2 + number3 + number4}")

if __name__ == '__main__': # Multiprocessing loads this python file multiple times
                           # This makes it so below only starts on initial load
    print("How Fast?")
    p0 = multiprocessing.Process(target=threaded_0)
    p1 = multiprocessing.Process(target=threaded_1)
    p2 = multiprocessing.Process(target=threaded_2)
    p3 = multiprocessing.Process(target=threaded_3)
    p4 = multiprocessing.Process(target=threaded_4)
    p5 = multiprocessing.Process(target=totalthread)
    p0.start()
    p1.start()
    p2.start()
    p3.start()
    p4.start()
    p5.start()
    p0.join()
    p1.join()
    p2.join()
    p3.join()
    p4.join()
    p5.join()

    # using multiprocessing means variables cannot be shared between threads unless using
    # special methods like Queues or Pipes. This is why we pull the text from OBS directly

    # Alternative to multiprocessing is to use threading, but you need different obsconnect IDs
    # for each thread like obsconnect(4455, conid=1) and obsconnect(4455, conid=Alpha) etc. for each thread
    # then txtr("Thread_1", "Hello", conid=1) to send text from that connection