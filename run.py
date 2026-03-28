import argparse
import json
import logging
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import yaml


def setup_logging(log_path):
    fmt = "%(asctime)s [%(levelname)s] %(message)s"
    logging.basicConfig(
        level=logging.INFO,
        format=fmt,
        handlers=[
            logging.FileHandler(log_path, mode="w"),
            logging.StreamHandler(sys.stdout),
        ],
    )


def load_config(path):
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"config not found: {path}")

    with open(p) as f:
        cfg = yaml.safe_load(f)

    if not isinstance(cfg, dict):
        raise ValueError("config must be a yaml dict")

    for key in ("seed", "window", "version"):
        if key not in cfg:
            raise ValueError(f"missing required config key: '{key}'")

    if not isinstance(cfg["seed"], int):
        raise ValueError("seed must be int")
    if not isinstance(cfg["window"], int) or cfg["window"] < 1:
        raise ValueError("window must be a positive int")
    if not isinstance(cfg["version"], str):
        raise ValueError("version must be a string")

    return cfg


def load_csv(path):
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"input file not found: {path}")

    try:
        df = pd.read_csv(p)
    except Exception as e:
        raise ValueError(f"couldn't parse csv: {e}") from e

    if df.empty:
        raise ValueError("csv is empty")

    if "close" not in df.columns:
        raise ValueError(f"'close' column missing. got: {list(df.columns)}")

    if not pd.api.types.is_numeric_dtype(df["close"]):
        raise ValueError("'close' must be numeric")

    return df


def dump_metrics(path, data):
    with open(path, "w") as f:
        json.dump(data, f, indent=2)


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--input",    required=True)
    p.add_argument("--config",   required=True)
    p.add_argument("--output",   required=True)
    p.add_argument("--log-file", required=True)
    return p.parse_args()


def main():
    args = parse_args()
    setup_logging(args.log_file)
    log = logging.getLogger(__name__)

    t0 = time.time()
    log.info("job start")
    log.info("input=%s config=%s output=%s", args.input, args.config, args.output)

    version = "unknown"

    try:
        # --- config ---
        cfg = load_config(args.config)
        version = cfg["version"]
        seed    = cfg["seed"]
        window  = cfg["window"]
        log.info("config ok — version=%s seed=%d window=%d", version, seed, window)

        np.random.seed(seed)

        # --- data ---
        df = load_csv(args.input)
        log.info("loaded %d rows from %s", len(df), args.input)

        # --- rolling mean ---
        # using min_periods=window so the first (window-1) rows are NaN
        # those rows are excluded from signal computation
        df["rm"] = df["close"].rolling(window=window, min_periods=window).mean()
        nan_rows = df["rm"].isna().sum()
        log.info("rolling mean done (window=%d), %d rows excluded (NaN)", window, nan_rows)

        # --- signal ---
        valid = df["rm"].notna()
        df.loc[valid, "signal"] = (df.loc[valid, "close"] > df.loc[valid, "rm"]).astype(int)

        sig = df["signal"].dropna()
        rows_processed = len(sig)
        signal_rate    = float(sig.mean())
        log.info("signal done — rows=%d rate=%.6f", rows_processed, signal_rate)

        latency_ms = round((time.time() - t0) * 1000)

        result = {
            "version":        version,
            "rows_processed": rows_processed,
            "metric":         "signal_rate",
            "value":          round(signal_rate, 4),
            "latency_ms":     latency_ms,
            "seed":           seed,
            "status":         "success",
        }

        dump_metrics(args.output, result)
        log.info("metrics written to %s", args.output)
        log.info("summary — rows=%d signal_rate=%.4f latency_ms=%d",
                 rows_processed, round(signal_rate, 4), latency_ms)
        log.info("job done")

        print(json.dumps(result, indent=2))
        return 0

    except Exception as e:
        latency_ms = round((time.time() - t0) * 1000)
        log.exception("job failed: %s", e)

        err = {
            "version":       version,
            "status":        "error",
            "error_message": str(e),
            "latency_ms":    latency_ms,
        }
        try:
            dump_metrics(args.output, err)
        except Exception as we:
            log.error("couldn't write error metrics: %s", we)

        log.info("job ended with failure")
        print(json.dumps(err, indent=2))
        return 1


if __name__ == "__main__":
    sys.exit(main())
