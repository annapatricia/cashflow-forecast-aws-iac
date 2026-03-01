import os
import argparse
import pandas as pd
import numpy as np

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--input", default="/opt/ml/processing/input")
    p.add_argument("--output", default="/opt/ml/processing/output")
    args = p.parse_args()

    in_file = os.path.join(args.input, "cashflow_daily.csv")
    out_file = os.path.join(args.output, "forecast_cashflow_daily.csv")

    df = pd.read_csv(in_file)
    df["dt"] = pd.to_datetime(df["dt"])
    df = df.sort_values("dt").reset_index(drop=True)

    df["dow"] = df["dt"].dt.dayofweek
    dow_means = df.groupby("dow")[["inflow_real", "outflow_real"]].mean()

    df["inflow_pred"] = df["dow"].map(dow_means["inflow_real"])
    df["outflow_pred"] = df["dow"].map(dow_means["outflow_real"])
    df["net_pred"] = df["inflow_pred"] - df["outflow_pred"]

    initial_balance = 1_000_000.0
    df["cash_balance_pred"] = initial_balance + df["net_pred"].cumsum()

    df["abs_error"] = (df["net_real"] - df["net_pred"]).abs()
    mae = df["abs_error"].mean()

    den = df["net_real"].abs().replace(0, np.nan)
    mape = (df["abs_error"] / den).mean() * 100

    out_cols = [
        "dt",
        "inflow_real", "outflow_real", "net_real",
        "inflow_pred", "outflow_pred", "net_pred",
        "cash_balance_pred"
    ]
    out = df[out_cols].copy()
    out["mae_net"] = mae
    out["mape_net"] = mape

    os.makedirs(args.output, exist_ok=True)
    out.to_csv(out_file, index=False)

    print(f"OK: wrote {out_file}")
    print(f"MAE (net): {mae:,.2f}")
    print(f"MAPE (net): {mape:,.2f}%")

if __name__ == "__main__":
    main()
