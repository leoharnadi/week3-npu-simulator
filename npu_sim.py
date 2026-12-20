"""Mini NPU Simulator: classify 3x3 patterns (X, +) with MAC operations."""

import json
import os

SIZE = 3  # the grid is SIZE x SIZE

# Files are kept next to this script, whatever folder the program is run from.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data.json")
RESULT_FILE = os.path.join(BASE_DIR, "result.json")

# Reference patterns (templates): 1 = filled cell, 0 = empty cell.
TEMPLATES = {
    "X": [
        [1, 0, 1],
        [0, 1, 0],
        [1, 0, 1],
    ],
    "+": [
        [0, 1, 0],
        [1, 1, 1],
        [0, 1, 0],
    ],
}

# Bonus templates, only used when turned on in the menu (option 4).
EXTRA_TEMPLATES = {
    "-": [
        [0, 0, 0],
        [1, 1, 1],
        [0, 0, 0],
    ],
    "|": [
        [0, 1, 0],
        [0, 1, 0],
        [0, 1, 0],
    ],
}

# Scoring modes (menu 5 cycles through them):
#   normal:  input 0/1, template 0/1  -> counts overlapping filled cells
#   penalty: input 0/1, template 1/-1 -> a filled input cell on an empty
#            template cell costs 1 point
#   bipolar: input 1/-1, template 1/-1 -> every matching cell is +1 and every
#            mismatch is -1, so missing cells also lower the score
SCORING_MODES = ("normal", "penalty", "bipolar")

# Menu toggles. A dict can be changed inside functions without "global".
settings = {"extra": False, "scoring": "normal"}


def to_signed(grid):
    """Return a copy of grid with 0 changed to -1 (1 stays 1)."""
    return [[1 if value == 1 else -1 for value in row] for row in grid]


def active_templates():
    """Return the templates in use.

    The 2 base ones, plus - and | if turned on. In penalty and bipolar
    scoring, every empty template cell is -1.
    """
    templates = dict(TEMPLATES)  # a copy, so TEMPLATES itself never changes
    if settings["extra"]:
        templates.update(EXTRA_TEMPLATES)
    if settings["scoring"] != "normal":
        templates = {name: to_signed(t) for name, t in templates.items()}
    return templates


# ---------- Level 1: 3x3 array input ----------

def parse_row(text):
    """Convert a line like "1 0 1" into a list of 3 integers.

    Raises ValueError("Enter exactly 3 numbers") if there are not 3 values,
    or ValueError("Enter only 0 or 1") if a value is not 0 or 1.
    """
    values = text.split()
    if len(values) != SIZE:
        raise ValueError("Enter exactly 3 numbers")
    for value in values:
        if value not in ("0", "1"):
            raise ValueError("Enter only 0 or 1")
    return [int(value) for value in values]


def input_grid():
    """Ask for Row 1 to Row 3 and return a 3x3 list.

    An invalid row shows the reason and is asked again; valid rows are kept.
    """
    grid = []
    for row_number in range(1, SIZE + 1):
        while True:
            text = input(f"Row {row_number}: ")
            try:
                grid.append(parse_row(text))
                break
            except ValueError as error:
                print(f"  Invalid input: {error}. Please try again.")
    return grid


# ---------- Level 2: MAC score and classification ----------

def validate_grid(grid):
    """Raise ValueError unless grid is 3 rows x 3 columns of 0 or 1.

    Used for arrays read from data.json, which may contain anything.
    """
    if not isinstance(grid, list) or len(grid) != SIZE:
        raise ValueError("Not a 3x3 array")
    for row in grid:
        if not isinstance(row, list) or len(row) != SIZE:
            raise ValueError("Not a 3x3 array")
        for value in row:
            # bool is a subclass of int (true == 1), and 1.0 == 1, so check the type.
            if isinstance(value, bool) or not isinstance(value, int) or value not in (0, 1):
                raise ValueError("Values must be 0 or 1")


def mac_score(grid, template):
    """Multiply the values at the same positions and accumulate them.

    One multiply + one add per cell: 9 MAC operations for a 3x3 grid.
    """
    score = 0  # the accumulator
    for i in range(SIZE):
        for j in range(SIZE):
            score += grid[i][j] * template[i][j]
    return score


def classify(grid):
    """Return (result, scores) for a valid grid.

    result is the name of the template with the highest score,
    or "UNKNOWN" if more than one template shares the highest score.
    scores looks like {"X": 5, "+": 1} (plus "-" and "|" if turned on).
    """
    if settings["scoring"] == "bipolar":
        grid = to_signed(grid)  # the input is also 1/-1

    scores = {}
    for name, template in active_templates().items():
        scores[name] = mac_score(grid, template)

    best = max(scores.values())
    winners = [name for name, score in scores.items() if score == best]
    result = winners[0] if len(winners) == 1 else "UNKNOWN"
    return result, scores


# ---------- Level 3: reading and writing JSON ----------

def load_patterns(path):
    """Read a JSON file and return its "patterns" list.

    Raises FileNotFoundError if the file is missing, ValueError if it is not
    valid JSON or has no "patterns" list, and OSError for other read errors.
    """
    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, dict) or not isinstance(data.get("patterns"), list):
        raise ValueError('no "patterns" list')
    return data["patterns"]


def save_json(path, data):
    """Save data as JSON (UTF-8, indent 2, non-ASCII text kept as is).

    Writes a temporary file first, then replaces the real file in one step,
    so a crash while writing never leaves a half-written file.
    Raises OSError if the file cannot be written.
    """
    temp_path = path + ".tmp"
    with open(temp_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)
    os.replace(temp_path, path)


def ask_yes_no(prompt):
    """Ask until the user enters y or n (any case). Return True for y."""
    while True:
        answer = input(prompt).strip().lower()
        if answer == "y":
            return True
        if answer == "n":
            return False
        print("  Please enter y or n.")


def ask_id(existing_ids):
    """Ask for a name (id) that is not empty and not already in existing_ids."""
    while True:
        pattern_id = input("Name to save (id): ").strip()
        if not pattern_id:
            print("  The name cannot be empty. Please try again.")
        elif pattern_id in existing_ids:
            print(f'  The name "{pattern_id}" already exists. Please try again.')
        else:
            return pattern_id


def save_pattern(grid):
    """Ask for a unique id, append the array to data.json and save it.

    Creates data.json if it is missing. If data.json exists but cannot be
    read, nothing is saved, so the existing file is never overwritten.
    """
    try:
        patterns = load_patterns(DATA_FILE)
    except FileNotFoundError:
        patterns = []
    except (OSError, ValueError) as error:
        print(f"data.json could not be read ({error}). The array was not saved.")
        return

    # Only text ids matter here; a hand-edited file may contain anything.
    existing_ids = {
        item["id"] for item in patterns
        if isinstance(item, dict) and isinstance(item.get("id"), str)
    }
    pattern_id = ask_id(existing_ids)
    patterns.append({"id": pattern_id, "grid": grid})
    try:
        save_json(DATA_FILE, {"patterns": patterns})
    except OSError as error:
        print(f"data.json could not be saved ({error}).")
        return
    print(f"Saved to data.json. ({len(patterns)} total)")


def analyze_pattern(item, position):
    """Classify one entry from data.json, print its line, and return its result.

    position (1, 2, ...) is used as the id ("#3") if the entry has no text id.
    An invalid entry gets the label "INVALID" and an error instead of scores.
    """
    has_id = isinstance(item, dict) and isinstance(item.get("id"), str) and item["id"]
    pattern_id = item["id"] if has_id else f"#{position}"

    try:
        if not isinstance(item, dict) or "grid" not in item:
            raise ValueError("Missing grid")
        validate_grid(item["grid"])
    except ValueError as error:
        print(f"{pattern_id}: INVALID ({error})")
        return {"id": pattern_id, "label": "INVALID", "error": str(error)}

    label, scores = classify(item["grid"])
    print(f"{pattern_id}: {label} ({format_scores(scores)})")
    return {"id": pattern_id, "label": label, "scores": scores}


def draw_grid(grid):
    """Print the grid with ■ for a filled cell (1) and □ for an empty cell (0)."""
    for row in grid:
        print(" ".join("■" if value == 1 else "□" for value in row))


def on_off(flag):
    """Return "ON" or "OFF" for a True/False setting."""
    return "ON" if flag else "OFF"


def print_numbers(grid):
    """Print the grid as numbers, right-aligned (for templates with -1)."""
    for row in grid:
        print(" ".join(f"{value:>2}" for value in row))


def show_templates():
    """Menu 3: show every template that is currently in use.

    Normal templates are drawn with ■ and □. In penalty and bipolar scoring
    the templates contain -1, so they are printed as numbers.
    """
    templates = active_templates()
    print()
    print(f"[Template list] {len(templates)} templates")
    for name, template in templates.items():
        print()
        print(name)
        if settings["scoring"] != "normal":
            print_numbers(template)
        else:
            draw_grid(template)


def toggle_extra():
    """Menu 4: turn the - and | templates on or off."""
    settings["extra"] = not settings["extra"]
    print(f"Extra templates (-, |) are now {on_off(settings['extra'])}.")


def next_scoring_mode():
    """Menu 5: switch to the next scoring mode (normal -> penalty -> bipolar)."""
    index = SCORING_MODES.index(settings["scoring"])
    settings["scoring"] = SCORING_MODES[(index + 1) % len(SCORING_MODES)]
    print(f"Scoring is now {settings['scoring']}.")


def format_scores(scores):
    """Format scores like "X=5, +=1"."""
    return ", ".join(f"{name}={score}" for name, score in scores.items())


# ---------- Level 4: menu ----------

def print_menu():
    """Print the main menu."""
    print("=== Mini NPU Simulator ===")
    print()
    print("[Select Mode]")
    print("1. User input (3x3)")
    print("2. Analyze data.json")
    print("3. Show template list")
    print(f"4. Extra templates (-, |): {on_off(settings['extra'])}")
    print(f"5. Scoring: {settings['scoring']} (normal / penalty / bipolar)")
    print("0. Exit")


def mode_user_input():
    """Mode 1: enter a 3x3 array, show the MAC scores and result, optionally save."""
    print()
    print("Enter the 3x3 array, 3 values per row (0 or 1, separated by spaces)")
    grid = input_grid()
    print()
    draw_grid(grid)

    result, scores = classify(grid)
    print()
    print(f"[MAC score] {format_scores(scores)}")
    print(f"[Result] {result}")

    if ask_yes_no("Save to data.json? (y/n): "):
        save_pattern(grid)


def mode_analyze():
    """Mode 2: classify every array in data.json and save the results.

    A missing or broken data.json prints a message and returns to the menu.
    Invalid arrays are recorded as INVALID and the rest are still processed.
    """
    try:
        patterns = load_patterns(DATA_FILE)
    except FileNotFoundError:
        print("data.json not found.")
        return
    except (OSError, ValueError) as error:
        print(f"data.json has an invalid format ({error}).")
        return

    print()
    noun = "array" if len(patterns) == 1 else "arrays"
    print(f"[Analyze data.json] {len(patterns)} {noun}")

    results = []
    for position, item in enumerate(patterns, start=1):
        results.append(analyze_pattern(item, position))

    try:
        save_json(RESULT_FILE, {"results": results})
    except OSError as error:
        print(f"result.json could not be saved ({error}).")
        return
    print("Results saved to result.json.")


def main():
    """Show the menu and run the chosen mode until the user chooses 0.

    Ctrl+C (KeyboardInterrupt) or a closed input stream (EOFError) also
    exits cleanly, so the program never stops with a traceback.
    """
    try:
        while True:
            print_menu()
            choice = input("Select: ").strip()

            if choice == "1":
                mode_user_input()
            elif choice == "2":
                mode_analyze()
            elif choice == "3":
                show_templates()
            elif choice == "4":
                toggle_extra()
            elif choice == "5":
                next_scoring_mode()
            elif choice == "0":
                print("Exiting the program.")
                break
            else:
                print("Please choose 0 to 5.")
            print()
    except (KeyboardInterrupt, EOFError):
        print()
        print("Exiting the program.")


if __name__ == "__main__":
    main()
