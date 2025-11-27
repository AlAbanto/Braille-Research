import time
import subprocess
import sole

opencvfile = "C:\\Storage Folder\\School\\vscode\\desk.py"
solenoidfile = "C:\\Storage Folder\\School\\vscode\\sole.py"

# States (constants like enums)
stprocessing = "taking video"
stistext = "checking text"
stdisplaying = "displaying"
stdone = "done"

# Current state
currState = stprocessing
nextState = stprocessing

# ---------------------------
# FSM loop
# ---------------------------

while True:
    if currState == stprocessing:
        result = subprocess.run(['python', opencvfile], capture_output=True, text=True)
        output = result.stdout.strip()
        nextState = stistext

    elif currState == stistext:
        if output == "":
            print("No text detected")
            nextState = stprocessing
        else:
            print(output)
            nextState = stdisplaying

    elif currState == stdisplaying:
        output_string_ueb()
    else:
        print("Unknown state!")
        break

    currState = nextState
