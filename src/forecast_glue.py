import argparse
import os
import boto3
import pandas as pd
import numpy as np

def s3_parse(uri: str):
    # uri: s3://bucket/key...
    if not uri.startswith("s3://"):
        raise ValueError("S3 URI must start with s3://")
    uri = uri.replace("s3://", "", 1)
    bucket, key = uri.split("/", 1)
    return bucket, key

def download_s3(s3, s3_uri, local_path):
    b, k = s3_parse(s3_uri)
    os.makedirs(os.path.dirname(local_path), exist_ok=True)
    s3.download_file(b, k, local_path)

def upload_s3(s3, local_path, s3_uri):
    b, k = s3_parse(s3_uri)
    s3.upload_file(local_path, b, k)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--input_s3", required=True, help="s3://.../cashflow_daily.csv")
    p.add_argument("--output_s3", required=True, help="s3://.../forecast_cashflow_daily.csv")
    args = p.parse_args()

    s3 = boto3.client("s3")

    local_in  = "/tmp/cashflow_daily.csv"
    local_out = "/tmp/forecast_cashflow_daily.csv"

    download_s3(s3, args.input_s3, local_in)

    df = pd.read_csv(local_in)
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

    out.to_csv(local_out, index=False)

    upload_s3(s3, local_out, args.output_s3)

    print("OK - wrote:", args.output_s3)
    print(f"MAE (net): {mae:,.2f}")
    print(f"MAPE (net): {mape:,.2f}%")

if __name__ == "__main__":
    main()
