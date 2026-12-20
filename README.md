# Mini NPU Simulator

Classifies a 3×3 pattern of 0s and 1s as **X** or **+** using MAC
(multiply-accumulate) operations. Written in Python with only the standard
library (`json`, `os`).

## How It Works

Each input is compared with two reference patterns (templates).
1 is a filled cell, 0 is an empty cell.

```
X template      + template
1 0 1           0 1 0
0 1 0           1 1 1
1 0 1           0 1 0
```

For each template, the program multiplies the cells at the same position
and adds up the results. This is a **MAC operation** (multiply, then accumulate):

```
score = Σ input[i][j] × template[i][j]     (9 MAC operations per template)
```

The score counts how many filled cells overlap. The template with the higher
score is the result. If the scores are equal, the result is **UNKNOWN**.

This is the same idea an NPU uses: the template is the *weights*, the input
is the *data*, and the score is one neuron's output.

## How to Run

You need **Python 3.10 or higher**.

```bash
git clone https://github.com/leoharnadi/week3-npu-simulator.git
cd week3-npu-simulator
python3 npu_sim.py
```

On Windows, use `python npu_sim.py`.

| Menu | What it does |
|------|--------------|
| 1. User input (3x3) | Type a 3×3 array row by row. Shows the MAC scores and the result, then asks if you want to save it to `data.json`. |
| 2. Analyze data.json | Classifies every array in `data.json`, prints the results and saves them to `result.json`. |
| 0. Exit | Closes the program. |

**Input checks**

- A row must have exactly 3 values, and each value must be 0 or 1.
  A wrong row shows the reason, and only that row is asked again.
- Saved names (ids) cannot be empty or already used.
- Any other menu choice shows `Please choose 0, 1, or 2.`
- Ctrl+C never shows an error. The program just exits.

## Sample Runs

**Mode 1:** enter an array (Row 2 is wrong at first), see the result, and save it.

```
Select: 1

Enter the 3x3 array, 3 values per row (0 or 1, separated by spaces)
Row 1: 1 0 1
Row 2: 0 1
  Invalid input: Enter exactly 3 numbers. Please try again.
Row 2: 0 1 0
Row 3: 1 0 1

[MAC score] X=5, +=1
[Result] X
Save to data.json? (y/n): y
Name to save (id): my_x
Saved to data.json. (1 total)
```

**Mode 2:** analyze the 6 example arrays.

```
Select: 2

[Analyze data.json] 6 arrays
p1: X (X=5, +=1)
p2: + (X=1, +=5)
p3: X (X=4, +=1)
p4: + (X=2, +=5)
p5: UNKNOWN (X=5, +=5)
p6: INVALID (Not a 3x3 array)
Results saved to result.json.
```

**Error cases:** `data.json` is missing, an invalid menu choice, then exit.
(The menu is printed again before each `Select:`; it is left out here.)

```
Select: 2
data.json not found.

Select: 9
Please choose 0, 1, or 2.

Select: 0
Exiting the program.
```

**Final analysis:** the 6 example arrays plus 2 arrays saved with Mode 1
(`p7`, `p8`). This is the run that created the submitted `result.json`.

```
Select: 2

[Analyze data.json] 8 arrays
p1: X (X=5, +=1)
p2: + (X=1, +=5)
p3: X (X=4, +=1)
p4: + (X=2, +=5)
p5: UNKNOWN (X=5, +=5)
p6: INVALID (Not a 3x3 array)
p7: + (X=1, +=4)
p8: X (X=5, +=2)
Results saved to result.json.
```

## Why All 9 Cells Being 1 Gives UNKNOWN

Both the X and + template has 5 filled cells within the 3x3 grid. By completely
filling the grid, all of the cells of both templates are overlapping, producing
a score of 5 for each of them. Since both values are the same, UNKNOWN is returned.

## Files

```
week3-npu-simulator/
├── npu_sim.py        # The program
├── data.json         # Input arrays (6 examples + 2 saved with Mode 1)
├── result.json       # Results of analyzing data.json (Mode 2)
├── README.md
└── .gitignore
```

**`data.json`**: a list of arrays under `patterns`. Each has an `id` and a `grid`.

```json
{
  "patterns": [
    {"id": "p1", "grid": [[1,0,1],[0,1,0],[1,0,1]]}
  ]
}
```

**`result.json`**: one result per array under `results`. A valid array has
`scores`. An invalid array has `error` instead.

```json
{
  "results": [
    {"id": "p1", "label": "X", "scores": {"X": 5, "+": 1}},
    {"id": "p6", "label": "INVALID", "error": "Not a 3x3 array"}
  ]
}
```

## Functions

| Function | What it does |
|----------|--------------|
| `parse_row(text)` | Turns `"1 0 1"` into `[1, 0, 1]`. Raises `ValueError` for a wrong count or value. |
| `input_grid()` | Asks for Row 1–3 and returns a 3×3 list. Asks again for a wrong row. |
| `validate_grid(grid)` | Checks that an array from the file is 3×3 and only has 0 or 1. |
| `mac_score(grid, template)` | Multiplies and accumulates with nested loops (no `sum()`). |
| `classify(grid)` | Returns the result and scores, e.g. `("X", {"X": 5, "+": 1})`. |
| `load_patterns(path)` | Reads the `patterns` list from a JSON file. |
| `save_json(path, data)` | Saves JSON as UTF-8 with `indent=2` and `ensure_ascii=False`. |
| `main()` | Runs the menu until the user chooses 0. |
