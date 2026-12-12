# Shared buffer measurements

`MOT17-*/comparison.csv` shows the median of the per-trial p50 values. The plot uses the frame-weighted mean over `trial*/summary.json` of all four videos.

| Camera → alignment | Shared | Not shared |
|---|---:|---:|
| Mean latency | 17.32 ms | 23.44 ms |

[MOT17-04, not shared, trial 2](MOT17-04/noshared/trial2/summary.json) recorded only 17.36 seconds (521 frames). It is included in the latency aggregate. It has no `timing.json`, so it is excluded from the temperature and clock aggregate. Without this trial, the not-shared mean is 23.45 ms.

## Result folder structure

| Path | Contents |
|---|---|
| `MOT17-02/`, `MOT17-04/`, `MOT17-05/`, `MOT17-09/` | Results for each input video |
| `MOT17-*/shared/` | Results with shared buffers |
| `MOT17-*/noshared/` | Results without shared buffers |
| `smoke_on/`, `smoke_off/` | Short sanity-check runs with shared buffers on and off |

Each condition's `trial1/`–`trial3/` holds the run settings, processing log and latency statistics of one trial.

- `summary.json`: per-trial performance statistics
- `events.jsonl`: per-frame processing log
- `comparison.csv`, `comparison.md`: shared buffer comparison per video
- `thermal*.csv`: temperature and clock records

In the GitHub repository, `config.json`, `events.jsonl`, `stdout.log`, `stderr.log` and the other run logs are not stored as files. They are compressed into `experiments/raw_logs.tar.xz`. Run `tar -xJf experiments/raw_logs.tar.xz` from the repository root to restore them in place.
