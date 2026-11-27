"""Hack assembler: converts a .asm file into a .hack file.

Usage:   python assembler.py Box.asm
Extra feature (K = 65, K mod 3 = 2): warns if the same label is written twice.
"""
import sys

# comp field: a-bit followed by c1..c6
COMP = {
    "0": "0101010", "1": "0111111", "-1": "0111010",
    "D": "0001100", "A": "0110000", "M": "1110000",
    "!D": "0001101", "!A": "0110001", "!M": "1110001",
    "-D": "0001111", "-A": "0110011", "-M": "1110011",
    "D+1": "0011111", "A+1": "0110111", "M+1": "1110111",
    "D-1": "0001110", "A-1": "0110010", "M-1": "1110010",
    "D+A": "0000010", "D+M": "1000010",
    "D-A": "0010011", "D-M": "1010011",
    "A-D": "0000111", "M-D": "1000111",
    "D&A": "0000000", "D&M": "1000000",
    "D|A": "0010101", "D|M": "1010101",
}

JUMP = {
    "": "000", "JGT": "001", "JEQ": "010", "JGE": "011",
    "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111",
}

PREDEFINED = {"SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
              "SCREEN": 16384, "KBD": 24576}
for i in range(16):
    PREDEFINED["R" + str(i)] = i


def clean(line):
    """Remove the comment and all spaces from one line."""
    line = line.split("//")[0]
    return "".join(line.split())


def first_pass(lines, symbols):
    """Note the address of every label and keep only real instructions."""
    instructions = []          # list of (line number, text)
    label_lines = {}           # label -> line where it was first written
    for number, raw in enumerate(lines, start=1):
        line = clean(raw)
        if not line:
            continue
        if line.startswith("(") and line.endswith(")"):
            label = line[1:-1]
            if label in label_lines:
                # Extra feature: duplicate label warning (first one is kept)
                print(f"Warning: label ({label}) on line {number} was already "
                      f"written on line {label_lines[label]}")
            else:
                label_lines[label] = number
                symbols[label] = len(instructions)
        else:
            instructions.append((number, line))
    return instructions


def translate_c(line, number):
    """Translate a C-instruction dest=comp;jump into 16 bits."""
    dest, jump = "", ""
    if "=" in line:
        dest, line = line.split("=", 1)
    if ";" in line:
        line, jump = line.split(";", 1)
    if line not in COMP or jump not in JUMP or not set(dest) <= set("ADM"):
        sys.exit(f"Line {number}: invalid instruction")
    dest_bits = "".join("1" if r in dest else "0" for r in "ADM")
    return "111" + COMP[line] + dest_bits + JUMP[jump]


def second_pass(instructions, symbols):
    """Turn every instruction into 16 bits. New variables start at RAM 16."""
    next_address = 16
    output = []
    for number, line in instructions:
        if line.startswith("@"):
            value = line[1:]
            if value.isdigit():
                address = int(value)
            else:
                if value not in symbols:
                    symbols[value] = next_address
                    next_address += 1
                address = symbols[value]
            output.append("0" + format(address, "015b"))
        else:
            output.append(translate_c(line, number))
    return output


def assemble(lines):
    symbols = dict(PREDEFINED)
    instructions = first_pass(lines, symbols)
    return second_pass(instructions, symbols)


def main():
    if len(sys.argv) != 2 or not sys.argv[1].endswith(".asm"):
        sys.exit("Usage: python assembler.py Program.asm")
    source = sys.argv[1]
    with open(source) as f:
        code = assemble(f.readlines())
    target = source[:-4] + ".hack"
    with open(target, "w") as f:
        f.write("".join(bits + "\n" for bits in code))
    print(f"Done: {target} ({len(code)} instructions)")


if __name__ == "__main__":
    main()
