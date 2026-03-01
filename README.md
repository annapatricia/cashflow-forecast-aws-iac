
# Cashflow Forecast on AWS (IaC + Glue + Athena + Baseline Forecast)

## Objetivo
Pipeline end-to-end para projeção de fluxo de caixa diário, com visão analítica preparada para finanças/liquidez.

## Arquitetura
- **IaC (AWS CDK em Python)**: S3 + IAM Role (Glue) + Glue Data Catalog (cashflow_db) + Athena WorkGroup (cashflow_wg) + Glue Crawler
- **S3**: `raw/` (CSV) → `outputs/` (resultados)
- **Glue Crawler**: cataloga `raw/transactions` e `raw/settlement_rules` no **cashflow_db**
- **Athena**: CTAS cria `cashflow_daily` (Parquet) com inflow/outflow/net por dia
- **Forecast (baseline)**: sazonalidade semanal (média por dia da semana) + saldo projetado

## Como rodar local
### 1) Gerar dados sintéticos
```bash
python src/generate_data.py