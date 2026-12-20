"""
===============================================================================
ENGR 130000 Fall 2026

Program Description
This program can build resistor circuits from user input and calculate its equivalent resistance, the power dissipated through each resistor, current, and generate a results table. It is also able to create designs of two resistors to reach a target resistance which is input by the user. 

Assignment Information
    Assignment:     Project 4
    Author:         Aritro, dasgup32
    Team ID:        10

Contributor:    Name, login@purdue [repeat for each]
    My contributor(s) helped me:
    [ ] understand the assignment expectations without
        telling me how they will approach it.
    [ ] understand different ways to think about a solution
        without helping me plan my solution.
    [ ] think through the meaning of a specific error or
        bug present in my code without looking at my code.
    Note that if you helped somebody else with their code, you
    have to list that person as a contributor here as well.

Version 
01.0  py3_task1_template.py - original
    
ACADEMIC INTEGRITY STATEMENT
I have not used source code obtained from any other unauthorized
source, either modified or unmodified. Neither have I provided
access to my code to another. The project I am submitting
is my own original work.
===============================================================================
"""

import math
from getValid import get_valid_number

# Standard resistor power ratings in watts, smallest to largest
standard_ratings = [0.125, 0.25, 0.5, 1, 2]

# A circuit is a tree of tuples:
#   ("R", ohms, rating)      single resistor
#   ("S", [children])        series group
#   ("P", [children])        parallel group

# Asks the user to enter a group's contents. Calls itself for each nested
# group, so circuits can be nested to any depth.
def buildGroup(kind, depth):
    items = []
    indent = "  " * depth      # indent prompts so nesting is visible
    name = "series" if kind == "S" else "parallel"
    minimum = 2 if kind == "P" else 1      # a parallel group needs 2+ items
    while True:
        ans = input(f"{indent}[{name} group] Add resistor (R), series group (S), "
                    f"parallel group (P), or done (D)? ").strip().upper()
        if ans == 'R':
            ohms = get_valid_number(f"{indent}  Resistance (ohms): ")
            rating = get_valid_number(f"{indent}  Power rating (Watts): ")
            items.append(("R", ohms, rating))
        elif ans == 'S' or ans == 'P':
            items.append(buildGroup(ans, depth + 1))     # recursive call
        elif ans == 'D':
            if len(items) < minimum:
                print(f"{indent}Error. A {name} group needs at least {minimum} item(s).")
            else:
                return (kind, items)
        else:
            print("Error. Invalid input.")


# Recursively finds the equivalent resistance of a resistor or a group
def calcReq(node):
    tag = node[0]
    if tag == "R":
        return node[1]          # base case: a single resistor
    elif tag == "S":
        total = 0
        for child in node[1]:
            total += calcReq(child)         # series: resistances add
        return total
    else:
        inverse = 0
        for child in node[1]:
            inverse += 1.0 / calcReq(child)     # parallel: reciprocals add
        return 1.0 / inverse


def calcCurrent(vol, rEq):
    return vol / rEq


def calcPower(node, current, voltage, rows):
    # Passes current and voltage down the tree.
    # Series: children share the current. Parallel: children share the voltage.
    # Each resistor adds one (ohms, rating, power) row to the shared list.
    tag = node[0]
    if tag == "R":
        rows.append((node[1], node[2], current * voltage))
    elif tag == "S":
        for child in node[1]:
            calcPower(child, current, current * calcReq(child), rows)
    else:
        for child in node[1]:
            calcPower(child, voltage / calcReq(child), voltage, rows)
    return rows


def checkRating(rows):
    # A resistor is overloaded only if power is strictly greater than its rating
    status = []
    for ohms, rating, power in rows:
        if power > rating:
            status.append("OVERLOAD")
        else:
            status.append("OK")
    return status


def pickSuggestedRating(power):
    # Smallest standard rating that can handle the power
    for r in standard_ratings:
        if r >= power:
            return r
    return None         # power is above the largest standard rating


def verifyPower(rows, vol, current):
    # Sanity check: resistor powers must add up to the source power.
    # isclose is used because floats are only approximate.
    total = 0
    for ohms, rating, power in rows:
        total += power
    return math.isclose(total, vol * current, rel_tol=1e-9)


# Prints the summary, results table, overload warnings, and the power check
def printTable(vol, rEq, rows, status):
    current = calcCurrent(vol, rEq)
    print(f'\nSource voltage: {vol:.2f} V')
    print(f'Total resistance: {rEq:.2f} ohms')
    print(f'Total current: {current:.4f} A\n')
    print(f'{"Resistor":<10}{"Ohms":>10}{"Power (W)":>12}{"Rating (W)":>12}{"% Used":>10}{"Status":>11}')
    print("-" * 65)
    count = 0
    for i in range(len(rows)):
        ohms, rating, power = rows[i]
        percent_used = power / rating * 100
        print(f'R{i + 1:<9}{ohms:>10.1f}{power:>12.4f}{rating:>12.3f}{percent_used:>10.1f}{status[i]:>11}')
    print()
    for i in range(len(rows)):
        if status[i] == "OVERLOAD":
            count += 1
            suggested = pickSuggestedRating(rows[i][2])
            if suggested is None:
                print(f'WARNING: R{i + 1} exceeds its rating. Power is above the largest standard rating.')
            else:
                print(f'WARNING: R{i + 1} exceeds its rating. Suggested minimum: {suggested} W.')
    print(f'{count} of {len(rows)} resistors exceed their rating.')
    if verifyPower(rows, vol, current):
        print(f'Check passed: resistor powers sum to source power ({vol * current:.4f} W).')
    else:
        print('Warning: resistor powers do not sum to source power. Results may be wrong.')

# Runs the full analysis on a circuit tree (used by both modes)
def analyzeCircuit(vol, circuit):
    rEq = calcReq(circuit)
    if rEq <= 0:
        print("Error. Total resistance must be positive.")
        return
    current = calcCurrent(vol, rEq)
    rows = calcPower(circuit, current, vol, [])
    status = checkRating(rows)
    printTable(vol, rEq, rows, status)


# ---------- design mode ----------
DEFAULT_RATING = 0.25       # rating assumed for designed resistors
NUM_RESULTS = 5             # how many designs to show
MIN_TARGET = 1
MAX_TARGET = 1000000

def getTarget():
    while True:
        target = get_valid_number("Enter target resistance (ohms): ")
        if target < MIN_TARGET or target > MAX_TARGET:
            print(f"Error. Target must be between {MIN_TARGET} and {MAX_TARGET} ohms.")
        else:
            return target


# Builds the E12 values for the target's decade plus one decade above and below
def buildE12(target):
    e12 = []
    e12_base = [10, 12, 15, 18, 22, 27, 33, 39, 47, 56, 68, 82]
    decade = math.floor(math.log10(target)) - 1
    for i in range(decade - 1, decade + 2):
        for x in e12_base:
            e12.append(round(x * 10 ** i, 6))       # round removes float noise
    return e12


def parallelPair(a, b):
    return a * b / (a + b)


# Tries every single resistor and every series/parallel pair, then sorts
# the designs from smallest error to largest
def findDesigns(target, e12):
    # each design: (error %, number of parts, kind, a, b, resulting ohms)
    designs = []
    for a in e12:
        designs.append((abs(a - target) / target * 100, 1, "single", a, None, a))
    for i in range(len(e12)):
        for j in range(i, len(e12)):        # j starts at i so each pair is tried once
            a = e12[i]
            b = e12[j]
            total = a + b
            designs.append((abs(total - target) / target * 100, 2, "series", a, b, total))
            par = parallelPair(a, b)
            designs.append((abs(par - target) / target * 100, 2, "parallel", a, b, par))
    # sort by error, then by fewer parts to break ties
    designs.sort(key=lambda d: (round(d[0], 6), d[1]))
    return designs


# Turns a design into text like "56 + 120" or "180 || 6800"
def describe(design):
    kind = design[2]
    if kind == "single":
        return f"{design[3]:g}"
    elif kind == "series":
        return f"{design[3]:g} + {design[4]:g}"
    else:
        return f"{design[3]:g} || {design[4]:g}"


def printDesigns(designs, target):
    best = designs[0]
    if math.isclose(best[5], target, rel_tol=1e-9):
        print(f"\nExact match found: {describe(best)} = {best[5]:g} ohms")
    for d in designs:
        if d[1] == 1:       # first single-resistor design is the best single
            print(f"\nClosest single resistor: {describe(d)} ohms ({d[0]:.2f}% error)")
            break
    count = min(NUM_RESULTS, len(designs))
    print(f"\nTop {count} designs:")
    print(f'{"Rank":<6}{"Design":<20}{"Result (ohms)":>15}{"Error (%)":>12}{"Parts":>7}')
    print("-" * 60)
    for i in range(count):
        d = designs[i]
        print(f'{i + 1:<6}{describe(d):<20}{d[5]:>15.2f}{d[0]:>12.2f}{d[1]:>7}')
    return count


# Returns the list index of the chosen design, or None if the user declines
def chooseDesign(count):
    while True:
        ans = input(f"\nSend a design to analysis mode? Enter rank (1-{count}) or N for none: ").strip().upper()
        if ans == 'N':
            return None
        if ans.isdigit() and 1 <= int(ans) <= count:
            return int(ans) - 1         # ranks start at 1, list indexes at 0
        print("Error. Invalid input.")


# Converts a design into the circuit tree format that analysis mode uses
def designToCircuit(design):
    kind = design[2]
    a = ("R", design[3], DEFAULT_RATING)
    if kind == "single":
        return ("S", [a])
    b = ("R", design[4], DEFAULT_RATING)
    if kind == "series":
        return ("S", [a, b])
    return ("S", [("P", [a, b])])


# ---------- main program ----------
check = 1
while check == 1:
    mode = input("Select Analysis Mode(A) or Design Mode(D): ")
    mode = mode.strip().upper()
    if mode != 'A' and mode != 'D':
        print("Error. Invalid input.")
    else:
        check = 0

if mode == 'A':
    vol = get_valid_number("Enter source voltage(V): ")
    circuit = buildGroup("S", 0)        # the top level is always a series group
    analyzeCircuit(vol, circuit)

if mode == 'D':
    targetRes = getTarget()
    e12 = buildE12(targetRes)
    designs = findDesigns(targetRes, e12)
    shown = printDesigns(designs, targetRes)
    choice = chooseDesign(shown)
    if choice is not None:
        vol = get_valid_number("Enter source voltage(V): ")
        print(f"(Each resistor assumed to be rated {DEFAULT_RATING} W)")
        analyzeCircuit(vol, designToCircuit(designs[choice]))
