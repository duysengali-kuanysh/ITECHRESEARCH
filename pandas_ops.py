import pandas as pd
from analytics.summary import preview

def transform(df, action, params):
    if action == "sort":
        col = params["column"]
        return df.sort_values(col, ascending=bool(params.get("ascending", True)), na_position="last")
    if action == "filter":
        col, op, value = params["column"], params["operator"], params.get("value")
        s = df[col]
        if op in ("==", "!="):
            result = s.astype(str) == str(value)
            if op == "!=": result = ~result
        else:
            numeric = pd.to_numeric(s, errors="coerce")
            val = float(value)
            result = {"gt": numeric > val, "gte": numeric >= val,
                      "lt": numeric < val, "lte": numeric <= val}.get(op)
            if result is None: raise ValueError("Unsupported filter operator.")
        return df.loc[result]
    if action == "drop_missing":
        subset = params.get("columns") or None
        return df.dropna(subset=subset)
    if action == "fill_missing":
        col, value = params["column"], params.get("value", "")
        if value == "": raise ValueError("Provide a fill value.")
        return df.assign(**{col: df[col].fillna(value)})
    if action == "drop_duplicates":
        return df.drop_duplicates()
    if action == "astype":
        col, dtype = params["column"], params["dtype"]
        if dtype not in ("string", "int64", "float64", "bool"):
            raise ValueError("Allowed types: string, int64, float64, bool.")
        return df.assign(**{col: df[col].astype(dtype)})
    raise ValueError("Unknown transformation.")

def group_data(df, column, metric, operation):
    if operation not in ("count", "sum", "mean", "median", "min", "max"):
        raise ValueError("Unsupported aggregation.")
    if operation == "count":
        out = df.groupby(column, dropna=False).size().reset_index(name="value")
    else:
        values = df.groupby(column, dropna=False)[metric]
        out = getattr(values, operation)().reset_index(name="value")
    return [{"label": str(r[column]), "value": None if pd.isna(r["value"]) else float(r["value"])}
            for r in out.to_dict("records")]

def reshape(df, action, p):
    if action == "melt":
        return pd.melt(df, id_vars=p.get("id_vars") or None,
                       value_vars=p.get("value_vars") or None,
                       var_name=p.get("var_name", "variable"),
                       value_name=p.get("value_name", "value"))
    if action == "pivot":
        return df.pivot(index=p["index"], columns=p["columns"], values=p["values"]).reset_index()
    if action == "pivot_table":
        return pd.pivot_table(df, index=p["index"], columns=p["columns"],
                              values=p["values"], aggfunc=p.get("aggfunc", "mean"),
                              dropna=False).reset_index()
    raise ValueError("Unknown reshape operation.")

def merge_frames(left, right, p):
    how = p.get("how", "inner")
    if how not in ("inner", "left", "right", "outer"): raise ValueError("Invalid join type.")
    return pd.merge(left, right, on=p["on"], how=how, suffixes=("_left", "_right"))
