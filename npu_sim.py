"""Mini NPU Simulator: classify 3x3 patterns (X, +) with MAC operations."""

SIZE = 3  # the grid is SIZE x SIZE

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

    result is the template name with the highest score ("X" or "+"),
    or "UNKNOWN" if more than one template shares the highest score.
    scores looks like {"X": 5, "+": 1}.
    """
    scores = {}
    for name, template in TEMPLATES.items():
        scores[name] = mac_score(grid, template)

    best = max(scores.values())
    winners = [name for name, score in scores.items() if score == best]
    result = winners[0] if len(winners) == 1 else "UNKNOWN"
    return result, scores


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
    print("0. Exit")


def mode_user_input():
    """Mode 1: enter a 3x3 array, show the MAC scores and result, optionally save."""
    print()
    print("Enter the 3x3 array, 3 values per row (0 or 1, separated by spaces)")
    grid = input_grid()

    result, scores = classify(grid)
    print()
    print(f"[MAC score] {format_scores(scores)}")
    print(f"[Result] {result}")


def mode_analyze():
    """Mode 2: classify every array in data.json and save the results."""
    print()
    print("[Analyze data.json] Coming soon.")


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
            elif choice == "0":
                print("Exiting the program.")
                break
            else:
                print("Please choose 0, 1, or 2.")
            print()
    except (KeyboardInterrupt, EOFError):
        print()
        print("Exiting the program.")


if __name__ == "__main__":
    main()
