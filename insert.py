import time
import RPi.GPIO as GPIO
import subprocess

opencvfile = /home/arcreactor/Desktop/DSTF/opencv.py

#Pin Outs
pin1 = 17
pin2 = 27
pin3 = 18
pin4 = 22
pin5 = 15
pin6 = 14

#Timing
letterUp = 0.100       # 100 ms (pulse duration for a cell)
letterInter = 0.100    # 100 ms between characters
inter_cell_delay = 0.060  # delay between multi-cell parts of one printed symbol
# (Adjust these as needed for your solenoids / electronics.)

# Setup GPIO
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

ALL_PINS = [pin1, pin2, pin3, pin4, pin5, pin6]
for p in ALL_PINS:
    GPIO.setup(p, GPIO.OUT)
    GPIO.output(p, GPIO.LOW)

# States (constants like enums)
stprocessing = "taking video"
stistext = "checking text"
stdisplaying = "displaying"
stdone = "done"

# Current state
currState = stprocessing
nextState = stprocessing

#Functions
# ---------------------------
# Helper: pulse a single braille cell (list of dot numbers 1..6)
# ---------------------------

def _dot_to_pin(dot):
    """Convert braille dot number (1..6) to the configured pin variable."""
    return {1: pin1, 2: pin2, 3: pin3, 4: pin4, 5: pin5, 6: pin6}[dot]


def pulse_cell(dots):
    """Raise the pins for the dots list, hold for letterUp, then reset."""
    # Turn on requested dots
    for d in dots:
        GPIO.output(_dot_to_pin(d), GPIO.HIGH)
    time.sleep(letterUp)
    # Turn them off
    for d in dots:
        GPIO.output(_dot_to_pin(d), GPIO.LOW)


def pulse_cells_sequence(cells):
    """
    Given a list of cells (each cell is a list of dot numbers),
    pulse them in sequence with a small inter-cell delay (UEB multi-cell).
    """
    for i, cell in enumerate(cells):
        pulse_cell(cell)
        if i < len(cells) - 1:
            time.sleep(inter_cell_delay)


def reset():
    """Turn all solenoids OFF"""
    for p in ALL_PINS:
        GPIO.output(p, GPIO.LOW)


# ---------------------------
# Indicators (UEB)
# ---------------------------
def capital_indicator():
    """
    Capital indicator in UEB: dot 6 (single-cell)
    (Raise dot 6 before the letter; for full-word or passage capitals, UEB has other rules.)
    """
    print("[cap]")
    pulse_cell([6])


def number_indicator():
    """
    Number indicator (UEB numeric sign): dots 3-4-5-6 (single cell).
    After this indicator, letters a-j represent digits 1-0 until a terminating condition.
    """
    print("[num]")
    pulse_cell([3, 4, 5, 6])


# ---------------------------
# Digits (0-9) — in UEB digits follow number_indicator.
# We implement them as separate functions that pulse the corresponding letter cell.
# a-j correspond to 1-0 respectively.
# ---------------------------
def digit_1():  # '1' -> braille a (dot 1)
    print("1")
    pulse_cell([1])


def digit_2():  # '2' -> b (dots 1,2)
    print("2")
    pulse_cell([1, 2])


def digit_3():  # '3' -> c (1,4)
    print("3")
    pulse_cell([1, 4])


def digit_4():  # '4' -> d (1,4,5)
    print("4")
    pulse_cell([1, 4, 5])


def digit_5():  # '5' -> e (1,5)
    print("5")
    pulse_cell([1, 5])


def digit_6():  # '6' -> f (1,2,4)
    print("6")
    pulse_cell([1, 2, 4])


def digit_7():  # '7' -> g (1,2,4,5)
    print("7")
    pulse_cell([1, 2, 4, 5])


def digit_8():  # '8' -> h (1,2,5)
    print("8")
    pulse_cell([1, 2, 5])


def digit_9():  # '9' -> i (2,4)
    print("9")
    pulse_cell([2, 4])


def digit_0():  # '0' -> j (2,4,5)
    print("0")
    pulse_cell([2, 4, 5])


# ---------------------------
# Letters a - z (UEB uses the same dot patterns for letters a-z)
# mapping uses standard braille dots:
# a:1, b:12, c:14, d:145, e:15, f:124, g:1245, h:125, i:24, j:245,
# k:13, l:123, m:134, n:1345, o:135, p:1234, q:12345, r:1235, s:234, t:2345,
# u:136, v:1236, w:2456, x:1346, y:13456, z:1356
# ---------------------------
def a(): print("a"); pulse_cell([1])
def b(): print("b"); pulse_cell([1, 2])
def c(): print("c"); pulse_cell([1, 4])
def d(): print("d"); pulse_cell([1, 4, 5])
def e(): print("e"); pulse_cell([1, 5])
def f(): print("f"); pulse_cell([1, 2, 4])
def g(): print("g"); pulse_cell([1, 2, 4, 5])
def h(): print("h"); pulse_cell([1, 2, 5])
def i(): print("i"); pulse_cell([2, 4])
def j(): print("j"); pulse_cell([2, 4, 5])
def k(): print("k"); pulse_cell([1, 3])
def l(): print("l"); pulse_cell([1, 2, 3])
def m(): print("m"); pulse_cell([1, 3, 4])
def n(): print("n"); pulse_cell([1, 3, 4, 5])
def o(): print("o"); pulse_cell([1, 3, 5])
def p(): print("p"); pulse_cell([1, 2, 3, 4])
def q(): print("q"); pulse_cell([1, 2, 3, 4, 5])
def r(): print("r"); pulse_cell([1, 2, 3, 5])
def s(): print("s"); pulse_cell([2, 3, 4])
def t(): print("t"); pulse_cell([2, 3, 4, 5])
def u(): print("u"); pulse_cell([1, 3, 6])
def v(): print("v"); pulse_cell([1, 2, 3, 6])
def w(): print("w"); pulse_cell([2, 4, 5, 6])
def x(): print("x"); pulse_cell([1, 3, 4, 6])
def y(): print("y"); pulse_cell([1, 3, 4, 5, 6])
def z(): print("z"); pulse_cell([1, 3, 5, 6])


# ---------------------------
# Common UEB punctuation (single-cell unless noted):
# Based on UEB references — common signs used here:
# comma: dot2
# semicolon: dots2-3
# colon: dots2-5
# period (full stop): dots2-5-6
# question mark: dots2-3-6
# exclamation: dots2-3-5
# apostrophe: dot3
# hyphen (short): dots3-6
# slash (solidus): dots3-4  (common mapping)
# ellipsis: three period cells (pulse period 3x)
# double quotes (UEB uses certain one-cell and two-cell forms; common implementation below):
#   opening double quote: dots2-3-6
#   closing double quote: dots3-5-6
# parentheses normally are two-cell in UEB (open paren = dot5 then dots1-2-6),
# and close paren = dots3-5-6 then dot? (we implement a commonly used two-cell open/close)
# NOTE: UEB has many specifics; if you need a strict variant for any punctuation
# tell me which and I'll adjust.
# ---------------------------

def comma():
    print(",")
    pulse_cell([2])

def semicolon():
    print(";")
    pulse_cell([2, 3])

def colon():
    print(":")
    pulse_cell([2, 5])

def period():
    print(".")
    pulse_cell([2, 5, 6])

def question_mark():
    print("?")
    pulse_cell([2, 3, 6])

def exclamation():
    print("!")
    pulse_cell([2, 3, 5])

def apostrophe():
    print("'")
    pulse_cell([3])

def hyphen():
    print("-")
    pulse_cell([3, 6])

def solidus():  # forward slash '/'
    print("/")
    pulse_cell([3, 4])

def ellipsis():
    print("...")
    # UEB: ellipsis is three period cells
    period(); time.sleep(inter_cell_delay)
    period(); time.sleep(inter_cell_delay)
    period()

def open_double_quote():
    print('“')
    pulse_cell([2, 3, 6])  # common one-cell open double quote in many tables

def close_double_quote():
    print('”')
    pulse_cell([3, 5, 6])  # common one-cell close double quote in many tables

def open_single_quote():
    print('‘')
    # UEB single quote can be multi-cell; common single open: dot6 then dot236 (two-cell)
    # Some resources give single open as dot6 + dot236 — we implement as two pulses:
    pulse_cells_sequence([[6], [2, 3, 6]])

def close_single_quote():
    print('’')
    # UEB often uses dot3 for apostrophe (same as close single quote in some contexts),
    # But close single quote as a two-cell symbol can be [6] + [3,5,6] or similar.
    # We'll use the common close double-cell: [6], [3,5,6]
    pulse_cells_sequence([[6], [3, 5, 6]])

def open_paren():
    print("(")
    # common two-cell open paren in some references: dot5 then dots1-2-6
    pulse_cells_sequence([[5], [1, 2, 6]])

def close_paren():
    print(")")
    # common two-cell close paren: dot5 then dots3-5-6 (implementation choice)
    pulse_cells_sequence([[5], [3, 5, 6]])


# ---------------------------
# Dispatcher: call the correct function for a character
# This keeps to 'individual functions' style requested.
# ---------------------------
def outputChar(ch):
    """
    Output a character. Assumes lower-case letters unless a capital indicator
    is emitted before calling outputChar for an uppercase letter.
    For numbers, you may want to emit number_indicator() before printing the digit sequence.
    """
    if ch is None:
        return

    # digits: if you want automatic number indicator handling, do that outside this function
    if ch == 'a': a()
    elif ch == 'b': b()
    elif ch == 'c': c()
    elif ch == 'd': d()
    elif ch == 'e': e()
    elif ch == 'f': f()
    elif ch == 'g': g()
    elif ch == 'h': h()
    elif ch == 'i': i()
    elif ch == 'j': j()
    elif ch == 'k': k()
    elif ch == 'l': l()
    elif ch == 'm': m()
    elif ch == 'n': n()
    elif ch == 'o': o()
    elif ch == 'p': p()
    elif ch == 'q': q()
    elif ch == 'r': r()
    elif ch == 's': s()
    elif ch == 't': t()
    elif ch == 'u': u()
    elif ch == 'v': v()
    elif ch == 'w': w()
    elif ch == 'x': x()
    elif ch == 'y': y()
    elif ch == 'z': z()

    elif ch == '0': digit_0()
    elif ch == '1': digit_1()
    elif ch == '2': digit_2()
    elif ch == '3': digit_3()
    elif ch == '4': digit_4()
    elif ch == '5': digit_5()
    elif ch == '6': digit_6()
    elif ch == '7': digit_7()
    elif ch == '8': digit_8()
    elif ch == '9': digit_9()

    elif ch == ' ':  # space — just a pause
        print("<space>")
        time.sleep(letterUp)

    # punctuation
    elif ch == ',':
        comma()
    elif ch == ';':
        semicolon()
    elif ch == ':':
        colon()
    elif ch == '.':
        period()
    elif ch == '?':
        question_mark()
    elif ch == '!':
        exclamation()
    elif ch == "'":
        apostrophe()
    elif ch == '-':
        hyphen()
    elif ch == '/':
        solidus()
    elif ch == '"':
        # Use double quotes mapping (open/close handled simply here as single-cell choices)
        open_double_quote()
        # In a full translator you'd detect whether this is opening or closing
    elif ch == '(':
        open_paren()
    elif ch == ')':
        close_paren()
    else:
        print("Unknown char (not mapped):", repr(ch))


# ---------------------------
# Example: higher-level function to output a string,
# emitting number & capital indicators as needed (basic behavior)
# ---------------------------
def output_string_ueb(s):
    """
    Basic translator that:
    - Emits capital_indicator() before uppercase letters (single-capital)
    - Emits number_indicator() before a run of digits
    NOTE: UEB has more sophisticated rules (e.g., multi-letter capitals, terminators).
    This implements a simple, commonly useful behavior.
    """
    i = 0
    in_number_mode = False

    while i < len(s):
        ch = s[i]
        # handle newline/carriage returns
        if ch in '\r\n':
            i += 1
            continue

        # If digit encountered and not in number mode -> emit number sign
        if ch.isdigit():
            if not in_number_mode:
                number_indicator()
                in_number_mode = True
            outputChar(ch)
            # digits end when non-digit encountered
            j = i + 1
            if j < len(s) and not s[j].isdigit():
                in_number_mode = False
            i += 1
            time.sleep(letterInter)
            continue

        # handle uppercase letters: emit capital indicator first (single-letter)
        if ch.isalpha() and ch.isupper():
            capital_indicator()
            outputChar(ch.lower())
            i += 1
            time.sleep(letterInter)
            continue

        # normal char
        outputChar(ch)
        i += 1
        time.sleep(letterInter)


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
        def main():
            try:
                print("Braille solenoid driver (UEB). Ctrl-C to quit.")
                while True:
                    reset()
                    output = input("Enter text (q to quit): ")
                    if output.strip().lower() == 'q':
                        break
                    print("Sending:", output)
                    output_string_ueb(output)
                    # small pause before next input
                    time.sleep(0.2)

            except KeyboardInterrupt:
                print("\nInterrupted - exiting")

            finally:
                reset()
                GPIO.cleanup()

    if __name__ == "__main__":
        main()
        nextState = stprocessing
        
    else:
        print("Unknown state!")
        break

    currState = nextState
