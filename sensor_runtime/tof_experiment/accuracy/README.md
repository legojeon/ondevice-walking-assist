# ToF distance error

After the [ToF build](../../README.md), place a flat target 1 m in front of the sensor. Measure for 20 seconds from the repository root.

```bash
(
cd sensor_runtime/tof_experiment
./build/tof_stream --seconds 20 | python3 -B accuracy/run.py - --truth 1.0 > frames.csv
)
```

`--truth` is the true distance to the target in meters. A summary is printed to the terminal, and per-frame errors are written to `sensor_runtime/tof_experiment/frames.csv`.

## Files

| File | Contents |
|---|---|
| `record.py` | Records ToF data at reference distances |
| `run.py` | Error and statistics for a single distance |
| `sweep.py` | Error and linearity analysis across distances |
| `test_accuracy.py` | Unit tests for the distance analysis |
