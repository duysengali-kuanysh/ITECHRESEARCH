import numpy as np
import pandas as pd

def numeric_values(df, column):
    if column not in df.columns: raise ValueError("Unknown column.")
    values = pd.to_numeric(df[column], errors="coerce").dropna().to_numpy(dtype=float)
    if values.size == 0: raise ValueError("Column has no numeric values.")
    return values

def statistics(df, column):
    x = numeric_values(df, column)
    return {"column": column, "count": int(x.size), "mean": float(np.mean(x)),
            "median": float(np.median(x)), "std": float(np.std(x)),
            "variance": float(np.var(x)), "min": float(np.min(x)),
            "max": float(np.max(x)),
            "percentiles": {str(p): float(np.percentile(x, p)) for p in [10,25,50,75,90]}}

def matrix_operation(payload):
    a = np.asarray(payload.get("a"), dtype=float)
    b = np.asarray(payload.get("b", []), dtype=float)
    op = payload.get("operation", "dot")
    if a.ndim != 2: raise ValueError("Matrix A must be a 2D array.")
    if op == "transpose": result = a.T
    elif op == "dot":
        if b.ndim != 2: raise ValueError("Matrix B must be a 2D array.")
        result = np.dot(a, b)
    elif op == "determinant":
        if a.shape[0] != a.shape[1]: raise ValueError("Determinant requires a square matrix.")
        result = np.array([[np.linalg.det(a)]])
    elif op == "inverse":
        if a.shape[0] != a.shape[1]: raise ValueError("Inverse requires a square matrix.")
        result = np.linalg.inv(a)
    elif op == "norm": result = np.array([[np.linalg.norm(a)]])
    elif op == "solve":
        if b.ndim not in (1,2): raise ValueError("Vector/matrix B is required.")
        result = np.linalg.solve(a, b)
    else: raise ValueError("Unsupported matrix operation.")
    return {"result": np.asarray(result).tolist(), "shape": list(np.asarray(result).shape)}

def correlation(df, columns):
    numeric = df[columns].apply(pd.to_numeric, errors="coerce")
    corr = numeric.corr(method="pearson")
    return {"columns": [str(c) for c in corr.columns],
            "values": corr.where(pd.notna(corr), None).values.tolist()}
