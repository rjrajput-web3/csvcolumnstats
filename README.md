# csvcolumnstats

Summarize the columns of a CSV file without printing cell values.

For each column it reports how many values are present, missing, and
distinct, plus min/max/mean when every present value is numeric. Only
counts and numeric aggregates are printed, never raw cell text, so it is
safe to run on files that contain names or emails. Rows with too many or
too few fields are counted as ragged.

Stdlib-only Python 3. No dependencies.

## Usage

```
python3 csv_column_stats.py sample.csv
python3 csv_column_stats.py --delimiter ';' export.csv
cat data.csv | python3 csv_column_stats.py -
```

## Example

Input `sample.csv`:

```
name,age,city
Asha,31,Pune
Ravi,,Delhi
Meena,27,Pune
Kiran,40,Jaipur
```

Output:

```
rows: 4
columns: 3
name: present=4 missing=0 distinct=4
age: present=3 missing=1 distinct=3 min=27 max=40 mean=32.67
city: present=4 missing=0 distinct=3
```

## Exit codes

- `0` — parsed cleanly
- `1` — ragged rows found (stats are still printed)
- `2` — usage or input error (missing file, no header, duplicate
  column names, bad delimiter)
