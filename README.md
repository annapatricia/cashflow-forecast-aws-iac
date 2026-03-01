📊 Cashflow Forecast Pipeline on AWS

Infrastructure as Code (CDK) + Glue + Athena + Baseline Forecast

🎯 Objetivo

Construir um pipeline end-to-end para projeção de fluxo de caixa diário, separando visão:

Finanças (inflow / outflow / net)

Liquidez (projeção de saldo acumulado)

O projeto simula um cenário típico bancário:
dados transacionais → data lake → agregação → forecast → output para consumo analítico.

🏗 Arquitetura
🔹 Infraestrutura provisionada via IaC (AWS CDK em Python)

Amazon S3 (camadas raw/, outputs/)

IAM Roles

Glue Data Catalog (database cashflow_db)

Glue Crawler

Athena WorkGroup

Toda infraestrutura pode ser recriada com:

cdk deploy

📂 Data Flow
S3 (raw CSV)
        ↓
Glue Crawler
        ↓
Glue Data Catalog (cashflow_db)
        ↓
Athena (CTAS → cashflow_daily)
        ↓
Forecast baseline (Python)
        ↓
S3 (outputs/forecast)

📈 Modelagem
1️⃣ Camada Analítica (Athena)

Tabela cashflow_daily criada via CTAS:

CREATE TABLE cashflow_daily AS
SELECT
  CAST(date AS DATE) AS dt,
  SUM(CASE WHEN direction='inflow' THEN amount ELSE 0 END) AS inflow_real,
  SUM(CASE WHEN direction='outflow' THEN amount ELSE 0 END) AS outflow_real,
  SUM(CASE WHEN direction='inflow' THEN amount ELSE -amount END) AS net_real
FROM transactions
GROUP BY 1;

2️⃣ Baseline Forecast

Modelo simples porém estruturado:

Feature: dia da semana

Predição: média histórica por DOW

Métricas:

MAE

MAPE

Projeção de saldo acumulado (cash balance)

Output final:

date,
inflow_real,
outflow_real,
net_real,
inflow_pred,
outflow_pred,
net_pred,
cash_balance_pred

🚀 Execução
Local
python src/generate_data.py
python src/forecast_baseline.py

AWS (via CLI)

Upload raw para S3

Executar Glue Crawler

Rodar CTAS no Athena

Executar forecast e salvar em s3://<bucket>/outputs/

🧠 Decisões de Arquitetura

Uso de Data Lake em S3 com separação por camadas

Catalogação via Glue Data Catalog

Query serverless com Athena

Infraestrutura totalmente reprodutível via CDK

Modelo inicial simples (baseline) antes de evoluir para Prophet/XGBoost

🔮 Próximos Passos

Feature engineering (lags 7/14/30)

Inclusão de feriados

Modelos mais robustos (Prophet / XGBoost)

Deploy do forecast como job serverless (Glue ou SageMaker)

Monitoramento de erro mensal (produção)


💼 Contexto Bancário

Este projeto simula desafios comuns em instituições financeiras:

Projeção de fluxo de caixa

Gestão de liquidez

Consolidação por produto/canal

Governança via catálogo de dados

Separação entre camada raw e camada analítica

🛠 Stack

Python

AWS CDK (IaC)

S3

Glue

Athena

Pandas / Numpy





