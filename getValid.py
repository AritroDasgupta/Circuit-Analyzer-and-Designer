"""
===============================================================================
ENGR 130000 Fall 2026

Program Description:
This files validates inputs.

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
def get_valid_number(prompt):
    while True:
        try:
            value = float(input(prompt))
        except ValueError:
            print("Error. Please enter a number.")
            continue
        if math.isnan(value) or math.isinf(value) or value <= 0:
            print("Error. Value must be a positive number.")
        else:
            return value