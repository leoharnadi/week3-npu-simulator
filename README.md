# Mini NPU Simulator

A Python program that classifies a 3×3 grid of 0s and 1s as an **X** or a **+**
using MAC (multiply-accumulate) operations. It uses only the standard library
(`json` and `os`).

## How It Works

The program compares each input with two reference patterns, called templates.
A 1 represents a filled cell and a 0 represents an empty cell.

```
X template      + template
1 0 1           0 1 0
0 1 0           1 1 1
1 0 1           0 1 0
```

To score an input against a template, each input cell is multiplied by the
template cell in the same position, and the products are added to a running
total. This multiply-then-accumulate step is the MAC operation, and a 3×3 grid
requires 9 of them per template.

```
score = Σ input[i][j] × template[i][j]
```

Because every cell is either 0 or 1, the score equals the number of filled
cells the input shares with the template. The template with the higher score
determines the result. When both scores are equal, the result is UNKNOWN.

## How to Run

Python 3.10 or later is required.

```bash
git clone https://github.com/leoharnadi/week3-npu-simulator.git
cd week3-npu-simulator
python3 npu_sim.py
```

On Windows, use `python npu_sim.py` instead.

| Option | Description |
|--------|-------------|
| 1. User input (3x3) | Enter a grid row by row. The program displays the scores and the result, then offers to save the grid to `data.json`. |
| 2. Analyze data.json | Classifies every grid in `data.json`, prints the results, and writes them to `result.json`. |
| 3. Show template list | Displays the templates currently in use. |
| 4. Extra templates (-, \|) | Enables or disables the `-` and `\|` templates. Disabled by default. |
| 5. Scoring | Switches between normal, penalty, and bipolar scoring. Normal by default. |
| 0. Exit | Ends the program. |

Options 3 to 5 belong to the bonus challenges described below.

### Input Validation

- Each row must contain exactly 3 values, and each value must be 0 or 1.
  An invalid row produces a message explaining the problem, and only that
  row is requested again.
- A saved name (id) cannot be empty or duplicate an id already in `data.json`.
- Any unavailable menu choice produces `Please choose 0 to 5.`
- Pressing Ctrl+C exits the program cleanly, without an error trace.

## Sample Runs

The following runs were recorded before the bonus features were added, so they
match the examples in the assignment. With the default settings the results are
unchanged. The current version differs only in its additional menu options, the
invalid-choice message (`Please choose 0 to 5.`), and the grid drawing that
Mode 1 prints after input.

Mode 1, with an intentional error in Row 2:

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

Mode 2, using the 6 example grids from the assignment:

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

Error handling for a missing `data.json`, an unavailable menu option, and
exiting. The menu printed before each `Select:` is omitted.

```
Select: 2
data.json not found.

Select: 9
Please choose 0, 1, or 2.

Select: 0
Exiting the program.
```

The final run that produced the `result.json` in this repository. It contains
the 6 example grids together with `p7` and `p8`, which were saved through Mode 1.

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

Both the X and + templates have 5 filled cells within the 3x3 grid. By completely
filling the grid, all of the cells of both templates are overlapping, producing
a score of 5 for each of them. Since both values are the same, UNKNOWN is returned.

## Bonus Challenges

### Grid Drawing

After a grid is entered in Mode 1, it is drawn with ■ for filled cells and □
for empty cells:

```
Row 3: 1 0 1

■ □ ■
□ ■ □
■ □ ■

[MAC score] X=5, +=1
```

### Additional Templates: `-` and `|`

Option 4 adds a horizontal line template and a vertical line template, both of
which can be viewed with option 3:

```
-          |
□ □ □      □ ■ □
■ ■ ■      □ ■ □
□ □ □      □ ■ □
```

Under normal scoring, however, these templates cannot win. A perfect horizontal
line is classified as UNKNOWN:

```
Horizontal line   X=1, +=3, -=3, |=1   -> UNKNOWN
```

The `-` shape lies entirely within the `+` shape, so a horizontal line overlaps
3 cells of each template and the scores tie. Normal MAC scoring rewards
overlapping cells but does not penalize missing ones, which means `+` always
scores at least as high as `-` or `|`.

### Penalty Templates

The assignment asks whether changing the empty template cells from 0 to −1
allows the all-1s grid to be classified. This corresponds to the `penalty`
setting in option 5, where a filled input cell in a position the template
leaves empty costs one point.

| Input | X | + | Result |
|-------|---|---|--------|
| Complete X | 5 | −3 | X |
| Complete + | −3 | 5 | + |
| X, bottom-right missing | 4 | −2 | X |
| + with an extra bottom-right cell | −2 | 4 | + |
| All 9 cells are 1 | 1 | 1 | UNKNOWN |

The all-1s grid remains UNKNOWN. Each template has 5 filled cells (+1 each) and
4 empty cells (−1 each), and an all-1s input covers all of them, so both scores
are 5 − 4 = 1.

The penalty also does not resolve the `-` and `|` issue. A horizontal line
does not cover any empty cell of `+`, so `+` receives no penalty and the scores
remain tied at 3.

### Bipolar Scoring

Because the penalty applies only to the template, a further variant was tested
in which the input's empty cells are also treated as −1 (the `bipolar`
setting). Each cell where the input and template agree adds 1, and each cell
where they disagree subtracts 1, so missing cells now lower a template's score.

| Input | X | + | - | \| | Result |
|-------|---|---|---|---|--------|
| Complete X | 9 | −7 | −3 | −3 | X |
| Complete + | −7 | 9 | 5 | 5 | + |
| X, bottom-right missing | 7 | −5 | −1 | −1 | X |
| + with an extra bottom-right cell | −5 | 7 | 3 | 3 | + |
| All 9 cells are 1 | 1 | 1 | −3 | −3 | UNKNOWN |
| Horizontal line | −3 | 5 | 9 | 1 | - |
| Vertical line | −3 | 5 | 1 | 9 | \| |

Bipolar scoring resolves the line issue: a horizontal line is missing 2 cells
of `+`, which lowers `+` to 5 while `-` reaches the maximum of 9.

The all-1s grid still produces UNKNOWN, which is the expected outcome. It
differs from X in 4 cells and from + in 4 cells, making it equally close to
both, so no scoring method can distinguish between them.

All bonus features are disabled by default. With the default settings, the
program produces exactly the results contained in this repository's
`result.json`.

## Files

```
week3-npu-simulator/
├── npu_sim.py      # Program source
├── data.json       # Input grids (6 examples + 2 saved through Mode 1)
├── result.json     # Mode 2 results for data.json
├── README.md
└── .gitignore
```

`data.json` stores the grids in a `patterns` list, each with an `id` and a `grid`:

```json
{
  "patterns": [
    {"id": "p1", "grid": [[1,0,1],[0,1,0],[1,0,1]]}
  ]
}
```

`result.json` stores one entry per grid in a `results` list. Valid grids
include their `scores`, while invalid grids include an `error` message instead:

```json
{
  "results": [
    {"id": "p1", "label": "X", "scores": {"X": 5, "+": 1}},
    {"id": "p6", "label": "INVALID", "error": "Not a 3x3 array"}
  ]
}
```

## Functions

| Function | Description |
|----------|-------------|
| `parse_row(text)` | Converts `"1 0 1"` into `[1, 0, 1]`, raising `ValueError` for an invalid row |
| `input_grid()` | Requests the 3 rows and returns the grid |
| `validate_grid(grid)` | Checks that a grid read from a file is 3×3 and contains only 0s and 1s |
| `mac_score(grid, template)` | Performs the MAC operation using nested loops, without `sum()` |
| `classify(grid)` | Returns the result and the scores, e.g. `("X", {"X": 5, "+": 1})` |
| `load_patterns(path)` | Reads the `patterns` list from a JSON file |
| `save_json(path, data)` | Writes JSON as UTF-8 with `indent=2` and `ensure_ascii=False` |
| `main()` | Runs the menu until 0 is selected |
| `draw_grid(grid)` | Draws a grid using ■ and □ |
| `active_templates()` | Returns the templates in use, based on options 4 and 5 |
| `to_signed(grid)` | Converts 0s to −1s for penalty and bipolar scoring |
