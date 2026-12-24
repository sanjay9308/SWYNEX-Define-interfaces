# Virtual Sensor Interface Specification (v1.0)

All data is **synthetic** practice data. No physical hardware is involved.

## 1. Scope
The interface carries one reading per record from a virtual sensor to a monitor.

```
virtual sensor -> CSV or JSON records -> validator -> CSV with unit and alarm
```

## 2. Transport and encoding
- File-based exchange, UTF-8.
- CSV: header row holding exactly the six input fields, in any order. LF or CRLF line endings.
- JSON: a list of objects with the same six fields. `value` and `threshold` are integers.

## 3. Input fields
All fields are required.

| Field | Type | Unit | Rule | Example |
|---|---|---|---|---|
| sample_id | string | none | `SAMPLE-` + 4 digits, unique within a file | SAMPLE-0001 |
| timestamp | string | UTC | ISO 8601, `YYYY-MM-DDTHH:MM:SSZ` | 2026-01-01T08:00:00Z |
| sensor | enum | none | `voltage`, `current`, `temperature` | voltage |
| value | integer | per sensor | inside the sensor range | 42 |
| threshold | integer | same as value | inside the sensor range; upper alarm limit | 60 |
| status | enum | none | `open`, `pending`, `closed` | open |

## 4. Sensor channels
The supplied data dictionary gives no units or ranges. **The values below are assumptions made for this exercise.**

| sensor | Unit | Valid range |
|---|---|---|
| voltage | volt (V) | 0 to 100 |
| current | milliampere (mA) | 0 to 100 |
| temperature | degree Celsius (degC) | -40 to 125 |

## 5. Output fields
The six input fields are kept, and two are added.

| Field | Type | Meaning |
|---|---|---|
| unit | string | `V`, `mA` or `degC`, set from `sensor` |
| alarm | boolean text | `true` if `value > threshold`, otherwise `false` |

A value equal to the threshold is **not** an alarm. `status` is passed through unchanged; it does not affect `alarm`.

## 6. Error handling
| Condition | Behaviour | Exit code |
|---|---|---|
| All records valid | written to output | 0 |
| Record has a missing, extra or invalid field, or a duplicate ID | record rejected with reason; valid records still written | 1 |
| Unreadable or empty file, no records, bad JSON, wrong CSV header, wrong file type | no output written | 2 |

Missing values are never replaced or guessed. On exit code 2, an output file from an earlier run is left untouched.
