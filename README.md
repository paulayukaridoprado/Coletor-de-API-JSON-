# Coletor de API em JSON (Python)

Pipeline em Python que consome uma API REST pública em JSON (Retirada da Open-Meteo), aplica boas práticas e entrega duas saídas: **dados brutos** (para auditoria e reprocessamento) e **CSV normalizado** (pronto para análise em Power BI, SQL ou pandas).

## Como executar

```powershell
# 1. Crie e ative o ambiente virtual
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Instale as dependências
pip install -r requirements.txt

# 3. Execute o pipeline
python run.py