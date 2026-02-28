import pandas as pd
import numpy as np

# 1) Load
df = pd.read_csv("data/cashflow_daily.csv")
df["dt"] = pd.to_datetime(df["dt"])
df = df.sort_values("dt").reset_index(drop=True)

# 2) Features de calendário
df["dow"] = df["dt"].dt.dayofweek  # 0=Seg ... 6=Dom

# 3) Baseline: média por dia da semana (sazonalidade semanal)
dow_means = df.groupby("dow")[["inflow_real", "outflow_real"]].mean()

df["inflow_pred"] = df["dow"].map(dow_means["inflow_real"])
df["outflow_pred"] = df["dow"].map(dow_means["outflow_real"])

# 4) Net e saldo projetado
df["net_pred"] = df["inflow_pred"] - df["outflow_pred"]

initial_balance = 1_000_000.0
df["cash_balance_pred"] = initial_balance + df["net_pred"].cumsum()

# 5) Métricas (avaliando net)
df["abs_error"] = (df["net_real"] - df["net_pred"]).abs()
mae = df["abs_error"].mean()

den = df["net_real"].abs().replace(0, np.nan)
mape = (df["abs_error"] / den).mean() * 100

print(f"MAE (net): {mae:,.2f}")
print(f"MAPE (net): {mape:,.2f}%")

# 6) Salvar saída final (com colunas pedidas)
out_cols = [
    "dt",
    "inflow_real", "outflow_real", "net_real",
    "inflow_pred", "outflow_pred", "net_pred",
    "cash_balance_pred"
]
out = df[out_cols].copy()
out["mae_net"] = mae
out["mape_net"] = mape

out.to_csv("data/forecast_cashflow_daily.csv", index=False)
print("OK: data/forecast_cashflow_daily.csv gerado")