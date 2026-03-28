# ml-rnd0

A batch pipeline that reads OHLCV data, computes a rolling mean on the close price, generates a binary signal, and outputs structured metrics + logs.

---

## Files

```
ml-rnd0/
├── run.py            # main pipeline
├── config.yaml       # config (seed, window, version)
├── data.csv          # 10k rows of OHLCV data
├── requirements.txt
├── Dockerfile
├── metrics.json      # sample output
└── run.log           # sample logs
```

---

## Local setup

```bash
pip install -r requirements.txt
```

```bash
python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log
```

---

## Docker

```bash
docker build -t mlops-task .
docker run --rm mlops-task
```

The image includes `data.csv` and `config.yaml` so no host mounts are needed.  
Final metrics JSON is printed to stdout. Exit code 0 = success.

---

## Config (`config.yaml`)

```yaml
seed: 42
window: 5
version: "v1"
```

- `seed` — sets numpy random seed for reproducibility  
- `window` — rolling mean window size  
- `version` — tag included in output metrics  

---

## Output

**`metrics.json` (success):**
```json
{
  "version": "v1",
  "rows_processed": 9996,
  "metric": "signal_rate",
  "value": 0.484,
  "latency_ms": 15,
  "seed": 42,
  "status": "success"
}
```

`rows_processed` is 9996 and not 10000 because the first `window - 1 = 4` rows don't have enough history for the rolling mean, so they're left out of the signal calculation.

**`metrics.json` (error):**
```json
{
  "version": "v1",
  "status": "error",
  "error_message": "input file not found: data.csv",
  "latency_ms": 3
}
```

Metrics are always written — even if the job fails.
# ml-primetrade
