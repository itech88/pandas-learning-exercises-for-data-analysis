"""
content/lessons.py
All 24 lesson definitions for the Pandas Learning Platform.

Each lesson dict:
  id            unique slug
  track         "foundations" | "intermediate" | "advanced"
  order         int, 1-based within platform (not per-track)
  title         display name
  dataset       which dataset is primarily used (informational)
  explanation   Markdown string shown above the editor
  starter_code  pre-filled code in the editor
  solution_code shown when student clicks "Show Solution"
  hints         list of strings, revealed one-by-one
  prelude       hidden code injected before student code (e.g. reset a copy)
  exercise      dict with prompt, solution, test_fn (lambda string)
"""

LESSONS = [
    # ─────────────────────────────────────────────────────────────────────────
    # TRACK 1 — FOUNDATIONS  (dataset: coffee)
    # ─────────────────────────────────────────────────────────────────────────
    {
        "id": "dataframe-anatomy",
        "track": "foundations",
        "order": 1,
        "title": "DataFrame Anatomy",
        "dataset": "coffee",
        "explanation": """## What is a DataFrame?

A **DataFrame** is pandas' core data structure — a 2-dimensional table with labeled rows and columns, like a spreadsheet in code.

The `coffee` dataset has 14 rows and 3 columns:

| Day | Coffee Type | Units Sold |
|-----|------------|------------|
| Monday | Espresso | 25 |
| Monday | Latte | 40 |
| … | … | … |

### Key inspection methods

```python
coffee.head()        # first 5 rows
coffee.tail(3)       # last 3 rows
coffee.shape         # (rows, columns) tuple
coffee.columns       # column names
coffee.dtypes        # data type of each column
coffee.info()        # compact summary with null counts
coffee.describe()    # numeric statistics
```

Run `coffee.head()` below to see the first 5 rows.""",
        "starter_code": "coffee.head()",
        "solution_code": "coffee.head()",
        "hints": [
            "Just type `coffee.head()` and press Run — no parentheses arguments needed.",
        ],
        "prelude": "",
        "exercise": {
            "prompt": "Print the **shape** of the coffee DataFrame, then display the last **3 rows** using `.tail()`. Put each on its own line.",
            "solution": "print(coffee.shape)\ncoffee.tail(3)",
            "test_fn": "lambda result: result is not None",
        },
    },
    {
        "id": "loading-data",
        "track": "foundations",
        "order": 2,
        "title": "Loading Data from Files",
        "dataset": "coffee / bios / results",
        "explanation": """## Reading Files into DataFrames

Pandas can read many file formats. The three you'll use most:

```python
# CSV — human-readable text
df = pd.read_csv("path/to/file.csv")

# Excel — multi-sheet spreadsheets
df = pd.read_excel("file.xlsx", sheet_name="Sheet1")

# Parquet — binary columnar format, much faster for large files
df = pd.read_parquet("file.parquet")
```

### Why Parquet?

The Olympic results data has **308,000 rows**:
- `results.csv` → 31.5 MB, ~2 seconds to load
- `results.parquet` → 4.7 MB, ~0.3 seconds to load

Same data, 7× smaller, 3× faster. Always prefer Parquet for large datasets.

In this platform all datasets are **pre-loaded** — you can use `coffee`, `bios`, `noc_regions`, and `results` directly without any `read_csv()` calls.

Try inspecting the results dataset:""",
        "starter_code": "results.info()",
        "solution_code": "results.info()",
        "hints": [
            "Just run `results.info()` — no file path needed, it's already loaded.",
            "After running info(), try `results.head()` to see the actual rows.",
        ],
        "prelude": "",
        "exercise": {
            "prompt": "Call `.info()` on `bios` to inspect its column names and types — `.info()` writes directly to the output panel, no `print()` needed. Then on a new line, return `results.head()` to preview the competition data as a table.",
            "solution": "bios.info()\nresults.head()",
            "test_fn": "lambda result: isinstance(result, __import__('pandas').DataFrame) and 'year' in result.columns",
        },
    },
    {
        "id": "loc-access",
        "track": "foundations",
        "order": 3,
        "title": "Accessing Rows with .loc",
        "dataset": "coffee",
        "explanation": """## Label-based access: `.loc`

`.loc` selects rows and columns **by label** (index value or column name).

```python
# Single row by index label
coffee.loc[0]

# Multiple rows
coffee.loc[0:3]           # rows 0, 1, 2, 3 (inclusive on both ends!)

# Specific columns
coffee.loc[0:3, "Day"]

# Multiple columns
coffee.loc[0:3, ["Day", "Units Sold"]]

# All rows, one column (same as coffee["Day"])
coffee.loc[:, "Day"]
```

> **Note**: `.loc` slices are **inclusive** on both ends — `0:3` gives rows 0, 1, 2, and 3.

Try selecting rows 2–5 with all columns:""",
        "starter_code": "coffee.loc[2:5]",
        "solution_code": "coffee.loc[2:5]",
        "hints": [
            "The syntax is `df.loc[row_selector, column_selector]`. The column part is optional.",
            "To get rows 2 through 5: `coffee.loc[2:5]`",
        ],
        "prelude": "",
        "exercise": {
            "prompt": "Select rows **4 through 8** from coffee, showing only the **'Coffee Type'** and **'Units Sold'** columns.",
            "solution": "coffee.loc[4:8, ['Coffee Type', 'Units Sold']]",
            "test_fn": "lambda result: isinstance(result, __import__('pandas').DataFrame) and list(result.columns) == ['Coffee Type', 'Units Sold'] and len(result) == 5",
        },
    },
    {
        "id": "iloc-access",
        "track": "foundations",
        "order": 4,
        "title": "Accessing Rows with .iloc",
        "dataset": "coffee",
        "explanation": """## Position-based access: `.iloc`

`.iloc` selects by **integer position** — like Python list indexing.

```python
# First row
coffee.iloc[0]

# Last row
coffee.iloc[-1]

# Rows 0, 1, 2 (exclusive end — like Python slicing)
coffee.iloc[0:3]

# First 3 rows, first 2 columns
coffee.iloc[0:3, 0:2]

# Every other row
coffee.iloc[::2]
```

> **Key difference from `.loc`**: `.iloc` slices are **exclusive** on the right end. `0:3` gives positions 0, 1, 2.

`.loc` vs `.iloc` at a glance:

| | `.loc` | `.iloc` |
|---|---|---|
| Based on | labels | positions |
| Slice end | inclusive | exclusive |
| Columns | by name | by number |

Try getting the last 4 rows using negative indexing:""",
        "starter_code": "coffee.iloc[-4:]",
        "solution_code": "coffee.iloc[-4:]",
        "hints": [
            "Negative indices count from the end: `-1` is last, `-4` is 4th from last.",
            "Use `coffee.iloc[-4:]` to get the last 4 rows.",
        ],
        "prelude": "",
        "exercise": {
            "prompt": "Use `.iloc` to select the **2nd and 3rd columns** (positions 1 and 2) for the **first 5 rows** of coffee.",
            "solution": "coffee.iloc[0:5, 1:3]",
            "test_fn": "lambda result: isinstance(result, __import__('pandas').DataFrame) and result.shape == (5, 2)",
        },
    },
    {
        "id": "setting-values",
        "track": "foundations",
        "order": 5,
        "title": "Setting Values & .at / .iat",
        "dataset": "coffee",
        "explanation": """## Modifying Cell Values

### Assigning with `.loc`
```python
coffee.loc[0, "Units Sold"] = 99
```

### Fast single-cell access: `.at` and `.iat`

When you need to read or write **one specific cell**, `.at` (label) and `.iat` (position) are faster than `.loc`/`.iloc`:

```python
# Read a single value by label
coffee.at[3, "Coffee Type"]    # → "Cappuccino"

# Write a single value by label
coffee.at[3, "Coffee Type"] = "Mocha"

# Read by integer position
coffee.iat[0, 2]               # row 0, col 2

# Write by integer position
coffee.iat[0, 2] = 50
```

`.at`/`.iat` are optimized for scalar access — use them when you know exactly which cell you want.

Try reading the value at row 5, column "Coffee Type":""",
        "starter_code": "coffee.at[5, 'Coffee Type']",
        "solution_code": "coffee.at[5, 'Coffee Type']",
        "hints": [
            "`.at[row_label, col_name]` returns a single scalar value.",
            "Column names are case-sensitive: 'Coffee Type' not 'coffee type'.",
        ],
        "prelude": "coffee = coffee.copy()",
        "exercise": {
            "prompt": "Use `.iat` to read the value at **row position 2, column position 1** (0-based). Just write the expression — the value displays automatically, no `print()` needed.",
            "solution": "coffee.iat[2, 1]",
            "test_fn": "lambda result: isinstance(result, str) and result != ''",
        },
    },
    {
        "id": "sorting",
        "track": "foundations",
        "order": 6,
        "title": "Sorting DataFrames",
        "dataset": "coffee",
        "explanation": """## Sorting with `sort_values()`

```python
# Sort by one column (ascending by default)
coffee.sort_values("Units Sold")

# Descending order
coffee.sort_values("Units Sold", ascending=False)

# Sort by multiple columns
coffee.sort_values(["Day", "Units Sold"], ascending=[True, False])

# Reset the index after sorting
coffee.sort_values("Units Sold").reset_index(drop=True)
```

### Sort by index

```python
coffee.sort_index()             # restore original row order
coffee.sort_index(ascending=False)
```

### Practical tip

`sort_values()` returns a **new** DataFrame — it doesn't modify the original. To keep the result, assign it:

```python
sorted_coffee = coffee.sort_values("Units Sold", ascending=False)
```

Try sorting by Units Sold descending to see the best-selling day/type:""",
        "starter_code": "coffee.sort_values('Units Sold', ascending=False)",
        "solution_code": "coffee.sort_values('Units Sold', ascending=False)",
        "hints": [
            "Pass `ascending=False` to flip the sort order.",
            "Column names must match exactly — 'Units Sold' with capital letters and a space.",
        ],
        "prelude": "",
        "exercise": {
            "prompt": "Sort coffee by **'Coffee Type'** ascending, then by **'Units Sold'** descending — both in a single `sort_values()` call. Show the result.",
            "solution": "coffee.sort_values(['Coffee Type', 'Units Sold'], ascending=[True, False])",
            "test_fn": "lambda result: isinstance(result, __import__('pandas').DataFrame) and len(result) == len(coffee)",
        },
    },

    # ─────────────────────────────────────────────────────────────────────────
    # TRACK 2 — INTERMEDIATE  (datasets: bios, noc_regions)
    # ─────────────────────────────────────────────────────────────────────────
    {
        "id": "boolean-filtering",
        "track": "intermediate",
        "order": 7,
        "title": "Boolean Filtering",
        "dataset": "bios",
        "explanation": """## Filtering Rows by Condition

The most common pandas operation. Pass a boolean Series as the row selector:

```python
# Athletes taller than 215 cm
bios.loc[bios["height_cm"] > 215]

# Shorthand (same result)
bios[bios["height_cm"] > 215]

# Multiple conditions — MUST wrap each in parentheses
bios[(bios["height_cm"] > 200) & (bios["weight_kg"] < 80)]

# OR condition
bios[(bios["born_country"] == "USA") | (bios["born_country"] == "GBR")]
```

### Common operators

| Operator | Meaning |
|---|---|
| `==` | equals |
| `!=` | not equals |
| `>`, `<` | greater/less than |
| `>=`, `<=` | greater/less than or equal |
| `&` | AND (use instead of `and`) |
| `&#124;` | OR (use instead of `or`) |
| `~` | NOT |

The `bios` dataset has **145,500** Olympic athletes. Let's find the giants:""",
        "starter_code": "bios[bios['height_cm'] > 215]",
        "solution_code": "bios.loc[bios['height_cm'] > 215, ['name', 'height_cm', 'born_country']]",
        "hints": [
            "Wrap conditions in parentheses when combining with & or |",
            "Use `.loc[condition, columns]` to filter rows AND select specific columns at once.",
        ],
        "prelude": "",
        "exercise": {
            "prompt": "Find athletes who weigh **more than 130 kg** AND were born in the **USA**. Show only `name`, `weight_kg`, and `born_country`.",
            "solution": "bios.loc[(bios['weight_kg'] > 130) & (bios['born_country'] == 'USA'), ['name', 'weight_kg', 'born_country']]",
            "test_fn": "lambda result: isinstance(result, __import__('pandas').DataFrame) and 'weight_kg' in result.columns and len(result) > 0",
        },
    },
    {
        "id": "string-filtering",
        "track": "intermediate",
        "order": 8,
        "title": "String Filtering",
        "dataset": "bios",
        "explanation": """## Filtering on Text with `.str`

Pandas exposes string methods via the `.str` accessor:

```python
# Contains substring (case-sensitive by default)
bios[bios["name"].str.contains("Ali")]

# Case-insensitive
bios[bios["name"].str.contains("ali", case=False)]

# Starts with
bios[bios["born_country"].str.startswith("G")]

# Exact match for multiple values
bios[bios["born_country"].isin(["USA", "GBR", "AUS"])]

# Regex — names with exactly 2 capital letters at the start
bios[bios["name"].str.match(r"^[A-Z]{2}")]

# Negate with ~
bios[~bios["born_country"].str.startswith("A")]
```

### Handling NaN in string columns

`.str.contains()` returns `NaN` for missing values, which causes issues. Add `na=False`:

```python
bios[bios["name"].str.contains("Smith", na=False)]
```

Find all athletes named "Ali":""",
        "starter_code": "bios[bios['name'].str.contains('Ali', na=False)]",
        "solution_code": "bios[bios['name'].str.contains('Ali', na=False)]",
        "hints": [
            "Use `str.contains('text', na=False)` to skip NaN values.",
            "Add `case=False` to make the search case-insensitive.",
        ],
        "prelude": "",
        "exercise": {
            "prompt": "Find all athletes born in countries that **start with 'C'**, using `.str.startswith()`. Return a DataFrame showing only `name` and `born_country` — the output table will tell you how many rows matched.",
            "solution": "bios[bios['born_country'].str.startswith('C', na=False)][['name', 'born_country']]",
            "test_fn": "lambda result: isinstance(result, __import__('pandas').DataFrame) and 'born_country' in result.columns and len(result) > 0",
        },
    },
    {
        "id": "query-api",
        "track": "intermediate",
        "order": 9,
        "title": "The Query API",
        "dataset": "bios",
        "explanation": """## Readable Filters with `.query()`

`.query()` lets you filter with a SQL-like string instead of chained bracket conditions:

```python
# Boolean indexing (verbose)
bios[(bios["height_cm"] > 200) & (bios["born_country"] == "USA")]

# Same thing with .query() (clean)
bios.query("height_cm > 200 and born_country == 'USA'")
```

### Query syntax rules

```python
# Use 'and', 'or', 'not' (not &, |, ~)
bios.query("height_cm > 200 and weight_kg < 80")

# String values in single quotes
bios.query("born_country == 'USA'")

# Reference a Python variable with @
min_height = 210
bios.query("height_cm > @min_height")

# 'in' operator
bios.query("born_country in ['USA', 'GBR', 'AUS']")
```

`.query()` is especially readable for multi-condition filters. Try it:""",
        "starter_code": "bios.query(\"height_cm > 200 and born_country == 'USA'\")",
        "solution_code": "bios.query(\"height_cm > 200 and born_country == 'USA'\")",
        "hints": [
            "String values inside .query() must be in single quotes.",
            "Use 'and'/'or' inside the query string, not & or |",
        ],
        "prelude": "",
        "exercise": {
            "prompt": "Use `.query()` to find athletes from **'GBR'** who are **taller than 190 cm** OR **heavier than 100 kg**. Show `name`, `height_cm`, `weight_kg`.",
            "solution": "bios.query(\"born_country == 'GBR' and (height_cm > 190 or weight_kg > 100)\")[['name','height_cm','weight_kg']]",
            "test_fn": "lambda result: isinstance(result, __import__('pandas').DataFrame) and len(result) > 0",
        },
    },
    {
        "id": "adding-removing-columns",
        "track": "intermediate",
        "order": 10,
        "title": "Adding & Removing Columns",
        "dataset": "bios",
        "explanation": """## Manipulating Columns

### Adding columns

```python
# Simple assignment
bios["bmi"] = bios["weight_kg"] / (bios["height_cm"] / 100) ** 2

# Conditional column with np.where
bios["tall"] = np.where(bios["height_cm"] > 190, "Tall", "Normal")

# Multiple conditions with np.select
conditions = [bios["height_cm"] > 200, bios["height_cm"] > 180]
choices    = ["Very Tall", "Tall"]
bios["height_cat"] = np.select(conditions, choices, default="Average")
```

### Renaming columns

```python
bios.rename(columns={"born_country": "country", "born_city": "city"})
```

### Removing columns

```python
bios.drop(columns=["died_date"])
bios.drop(columns=["died_date", "born_region"])
```

### Reordering columns

```python
cols = ["name", "born_country", "height_cm", "weight_kg"]
bios[cols]
```

Add a BMI column to bios:""",
        "starter_code": "bios_with_bmi = bios.copy()\nbios_with_bmi['bmi'] = bios_with_bmi['weight_kg'] / (bios_with_bmi['height_cm'] / 100) ** 2\nbios_with_bmi[['name', 'height_cm', 'weight_kg', 'bmi']].head(10)",
        "solution_code": "bios_with_bmi = bios.copy()\nbios_with_bmi['bmi'] = bios_with_bmi['weight_kg'] / (bios_with_bmi['height_cm'] / 100) ** 2\nbios_with_bmi[['name', 'height_cm', 'weight_kg', 'bmi']].head(10)",
        "hints": [
            "Create a copy first with `.copy()` so you don't modify the shared bios DataFrame.",
            "BMI = weight_kg / (height_m)^2, where height_m = height_cm / 100",
        ],
        "prelude": "",
        "exercise": {
            "prompt": "Add a column `'height_cat'` to a copy of bios using `np.where`: **'Tall'** if height_cm > 190, otherwise **'Average'**. Show the value counts of `height_cat`.",
            "solution": "b = bios.copy()\nb['height_cat'] = np.where(b['height_cm'] > 190, 'Tall', 'Average')\nb['height_cat'].value_counts()",
            "test_fn": "lambda result: result is not None",
        },
    },
    {
        "id": "string-operations",
        "track": "intermediate",
        "order": 11,
        "title": "String Operations",
        "dataset": "bios",
        "explanation": """## Transforming Text with `.str`

The `.str` accessor gives you vectorized string methods that work on entire columns:

```python
# Split a string column
bios["name"].str.split(" ")

# Get first element after split
bios["name"].str.split(" ").str[0]       # first name
bios["name"].str.split(" ").str[-1]      # last name

# Strip whitespace
bios["born_city"].str.strip()

# Uppercase / lowercase
bios["born_country"].str.upper()
bios["born_country"].str.lower()

# Replace text
bios["born_country"].str.replace("USA", "United States")

# String length
bios["name"].str.len()

# Extract with regex
bios["name"].str.extract(r"(\\w+)$")    # last word
```

Let's extract first names from the `name` column:""",
        "starter_code": "bios['first_name'] = bios['name'].str.split(' ').str[0]\nbios[['name', 'first_name']].head(10)",
        "solution_code": "bios['first_name'] = bios['name'].str.split(' ').str[0]\nbios[['name', 'first_name']].head(10)",
        "hints": [
            "`.str.split(' ')` returns a Series of lists. Chain another `.str[0]` to get the first element.",
            "`.str[-1]` gets the last element after splitting.",
        ],
        "prelude": "bios = bios.copy()",
        "exercise": {
            "prompt": "Create a new column `'last_name'` by splitting the `name` column on spaces and taking the **last** element. Show `name` and `last_name` for the first 10 rows.",
            "solution": "bios['last_name'] = bios['name'].str.split(' ').str[-1]\nbios[['name', 'last_name']].head(10)",
            "test_fn": "lambda result: isinstance(result, __import__('pandas').DataFrame) and 'last_name' in result.columns",
        },
    },
    {
        "id": "datetime-operations",
        "track": "intermediate",
        "order": 12,
        "title": "Datetime Operations",
        "dataset": "bios",
        "explanation": """## Working with Dates

Dates stored as strings need to be converted before you can do math on them:

```python
# Convert a string column to datetime
bios["born_date"] = pd.to_datetime(bios["born_date"], errors="coerce")
# errors="coerce" turns unparseable dates into NaT (Not a Time) instead of crashing
```

Once a column is datetime dtype, the `.dt` accessor unlocks date components:

```python
bios["born_date"].dt.year      # birth year as int
bios["born_date"].dt.month     # 1-12
bios["born_date"].dt.day       # 1-31
bios["born_date"].dt.weekday   # 0=Monday, 6=Sunday
bios["born_date"].dt.date      # just the date part
```

### Calculating age / durations

```python
import pandas as pd

bios["born_date"] = pd.to_datetime(bios["born_date"], errors="coerce")
today = pd.Timestamp("today")
bios["age"] = (today - bios["born_date"]).dt.days // 365
```

Convert born_date and extract the birth year:""",
        "starter_code": "bios['born_date'] = pd.to_datetime(bios['born_date'], errors='coerce')\nbios['birth_year'] = bios['born_date'].dt.year\nbios[['name', 'born_date', 'birth_year']].head(10)",
        "solution_code": "bios['born_date'] = pd.to_datetime(bios['born_date'], errors='coerce')\nbios['birth_year'] = bios['born_date'].dt.year\nbios[['name', 'born_date', 'birth_year']].head(10)",
        "hints": [
            "Always use `errors='coerce'` with messy date data — it prevents crashes.",
            "After converting, use `.dt.year` to extract the year as integers.",
        ],
        "prelude": "bios = bios.copy()",
        "exercise": {
            "prompt": "Convert `born_date` to datetime, then find the **10 oldest athletes** by sorting by `born_date` ascending. Show `name` and `born_date`.",
            "solution": "bios['born_date'] = pd.to_datetime(bios['born_date'], errors='coerce')\nbios[['name','born_date']].sort_values('born_date').head(10)",
            "test_fn": "lambda result: isinstance(result, __import__('pandas').DataFrame) and 'born_date' in result.columns and len(result) == 10",
        },
    },
    {
        "id": "apply-lambda",
        "track": "intermediate",
        "order": 13,
        "title": "Apply & Lambda Functions",
        "dataset": "bios",
        "explanation": """## Custom Transformations with `apply()`

When a built-in method doesn't exist, `apply()` runs any function across rows or columns:

```python
# Apply to a single column (Series)
bios["height_cm"].apply(lambda x: x / 100)    # convert to meters

# Apply a named function
def height_category(h):
    if h > 200: return "Giant"
    if h > 185: return "Tall"
    return "Average"

bios["height_cm"].apply(height_category)
```

### Row-wise apply with `axis=1`

```python
# Access multiple columns per row
def bmi(row):
    if pd.isna(row["height_cm"]) or pd.isna(row["weight_kg"]):
        return None
    return row["weight_kg"] / (row["height_cm"] / 100) ** 2

bios["bmi"] = bios.apply(bmi, axis=1)
```

> **Performance note**: `apply()` is slower than built-in vectorized operations like `+`, `*`, `np.where`. Use it only when no vectorized alternative exists.

Try categorizing athletes by height:""",
        "starter_code": """def height_cat(h):
    if pd.isna(h): return 'Unknown'
    if h > 200:    return 'Giant'
    if h > 185:    return 'Tall'
    return 'Average'

bios['height_cat'] = bios['height_cm'].apply(height_cat)
bios['height_cat'].value_counts()""",
        "solution_code": """def height_cat(h):
    if pd.isna(h): return 'Unknown'
    if h > 200:    return 'Giant'
    if h > 185:    return 'Tall'
    return 'Average'

bios['height_cat'] = bios['height_cm'].apply(height_cat)
bios['height_cat'].value_counts()""",
        "hints": [
            "Define the function first, then pass it to `.apply()` without calling it (no parentheses after the function name).",
            "Always handle NaN: `if pd.isna(value): return 'Unknown'`",
        ],
        "prelude": "bios = bios.copy()",
        "exercise": {
            "prompt": "Use `apply(axis=1)` to create a column `'profile'` that concatenates each athlete's `name` and `born_country` like `'Usain Bolt (JAM)'`. Show the first 10 rows of `name` and `profile`.",
            "solution": "bios['profile'] = bios.apply(lambda row: f\"{row['name']} ({row['born_country']})\", axis=1)\nbios[['name', 'profile']].head(10)",
            "test_fn": "lambda result: isinstance(result, __import__('pandas').DataFrame) and 'profile' in result.columns",
        },
    },

    # ─────────────────────────────────────────────────────────────────────────
    # TRACK 3 — ADVANCED  (datasets: bios, noc_regions, results)
    # ─────────────────────────────────────────────────────────────────────────
    {
        "id": "merge-join",
        "track": "advanced",
        "order": 14,
        "title": "Merging DataFrames (Joins)",
        "dataset": "bios + noc_regions",
        "explanation": """## Combining Tables with `pd.merge()`

Merging is the pandas equivalent of SQL JOIN — combine two DataFrames on a shared key.

```python
# Inner join (only rows that match in both)
pd.merge(bios, noc_regions, left_on="NOC", right_on="NOC")

# Left join (keep all rows from the left DataFrame)
pd.merge(bios, noc_regions, on="NOC", how="left")

# Right join, outer join
pd.merge(df1, df2, on="key", how="right")
pd.merge(df1, df2, on="key", how="outer")
```

### Join types

| `how=` | Keeps |
|---|---|
| `"inner"` (default) | Only rows with a match in **both** |
| `"left"` | All rows from left, matched rows from right |
| `"right"` | All rows from right, matched rows from left |
| `"outer"` | All rows from **both**, NaN where no match |

Join bios with noc_regions to get the full country name:""",
        "starter_code": "pd.merge(bios, noc_regions, on='NOC', how='left').head(10)",
        "solution_code": "pd.merge(bios, noc_regions, on='NOC', how='left')[['name', 'NOC', 'region']].head(10)",
        "hints": [
            "Both DataFrames have a 'NOC' column — use `on='NOC'` to join on it.",
            "Use `how='left'` to keep all athletes even if their NOC code isn't in noc_regions.",
        ],
        "prelude": "",
        "exercise": {
            "prompt": "Merge `bios` with `noc_regions` (left join on 'NOC'). Then find the **top 10 regions** by athlete count using `.value_counts()` on the merged `region` column.",
            "solution": "merged = pd.merge(bios, noc_regions, on='NOC', how='left')\nmerged['region'].value_counts().head(10)",
            "test_fn": "lambda result: result is not None and len(result) == 10",
        },
    },
    {
        "id": "concat",
        "track": "advanced",
        "order": 15,
        "title": "Concatenating DataFrames",
        "dataset": "bios",
        "explanation": """## Stacking DataFrames with `pd.concat()`

`pd.concat()` stacks DataFrames vertically (rows) or horizontally (columns):

```python
# Split bios into two halves, then recombine
half = len(bios) // 2
top    = bios.iloc[:half]
bottom = bios.iloc[half:]

# Stack vertically (default axis=0)
pd.concat([top, bottom])

# Reset index so row numbers are continuous
pd.concat([top, bottom], ignore_index=True)

# Stack horizontally (columns)
pd.concat([df1, df2], axis=1)
```

### concat vs merge

- **concat**: combines DataFrames that have the same structure (same columns, more rows)
- **merge**: combines DataFrames that share a key column (like a JOIN)

### Common use case: filter + combine

```python
usa   = bios[bios["born_country"] == "USA"]
gbr   = bios[bios["born_country"] == "GBR"]
combined = pd.concat([usa, gbr], ignore_index=True)
```

Try filtering two countries and combining them:""",
        "starter_code": "usa = bios[bios['born_country'] == 'USA']\ngbr = bios[bios['born_country'] == 'GBR']\ncombined = pd.concat([usa, gbr], ignore_index=True)\nprint(combined.shape)\ncombined.head()",
        "solution_code": "usa = bios[bios['born_country'] == 'USA']\ngbr = bios[bios['born_country'] == 'GBR']\ncombined = pd.concat([usa, gbr], ignore_index=True)\nprint(combined.shape)\ncombined.head()",
        "hints": [
            "Pass a list of DataFrames to pd.concat(). Use ignore_index=True to get clean 0-based row numbers.",
            "combined.shape will show total rows = USA rows + GBR rows.",
        ],
        "prelude": "",
        "exercise": {
            "prompt": "Create subsets of `bios` for athletes from **'CHN'**, **'JPN'**, and **'KOR'**. Concatenate them with `ignore_index=True`. Print the shape and show the `born_country` value counts.",
            "solution": "subset = pd.concat([bios[bios['born_country']==c] for c in ['CHN','JPN','KOR']], ignore_index=True)\nprint(subset.shape)\nsubset['born_country'].value_counts()",
            "test_fn": "lambda result: result is not None",
        },
    },
    {
        "id": "complex-merge",
        "track": "advanced",
        "order": 16,
        "title": "Multi-table Merge",
        "dataset": "results + bios + noc_regions",
        "explanation": """## Chaining Multiple Joins

Real analysis often requires joining 3+ tables. Chain `pd.merge()` calls:

```python
# Step 1: results + bios (on athlete_id)
results_bios = pd.merge(results, bios, on="athlete_id", how="left")

# Step 2: add country names (on NOC)
full = pd.merge(results_bios, noc_regions, on="NOC", how="left")
```

The `results` dataset has **308,000** competition records. After joining with `bios`, each row will also carry height, weight, birth country, etc.

> This is what real sports analytics looks like — combining event results with athlete profiles and country metadata in a single query.

Let's build the full joined dataset and find which countries won the most gold medals:""",
        "starter_code": """# Join results → bios → noc_regions
full = pd.merge(results, bios, on='athlete_id', how='left')
full = pd.merge(full, noc_regions, on='NOC', how='left')

# Gold medals by region
golds = full[full['medal'] == 'Gold']
golds['region'].value_counts().head(15)""",
        "solution_code": """full = pd.merge(results, bios, on='athlete_id', how='left')
full = pd.merge(full, noc_regions, on='NOC', how='left')
golds = full[full['medal'] == 'Gold']
golds['region'].value_counts().head(15)""",
        "hints": [
            "Chain two pd.merge() calls: first join results+bios, then join the result with noc_regions.",
            "Filter to gold medals with `full[full['medal'] == 'Gold']`.",
        ],
        "prelude": "",
        "exercise": {
            "prompt": "Using the full join, find the **top 10 disciplines** (the `discipline` column in results) by **total medal count** (Gold + Silver + Bronze). A medal is any row where `medal` is not NaN.",
            "solution": "full = pd.merge(results, bios, on='athlete_id', how='left')\nmedals = full[full['medal'].notna()]\nmedals['discipline'].value_counts().head(10)",
            "test_fn": "lambda result: result is not None and len(result) == 10",
        },
    },
    {
        "id": "null-handling",
        "track": "advanced",
        "order": 17,
        "title": "Handling Null Values",
        "dataset": "bios",
        "explanation": """## Working with Missing Data

Missing data in pandas is represented as `NaN` (Not a Number) or `NaT` (for dates).

### Detecting nulls

```python
bios.isnull().sum()          # null count per column
bios.notnull().sum()         # non-null count
bios[bios["height_cm"].isna()]   # rows where height is missing
```

### Removing nulls

```python
bios.dropna()                         # drop rows with ANY null
bios.dropna(subset=["height_cm"])     # only drop if height is null
bios.dropna(thresh=8)                 # keep rows with at least 8 non-null values
```

### Filling nulls

```python
bios["height_cm"].fillna(0)                         # fill with constant
bios["height_cm"].fillna(bios["height_cm"].mean())  # fill with mean
bios["height_cm"].fillna(method="ffill")             # forward fill
bios["height_cm"].interpolate()                      # linear interpolation
```

Check how many nulls bios has per column:""",
        "starter_code": "bios.isnull().sum().sort_values(ascending=False)",
        "solution_code": "bios.isnull().sum().sort_values(ascending=False)",
        "hints": [
            "`.isnull().sum()` counts True values (nulls) per column.",
            "Chain `.sort_values(ascending=False)` to see which columns have the most missing data first.",
        ],
        "prelude": "",
        "exercise": {
            "prompt": "Create a copy of bios. Fill missing `height_cm` values with the **column mean** (rounded to 1 decimal). Fill missing `weight_kg` with **0**. Return the null counts for both columns — the table will confirm both are now zero.",
            "solution": "b = bios.copy()\nb['height_cm'] = b['height_cm'].fillna(round(b['height_cm'].mean(), 1))\nb['weight_kg'] = b['weight_kg'].fillna(0)\nb[['height_cm', 'weight_kg']].isnull().sum()",
            "test_fn": "lambda result: True",
        },
    },
    {
        "id": "aggregation",
        "track": "advanced",
        "order": 18,
        "title": "Value Counts & Aggregation",
        "dataset": "bios",
        "explanation": """## Summarizing Data

### `value_counts()`

The fastest way to count occurrences:

```python
bios["born_country"].value_counts()           # count per country
bios["born_country"].value_counts(normalize=True)  # as proportions
bios["born_country"].value_counts().head(10)  # top 10
```

### Basic aggregations

```python
bios["height_cm"].mean()
bios["height_cm"].median()
bios["height_cm"].std()
bios["height_cm"].min()
bios["height_cm"].max()
bios["height_cm"].quantile(0.95)   # 95th percentile
```

### `describe()` — all at once

```python
bios[["height_cm", "weight_kg"]].describe()
```

### Aggregating after filtering

```python
# Average height of athletes taller than 180
bios[bios["height_cm"] > 180]["height_cm"].mean()
```

Find which countries produced the most Olympic athletes:""",
        "starter_code": "bios['born_country'].value_counts().head(15)",
        "solution_code": "bios['born_country'].value_counts().head(15)",
        "hints": [
            "`.value_counts()` counts each unique value and sorts by count descending.",
            "Chain `.head(15)` to limit to the top 15.",
        ],
        "prelude": "",
        "exercise": {
            "prompt": "Find the **mean** and **median** height_cm for athletes, grouped separately for those with a known height (not null). Also find the **95th percentile** height. Print all three values.",
            "solution": "known = bios['height_cm'].dropna()\nprint('Mean:', round(known.mean(), 2))\nprint('Median:', known.median())\nprint('95th percentile:', known.quantile(0.95))",
            "test_fn": "lambda result: True",
        },
    },
    {
        "id": "groupby",
        "track": "advanced",
        "order": 19,
        "title": "GroupBy Operations",
        "dataset": "coffee / bios",
        "explanation": """## Split-Apply-Combine with `groupby()`

`groupby()` is pandas' most powerful aggregation tool. It groups rows by one or more columns, then applies an aggregation function to each group.

```python
# Total units sold per coffee type
coffee.groupby("Coffee Type")["Units Sold"].sum()

# Multiple aggregations at once
coffee.groupby("Coffee Type")["Units Sold"].agg(["sum", "mean", "count"])

# Group by multiple columns
coffee.groupby(["Day", "Coffee Type"])["Units Sold"].sum()

# Custom aggregations with a dict
bios.groupby("born_country").agg(
    athlete_count=("name", "count"),
    avg_height=("height_cm", "mean"),
    avg_weight=("weight_kg", "mean"),
)
```

### Reset the index after groupby

By default, the group keys become the index. Add `.reset_index()` to get a regular DataFrame:

```python
coffee.groupby("Coffee Type")["Units Sold"].sum().reset_index()
```

Find total units sold per coffee type:""",
        "starter_code": "coffee.groupby('Coffee Type')['Units Sold'].sum().reset_index()",
        "solution_code": "coffee.groupby('Coffee Type')['Units Sold'].agg(['sum', 'mean', 'count']).reset_index()",
        "hints": [
            "Pass a list to `.agg()` to get multiple statistics at once: `.agg(['sum', 'mean'])`",
            "Use `.reset_index()` to convert the group keys back into regular columns.",
        ],
        "prelude": "",
        "exercise": {
            "prompt": "Using `bios`, group by `born_country` and compute: **athlete count** (use 'count' on 'name'), **mean height_cm**, **mean weight_kg**. Show the top 10 countries by athlete count.",
            "solution": "bios.groupby('born_country').agg(count=('name','count'), avg_height=('height_cm','mean'), avg_weight=('weight_kg','mean')).sort_values('count', ascending=False).head(10)",
            "test_fn": "lambda result: isinstance(result, __import__('pandas').DataFrame) and 'count' in result.columns and len(result) == 10",
        },
    },
    {
        "id": "pivot-tables",
        "track": "advanced",
        "order": 20,
        "title": "Pivot Tables",
        "dataset": "coffee",
        "explanation": """## Reshaping Data with `pivot()`

A pivot table reshapes a DataFrame so that unique values from one column become the new column headers.

```python
# Reshape coffee: rows=Day, columns=Coffee Type, values=Units Sold
coffee_pivot = coffee.pivot(
    index="Day",
    columns="Coffee Type",
    values="Units Sold"
)
```

This transforms the "long" format (one row per day+type) into "wide" format (one row per day, one column per type).

### Adding totals

```python
coffee_pivot["Total"] = coffee_pivot.sum(axis=1)   # row totals
```

### `pd.pivot_table()` — with aggregation

Use `pd.pivot_table()` when there are **multiple rows per group** (it aggregates automatically):

```python
pd.pivot_table(
    coffee,
    index="Day",
    columns="Coffee Type",
    values="Units Sold",
    aggfunc="sum",
    fill_value=0,
)
```

Pivot coffee to see a Day × Coffee Type matrix:""",
        "starter_code": "coffee.pivot(index='Day', columns='Coffee Type', values='Units Sold')",
        "solution_code": "pivot = coffee.pivot(index='Day', columns='Coffee Type', values='Units Sold')\npivot['Total'] = pivot.sum(axis=1)\npivot",
        "hints": [
            "The three required arguments: index (rows), columns (new column names), values (cell values).",
            "Add a Total column: `pivot['Total'] = pivot.sum(axis=1)`",
        ],
        "prelude": "",
        "exercise": {
            "prompt": "Pivot coffee to a Day × Coffee Type table and add a **Total** column (sum across all types per day). Then sort by Total **descending** to find the busiest day.",
            "solution": "p = coffee.pivot(index='Day', columns='Coffee Type', values='Units Sold')\np['Total'] = p.sum(axis=1)\np.sort_values('Total', ascending=False)",
            "test_fn": "lambda result: isinstance(result, __import__('pandas').DataFrame) and 'Total' in result.columns",
        },
    },
    {
        "id": "datetime-groupby",
        "track": "advanced",
        "order": 21,
        "title": "Datetime + GroupBy",
        "dataset": "bios + results",
        "explanation": """## Time-Based Analysis

Combining datetime extraction with groupby unlocks powerful time-series analysis.

### Athlete birth decades

```python
bios["born_date"] = pd.to_datetime(bios["born_date"], errors="coerce")
bios["birth_decade"] = (bios["born_date"].dt.year // 10) * 10
bios.groupby("birth_decade")["name"].count()
```

### Olympic medal trends by year

```python
# Medals per year in results
medals = results[results["medal"].notna()]
medals.groupby("year")["medal"].count()
```

### Multiple time components

```python
bios["birth_month"] = bios["born_date"].dt.month
bios.groupby("birth_month")["name"].count()  # born in which month most?
```

Let's see how many athletes were born per decade:""",
        "starter_code": """bios_dt = bios.copy()
bios_dt['born_date'] = pd.to_datetime(bios_dt['born_date'], errors='coerce')
bios_dt['birth_decade'] = (bios_dt['born_date'].dt.year // 10) * 10
bios_dt.groupby('birth_decade')['name'].count().reset_index(name='athletes')""",
        "solution_code": """bios_dt = bios.copy()
bios_dt['born_date'] = pd.to_datetime(bios_dt['born_date'], errors='coerce')
bios_dt['birth_decade'] = (bios_dt['born_date'].dt.year // 10) * 10
bios_dt.groupby('birth_decade')['name'].count().reset_index(name='athletes')""",
        "hints": [
            "Integer division `// 10` then multiply by 10 groups years into decades: 1985 → 1980.",
            "Use `reset_index(name='athletes')` to name the count column.",
        ],
        "prelude": "",
        "exercise": {
            "prompt": "Using the `results` DataFrame, count how many **gold medals** were awarded per **year** (Summer only — `type == 'Summer'`). Show results sorted by year.",
            "solution": "results[(results['medal']=='Gold') & (results['type']=='Summer')].groupby('year')['medal'].count().reset_index(name='gold_medals').sort_values('year')",
            "test_fn": "lambda result: isinstance(result, __import__('pandas').DataFrame) and 'gold_medals' in result.columns",
        },
    },
    {
        "id": "window-functions",
        "track": "advanced",
        "order": 22,
        "title": "Window Functions",
        "dataset": "coffee",
        "explanation": """## Rolling, CumSum, Shift & Rank

These functions compute values **relative to surrounding rows** — essential for time-series and trend analysis.

### Rolling window (moving average)

```python
# 3-day rolling sum
coffee_latte = coffee[coffee["Coffee Type"] == "Latte"].copy()
coffee_latte["rolling_3"] = coffee_latte["Units Sold"].rolling(3).sum()
```

### Cumulative sum

```python
coffee_latte["cumulative"] = coffee_latte["Units Sold"].cumsum()
```

### Shift (previous/next value)

```python
coffee_latte["prev_day"] = coffee_latte["Units Sold"].shift(1)   # look back
coffee_latte["next_day"] = coffee_latte["Units Sold"].shift(-1)  # look ahead
coffee_latte["day_change"] = coffee_latte["Units Sold"] - coffee_latte["Units Sold"].shift(1)
```

### Rank

```python
coffee["rank"] = coffee["Units Sold"].rank(ascending=False)
```

Compute a 3-day rolling sum for Latte sales:""",
        "starter_code": """latte = coffee[coffee['Coffee Type'] == 'Latte'].copy().reset_index(drop=True)
latte['rolling_3'] = latte['Units Sold'].rolling(3).sum()
latte['cumulative'] = latte['Units Sold'].cumsum()
latte""",
        "solution_code": """latte = coffee[coffee['Coffee Type'] == 'Latte'].copy().reset_index(drop=True)
latte['rolling_3'] = latte['Units Sold'].rolling(3).sum()
latte['cumulative'] = latte['Units Sold'].cumsum()
latte""",
        "hints": [
            "`.rolling(3).sum()` gives the sum of the current row and the 2 rows before it. The first 2 rows will be NaN.",
            "`.cumsum()` keeps a running total — each row is the sum of all rows up to and including that row.",
        ],
        "prelude": "",
        "exercise": {
            "prompt": "For **Espresso** sales (filter by Coffee Type), compute: a **2-day rolling mean**, the **day-over-day change** (using `.shift(1)`), and a **rank** by Units Sold descending. Show all columns.",
            "solution": "esp = coffee[coffee['Coffee Type']=='Espresso'].copy().reset_index(drop=True)\nesp['rolling_2'] = esp['Units Sold'].rolling(2).mean()\nesp['change'] = esp['Units Sold'] - esp['Units Sold'].shift(1)\nesp['rank'] = esp['Units Sold'].rank(ascending=False)\nesp",
            "test_fn": "lambda result: isinstance(result, __import__('pandas').DataFrame) and 'rolling_2' in result.columns",
        },
    },
    {
        "id": "pyarrow-backend",
        "track": "advanced",
        "order": 23,
        "title": "PyArrow Backend",
        "dataset": "results",
        "explanation": """## Modern Pandas with PyArrow

Since pandas 2.0, you can use **PyArrow** as the underlying memory format instead of NumPy. Benefits:

- Smaller memory footprint (arrow uses efficient columnar storage)
- Native support for nullable integers and strings (no more object dtype)
- Faster I/O when reading Parquet files

### Reading with PyArrow backend

```python
import pandas as pd

# Standard read
df_numpy = pd.read_parquet("results.parquet")

# PyArrow backend
df_arrow = pd.read_parquet("results.parquet", dtype_backend="numpy_nullable")
```

### Converting an existing DataFrame

```python
df_arrow = results.convert_dtypes(dtype_backend="numpy_nullable")
```

### Comparing dtypes

```python
print(results.dtypes)          # NumPy types: object, float64
print(df_arrow.dtypes)         # Arrow types: string[python], Int64
```

See the difference in dtypes between standard and nullable dtypes:""",
        "starter_code": """# Standard pandas dtypes
print("Standard dtypes:")
print(results.dtypes)
print()

# Convert to nullable backend
results_na = results.convert_dtypes(dtype_backend='numpy_nullable')
print("Nullable dtypes:")
print(results_na.dtypes)""",
        "solution_code": """print("Standard dtypes:")
print(results.dtypes)
print()
results_na = results.convert_dtypes(dtype_backend='numpy_nullable')
print("Nullable dtypes:")
print(results_na.dtypes)""",
        "hints": [
            "`.convert_dtypes()` upgrades dtypes in-place. The `dtype_backend='numpy_nullable'` option enables pandas' nullable types.",
            "String columns change from `object` to `string`. Integer columns gain the ability to hold NaN without converting to float.",
        ],
        "prelude": "",
        "exercise": {
            "prompt": "Convert `results` to the nullable backend. Then find the **memory usage** of both the original and converted DataFrames using `.memory_usage(deep=True).sum()`. Print both values and compute the difference.",
            "solution": "original_mem = results.memory_usage(deep=True).sum()\nresults_na = results.convert_dtypes(dtype_backend='numpy_nullable')\nnew_mem = results_na.memory_usage(deep=True).sum()\nprint(f'Original: {original_mem:,} bytes')\nprint(f'Nullable: {new_mem:,} bytes')\nprint(f'Savings: {original_mem - new_mem:,} bytes')",
            "test_fn": "lambda result: True",
        },
    },
    {
        "id": "advanced-pivot-tables",
        "track": "advanced",
        "order": 24,
        "title": "Advanced Pivot Tables",
        "dataset": "results",
        "explanation": """## `pd.pivot_table()` with Multiple Aggregations

`pd.pivot_table()` is the full-featured version of `.pivot()` — it handles duplicates by aggregating, supports multiple aggregation functions, and fills missing values.

```python
pd.pivot_table(
    df,
    index="row_key",
    columns="col_key",
    values="value_col",
    aggfunc="sum",        # 'mean', 'count', 'max', list of functions
    fill_value=0,         # replace NaN with 0
    margins=True,         # add row/column totals
)
```

### Multiple aggfuncs

```python
pd.pivot_table(
    results,
    index="type",         # Summer / Winter
    columns="medal",      # Gold / Silver / Bronze
    values="athlete_id",
    aggfunc="count",
    fill_value=0,
)
```

Build a medal count table by Olympic type (Summer/Winter):""",
        "starter_code": """medals = results[results['medal'].notna()].copy()

pd.pivot_table(
    medals,
    index='type',
    columns='medal',
    values='athlete_id',
    aggfunc='count',
    fill_value=0,
)""",
        "solution_code": """medals = results[results['medal'].notna()].copy()

pd.pivot_table(
    medals,
    index='type',
    columns='medal',
    values='athlete_id',
    aggfunc='count',
    fill_value=0,
    margins=True,
    margins_name='Total',
)""",
        "hints": [
            "Filter to rows where medal is not null first: `results[results['medal'].notna()]`",
            "Add `margins=True, margins_name='Total'` to include row and column totals.",
        ],
        "prelude": "",
        "exercise": {
            "prompt": "Build a pivot table showing **medal counts by discipline and type** (Summer/Winter). Use `discipline` as index, `type` as columns, `athlete_id` as values, `aggfunc='count'`. Show the top 15 disciplines by total medal count.",
            "solution": "medals = results[results['medal'].notna()]\npt = pd.pivot_table(medals, index='discipline', columns='type', values='athlete_id', aggfunc='count', fill_value=0)\npt['Total'] = pt.sum(axis=1)\npt.sort_values('Total', ascending=False).head(15)",
            "test_fn": "lambda result: isinstance(result, __import__('pandas').DataFrame) and len(result) == 15",
        },
    },
]
