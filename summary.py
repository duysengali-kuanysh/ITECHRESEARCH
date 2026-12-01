import numpy as np
import pandas as pd

def json_value(v):
    if pd.isna(v):
        return None
    if isinstance(v, (np.integer,)): return int(v)
    if isinstance(v, (np.floating,)): return float(v)
    if isinstance(v, (np.bool_,)): return bool(v)
    if hasattr(v, "isoformat"): return v.isoformat()
    return v.item() if isinstance(v, np.generic) else v

def overview(df, filename):
    return {
        "filename": filename, "rows": int(df.shape[0]), "columns": int(df.shape[1]),
        "missing": int(df.isna().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
        "memory_bytes": int(df.memory_usage(deep=True).sum()),
        "column_info": [{"name": str(c), "dtype": str(df[c].dtype),
                         "missing": int(df[c].isna().sum()),
                         "unique": int(df[c].nunique(dropna=True))}
                        for c in df.columns]
    }

def preview(df, start=0, limit=50):
    chunk = df.iloc[start:start+limit]
    return {"columns": [str(c) for c in df.columns],
            "rows": [[json_value(v) for v in row] for row in chunk.itertuples(index=False, name=None)],
            "start": int(start), "total": int(len(df))}

def describe(df):
    numeric = df.select_dtypes(include=[np.number])
    if numeric.empty: return []
    desc = numeric.describe(percentiles=[.25, .5, .75]).T.reset_index()
    desc = desc.rename(columns={"index":"column"})
    return [{str(k): json_value(v) for k,v in row.items()} for row in desc.to_dict("records")]
