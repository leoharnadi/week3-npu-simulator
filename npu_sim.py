"""Mini NPU Simulator: classify 3x3 patterns (X, +) with MAC operations."""

SIZE = 3  # the grid is SIZE x SIZE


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
    print("[User input] Coming soon.")


def mode_analyze():
    """Mode 2: classify every array in data.json and save the results."""
    print()
    print("[Analyze data.json] Coming soon.")


def main():
    """Show the menu and run the chosen mode until the user chooses 0."""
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


if __name__ == "__main__":
    main()
