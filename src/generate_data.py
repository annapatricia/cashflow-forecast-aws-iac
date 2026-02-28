import pandas as pd
import numpy as np
from datetime import datetime, timedelta

rng = np.random.default_rng(42)

start = datetime(2026, 1, 1)
days = 45
dates = [start + timedelta(days=i) for i in range(days)]

products = ["card_credit", "card_debit", "loan", "investment"]
channels = ["app", "branch", "merchant"]

rows = []
for d in dates:
    for _ in range(200):  # volume diário (demo)
        product = rng.choice(products, p=[0.45, 0.25, 0.15, 0.15])
        channel = rng.choice(channels, p=[0.6, 0.15, 0.25])

        # entradas/saídas
        direction = rng.choice(["inflow", "outflow"], p=[0.58, 0.42])

        base = {
            "card_credit": 1200,
            "card_debit": 700,
            "loan": 2500,
            "investment": 1800,
        }[product]

        # sazonalidade semanal simples
        dow = d.weekday()
        season = 1.15 if dow in [4, 5] else 0.95  # sex/sab mais alto (demo)
        amount = max(10, rng.normal(base, base * 0.35) * season)

        # outflow costuma ter valores um pouco maiores (demo)
        if direction == "outflow":
            amount *= rng.uniform(1.05, 1.35)

        rows.append([d.date().isoformat(), product, channel, direction, round(float(amount), 2)])

tx = pd.DataFrame(rows, columns=["date", "product", "channel", "direction", "amount"])
tx.to_csv("data/raw/transactions.csv", index=False)

rules = pd.DataFrame(
    [
        ["card_credit", 30],
        ["card_debit", 1],
        ["loan", 0],
        ["investment", 2],
    ],
    columns=["product", "settlement_lag_days"]
)
rules.to_csv("data/raw/settlement_rules.csv", index=False)

print("OK: data/raw/transactions.csv e data/raw/settlement_rules.csv gerados")
