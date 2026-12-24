# SWYNEX-Define-interfaces
Virtual sensor interface spec for a simulated sensor monitor (internship Task 01)
# Virtual Sensor Interface Specification

Task 01 (Define interfaces) of an Embedded Systems internship: a simulated sensor monitor project.

**Main deliverable:** [INTERFACE_SPEC.md](INTERFACE_SPEC.md)

## Tools
Python 3 standard library only. Tested with Python 3.13. No packages to install.

## Run
From the repository root (use `python3` if `python` is not found):

```
python src/sensor_interface.py data/practice-data.csv output/processed-data.csv
python tests/run_tests.py
```

## Workflow
1. Original input: `data/practice-data.csv` (24 synthetic records, left unchanged).
2. Assumptions recorded in the spec (units, ranges, alarm rule).
3. `src/sensor_interface.py` validates each record.
4. Output: `output/processed-data.csv`, the same six fields plus `unit` and `alarm`.

## Results
24 records accepted, 0 rejected, 13 alarms.

| Sensor | Records | Alarms |
|---|---|---|
| voltage | 8 | 4 |
| current | 7 | 3 |
| temperature | 9 | 6 |

## Validation
| Test | Case | Result |
|---|---|---|
| T01 | Normal input | PASS |
| T02 | Empty file and missing value | PASS |
| T03 | Out-of-range value and unknown sensor | PASS |
| T04 | Value equal to threshold | PASS |
| T05 | JSON input gives the same output as CSV | PASS |

Expected and observed results: [evidence/validation-results.csv](evidence/validation-results.csv). Run logs are in `evidence/`.

## Files
| Path | Contents |
|---|---|
| `data/` | original inputs and data dictionary (synthetic) |
| `tests/inputs/` | extra synthetic test cases created for this task |
| `output/` | processed output |
| `src/`, `tests/` | validator and test runner |

## Decisions
| Decision | Reason |
|---|---|
| Reject invalid records, never fill them | A guessed reading could hide a fault or raise a false alarm |
| Alarm only when `value > threshold` | The threshold itself is treated as still allowed |
| Keep `status` separate from `alarm` | The data does not define how status relates to readings |
| Accept both CSV and JSON | Both were supplied, and they give identical output |
| Use only the Python standard library | A reviewer can run it without installing packages |
| Write output to a new file | The original input stays unchanged |

## Assumptions
- Units and valid ranges are not given in the data dictionary; they are chosen for this exercise.
- `threshold` is an upper limit for its own record.
- Timestamps are UTC.

## Limitations
- Simulation only: no hardware, sampling rate, electrical interface or bus protocol (I2C, SPI, UART).
- Upper-limit alarms only; no lower limit or hysteresis.
- Integer values only.
- Files are processed in batches, not as a live stream. Timestamp order and gaps are not checked.
- Duplicate IDs are detected within one file only.


