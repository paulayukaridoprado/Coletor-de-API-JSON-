import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict
import pandas as pd


def save_raw_json(payload: Dict[str, Any], raw_dir: Path, prefix: str = "clima") -> Path:
    #Salva o JSON bruto com timestamp para auditoria e reprocessamento
    raw_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    file_path = raw_dir / f"{prefix}_{ts}.json"
    with file_path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    return file_path


def validate_and_transform(payload: Dict[str, Any], city_name: str) -> pd.DataFrame:
    #Valida campos esperados do JSON e transforma em tabela pronta para análise
    if "hourly" not in payload or not isinstance(payload["hourly"], dict):
        raise ValueError("JSON inválido: chave 'hourly' ausente.")

    hourly = payload["hourly"]
    required_keys = {"time", "temperature_2m", "relative_humidity_2m", "precipitation"}
    missing = required_keys - set(hourly.keys())
    if missing:
        raise ValueError(f"JSON inválido: campos ausentes em 'hourly': {sorted(missing)}")

    df = pd.DataFrame(
        {
            "cidade": city_name,
            "data_hora": pd.to_datetime(hourly["time"]),
            "temperatura_c": hourly["temperature_2m"],
            "umidade_pct": hourly["relative_humidity_2m"],
            "precipitacao_mm": hourly["precipitation"],
        }
    )

    df = df.drop_duplicates(subset=["cidade", "data_hora"]).sort_values("data_hora")
    df["coletado_em_utc"] = datetime.now(timezone.utc).isoformat()
    return df


def save_processed_csv(df: pd.DataFrame, processed_dir: Path, filename: str) -> Path:
    #Salva o DataFrame normalizado em CSV UTF-8
    processed_dir.mkdir(parents=True, exist_ok=True)
    file_path = processed_dir / filename
    df.to_csv(file_path, index=False, encoding="utf-8")
    return file_path