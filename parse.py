import re
import os

# patterns
# UNIT: allow both upper and lower case so N, Pa, J, W, Hz, etc. are recognized
NUM = r"^[+-]?(\d+(\.\d*)?|\.\d+)([eE][+\-]?\d+)?"
UNIT = r"^[a-zA-Z]+"

OP = r"^[\*/\^]"


def find_matching_close_paren(expr, start=0):
    """Find the position of the closing ')' that matches the '(' at expr[start]."""
    if start >= len(expr) or expr[start] != '(':
        return -1
    depth = 1
    i = start + 1
    while i < len(expr) and depth > 0:
        if expr[i] == '(':
            depth += 1
        elif expr[i] == ')':
            depth -= 1
        i += 1
    return i - 1 if depth == 0 else -1


def parse(expr):
    expr = expr.strip()
    parts = []
    while len(expr) > 0:
        match = None
        for reg in [NUM, UNIT, OP]:
            if m := re.match(reg, expr):
                match = m
                break
        if match:
            parts.append(expr[:match.end()])
            expr = expr[match.end():].strip()
        elif expr.startswith('('):
            close = find_matching_close_paren(expr, 0)
            if close == -1:
                print("ERROR: Unmatched parenthesis")
                return False
            inner = expr[1:close].strip()
            parts.append(parse(inner))
            if isinstance(parts[-1], bool) and not parts[-1]:
                return False
            expr = expr[close + 1:].strip()
        else:
            print("ERROR")
            return False

    return parts

INT = r"^[+-]?\d+([eE][+\-]?\d+)?$"

def readfile(filename='Unit_database.csv'):
    units = []
    properties = []
    script_dir = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(script_dir, filename)

    with open(path) as f:
        properties = f.readline().strip().split(',')
        for line in f:
            spline = line.split(',')
            unit = {}
            for i in range(len(properties)):
                item = spline[i].strip()
                if re.match(INT, item):
                    item = int(item)
                elif item.isnumeric():
                    item = float(item)
                elif item == '':
                    item = 0
                unit[properties[i]] = item
            units.append(unit)

    return properties, units


