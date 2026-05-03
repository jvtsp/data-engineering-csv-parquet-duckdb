
from __future__ import annotations
import os, time, json, glob, argparse, textwrap
from pathlib import Path
from typing import Dict, Any
import pandas as pd

RAW_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"
CURATED_DIR = Path(__file__).resolve().parents[1] / "data" / "curated"
DOCS_DIR = Path(__file__).resolve().parents[1] / "docs"

def timer(fn):
    def wrapper(*args, **kwargs):
        t0 = time.perf_counter()
        result = fn(*args, **kwargs)
        dt = time.perf_counter() - t0
        print(f"[TIMER] {fn.__name__}: {dt:.3f}s")
        return result
    return wrapper

@timer
def load_csvs(path_pattern: str) -> pd.DataFrame:
    files = sorted(glob.glob(path_pattern))
    if not files:
        raise FileNotFoundError(f"Nenhum CSV encontrado em {path_pattern}")
    dfs = []
    for f in files:
        print(f"[READ] {f}")
        df = pd.read_csv(f, low_memory=False)
        dfs.append(df)
    return pd.concat(dfs, ignore_index=True)

def basic_clean(df: pd.DataFrame) -> pd.DataFrame:
    # Ajuste os nomes de colunas conforme seu dataset.
    # Exemplo para NYC Taxi:
    datetime_cols = [c for c in df.columns if "pickup" in c or "dropoff" in c]
    for c in datetime_cols:
        try:
            df[c] = pd.to_datetime(df[c], errors="coerce")
        except Exception:
            pass
    # Remover linhas completamente vazias
    df = df.dropna(how="all")
    return df

@timer
def write_parquet_partitioned(df: pd.DataFrame, base_dir: Path, partition_cols=("year","month")) -> None:
    base_dir.mkdir(parents=True, exist_ok=True)
    # Derivar partições a partir de uma coluna de data (ajuste se necessário)
    # Tentamos detectar uma coluna *_pickup_datetime
    dt_cols = [c for c in df.columns if "pickup" in c and "time" in c or "datetime" in c]
    if dt_cols:
        dt_col = dt_cols[0]
        dt = pd.to_datetime(df[dt_col], errors="coerce")
        df["year"] = dt.dt.year
        df["month"] = dt.dt.month
    else:
        # fallback: sem partição
        partition_cols = tuple()

    # Escrever em arquivos por partição
    if partition_cols:
        for (y, m), part in df.groupby(list(partition_cols)):
            out_dir = base_dir / f"year={int(y)}" / f"month={int(m)}"
            out_dir.mkdir(parents=True, exist_ok=True)
            out_path = out_dir / "part-000.parquet"
            part.to_parquet(out_path, index=False)
            print(f"[WRITE] {out_path} -> {len(part):,} linhas")
    else:
        out_path = base_dir / "dataset.parquet"
        df.to_parquet(out_path, index=False)
        print(f"[WRITE] {out_path} -> {len(df):,} linhas")

def dataframe_profile(df: pd.DataFrame) -> Dict[str, Any]:
    prof = {}
    n = len(df)
    for c in df.columns:
        s = df[c]
        prof[c] = {
            "dtype": str(s.dtype),
            "null_pct": float(s.isna().mean()) * 100.0,
            "n_unique": int(s.nunique(dropna=True)),
            "example": s.dropna().iloc[0] if s.dropna().shape[0] else None,
        }
    return {"rows": n, "columns": df.columns.tolist(), "profile": prof}

def write_data_dictionary(profile: Dict[str, Any], out_md: Path) -> None:
    lines = ["# Data Dictionary", "", f"Total de linhas: **{profile['rows']:,}**", ""]
    lines.append("| coluna | tipo | nulos_% | distintos | exemplo |")
    lines.append("|-------:|:-----|--------:|----------:|:--------|")
    for c, meta in profile["profile"].items():
        lines.append(f"| {c} | {meta['dtype']} | {meta['null_pct']:.2f} | {meta['n_unique']:,} | {str(meta['example'])[:40]} |")
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text("\n".join(lines), encoding="utf-8")
    print(f"[WRITE] {out_md}")

def bytes_on_disk(paths):
    total = 0
    for p in paths:
        p = Path(p)
        if p.is_file():
            total += p.stat().st_size
        elif p.is_dir():
            for root, _, files in os.walk(p):
                for f in files:
                    total += (Path(root)/f).stat().st_size
    return total

def human_bytes(n: int) -> str:
    for unit in ['B','KB','MB','GB','TB']:
        if n < 1024:
            return f"{n:.2f} {unit}"
        n /= 1024
    return f"{n:.2f} PB"

def main(only_dict: bool=False):
    if not only_dict:
        df = load_csvs(str(RAW_DIR / "*.csv"))
        df = basic_clean(df)
        write_parquet_partitioned(df, CURATED_DIR)

        csv_size = human_bytes(bytes_on_disk([RAW_DIR]))
        pq_size = human_bytes(bytes_on_disk([CURATED_DIR]))
        print(f"[SIZE] CSV total: {csv_size} | Parquet total: {pq_size}")

        prof = dataframe_profile(df)
        write_data_dictionary(prof, DOCS_DIR / "data_dictionary.md")
    else:
        # Apenas gerar dicionário a partir do primeiro CSV
        df = load_csvs(str(RAW_DIR / "*.csv"))
        prof = dataframe_profile(df)
        write_data_dictionary(prof, DOCS_DIR / "data_dictionary.md")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--only-dict", action="store_true", help="Gera somente o dicionário de dados")
    args = parser.parse_args()
    main(only_dict=args.only_dict)
