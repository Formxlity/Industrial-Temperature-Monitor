# MotorCheck · Motor temperature simulator

[简体中文](README.md) · **English**

Replay nine simulated readings or sample a new temperature every two seconds. A Python script tracks state changes, plots an SVG chart and optionally exports an Excel workbook. The readings and thresholds are for practice only. No physical equipment is connected.

![Nine readings from motor A01, peaking at 90°C with six state changes](docs/demo.svg)

**Why do nine readings produce only six changes?** The first reading sets the initial state. The rise from 72°C to 80°C stays in the warning range. The rise from 86°C to 90°C stays in the danger range. All nine readings are kept, including those three.

## Run the demo

From the project directory, run the following command with Python 3.10 or later. The default demo needs only the standard library.

```bash
python monitor.py
```

Open the printed SVG path in a browser. The horizontal axis shows sample numbers. The terminal, chart and workbook use Chinese labels.

| Temperature | State | Demo readings |
| --- | --- | ---: |
| Below 70°C | 正常 · Normal | 3 |
| 70°C to below 85°C | 警告 · Warning | 3 |
| 85°C and above | 危险 · Danger | 3 |

## Simulate a live feed

```bash
python monitor.py --simulate
```

The first sample appears immediately. Nine more follow at roughly two-second intervals. Each temperature is an integer between 30°C and 120°C.

## Export Excel

```bash
python -m pip install -r requirements.txt
python monitor.py --simulate --excel
```

For an instant spreadsheet, run `python monitor.py --excel`. The workbook records the sample number, local time, temperature, state and whether the state changed. In a fast replay several rows may share the same timestamp. Chart and workbook files share a timestamped filename in `reports/`.

## Explore and test

Start with the [beginner example](examples/first_monitor.py), then compare it with [the full script](monitor.py). Try replacing the beginner example's readings with `[69, 70, 84, 85, 85, 69]`. Expect three state changes across six records.

```bash
python -m unittest -v
```

The [tests](test_monitor.py) cover boundary values, repeat readings, the initial state, simulation timing, chart output and reading the exported workbook back. The Excel test is skipped when the optional dependency is missing.
