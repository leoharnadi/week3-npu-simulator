"""Mini NPU Simulator: classify 3x3 patterns (X, +) with MAC operations."""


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
