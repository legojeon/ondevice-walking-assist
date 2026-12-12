# Person distance measurement

Measures the detection rate and distance error of the ToF sensor and the radar for a person standing 0.6–3.0 m away. In the [included results](data/20261206/results.csv), the radar detection rate counts reflected points. It is 77.5% at 3 m, while the track detection rate for a standing person is 0%.

Complete [environment setup](../../ENVIRONMENT.md) steps 1 and 3 and the [ToF build](../../sensor_runtime/README.md). Radar recording needs passwordless `sudo -n`.

Mount both sensors at the same height, facing the same direction. Record the empty background first. Then, at each position, measure the distance from the sensor face to the front of the body and stand still for 20 seconds. Run the commands one line at a time from the repository root.

```bash
session=$(date +%Y%m%d_%H%M%S)
p=experiments/person_distance
python3 -B "$p/record.py" background --session "$session"
python3 -B "$p/record.py" 0.6 --session "$session"
python3 -B "$p/record.py" 1.2 --session "$session"
python3 -B "$p/record.py" 1.8 --session "$session"
python3 -B "$p/record.py" 2.4 --session "$session"
python3 -B "$p/record.py" 3.0 --session "$session"
python3 -B "$p/analyze.py" "$p/data/$session"
.venv-tools/bin/python -B "$p/plot.py" "$p/data/$session"
echo "$p/data/$session"
```

Check `results.csv` and `plots/` in the printed folder.

## Folder and file structure

| Path | Contents |
|---|---|
| `data/20261129/` | First distance measurement session and its analysis |
| `data/20261206/` | Full-range measurement data and final analysis |
| `record.py` | Records ToF and radar data at the same time |
| `analyze.py` | Detection rate and error analysis per distance |
| `radar_person.py` | Person distance estimation from radar reflections |
| `plot.py` | Detection rate and distance error plots |
| `view.py`, `view.html` | Sensor data playback and web visualization |

### Measurement data

| Path | Contents |
|---|---|
| `tof_*.jsonl` | Raw ToF data |
| `radar_*.jsonl` | Raw radar data |
| `frames/` | Per-frame distance analysis |
| `plots/` | Detection rate and distance error plots |
| `results.csv` | Sensor comparison per distance |
| `summary.json` | Per-sensor statistics and linearity analysis |

Use `data/20261206/` to reproduce the full-range experiment.
