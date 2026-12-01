from flask import Blueprint, request, jsonify
import pandas as pd
from services.dataset_store import load_csv, get_dataset, get_metadata
from utils.validation import validate_upload
from analytics.summary import overview, preview, describe
from analytics.numpy_ops import statistics, matrix_operation, correlation
from analytics.pandas_ops import transform, group_data, reshape, merge_frames

api = Blueprint("api", __name__)

def error(message, status=400):
    return jsonify({"error": str(message)}), status

@api.post("/upload")
def upload():
    try:
        f = request.files.get("file")
        name = validate_upload(f)
        dataset_id, df = load_csv(f, name)
        meta = get_metadata(dataset_id)
        return jsonify({"dataset_id": dataset_id, "overview": overview(df, name),
                        "preview": preview(df), "description": describe(df)})
    except Exception as e: return error(e)

@api.get("/<dataset_id>/overview")
def get_overview(dataset_id):
    try:
        df = get_dataset(dataset_id)
        return jsonify({"overview": overview(df, get_metadata(dataset_id)["filename"]),
                        "description": describe(df)})
    except Exception as e: return error(e, 404 if isinstance(e, KeyError) else 400)

@api.get("/<dataset_id>/data")
def get_data(dataset_id):
    try:
        df = get_dataset(dataset_id)
        start = max(0, int(request.args.get("start", 0)))
        limit = min(200, max(1, int(request.args.get("limit", 50))))
        return jsonify(preview(df, start, limit))
    except Exception as e: return error(e)

@api.post("/<dataset_id>/numpy/stats")
def numpy_stats(dataset_id):
    try:
        p = request.get_json(force=True)
        return jsonify(statistics(get_dataset(dataset_id), p["column"]))
    except Exception as e: return error(e)

@api.post("/<dataset_id>/numpy/correlation")
def numpy_corr(dataset_id):
    try:
        return jsonify(correlation(get_dataset(dataset_id), request.get_json(force=True)["columns"]))
    except Exception as e: return error(e)

@api.post("/numpy/matrix")
def numpy_matrix():
    try: return jsonify(matrix_operation(request.get_json(force=True)))
    except Exception as e: return error(e)

@api.post("/<dataset_id>/transform")
def pandas_transform(dataset_id):
    try:
        p = request.get_json(force=True)
        result = transform(get_dataset(dataset_id), p["action"], p.get("params", {}))
        # Save transformed result as a new in-memory dataset.
        import uuid
        from services.dataset_store import _store
        new_id = uuid.uuid4().hex[:12]
        _store[new_id] = {"df": result, "filename": "transformed.csv", "path": None}
        return jsonify({"dataset_id": new_id, "overview": overview(result, "transformed.csv"),
                        "preview": preview(result), "description": describe(result)})
    except Exception as e: return error(e)

@api.post("/<dataset_id>/groupby")
def pandas_groupby(dataset_id):
    try:
        p = request.get_json(force=True)
        return jsonify({"data": group_data(get_dataset(dataset_id), p["column"],
                                           p.get("metric"), p.get("operation", "count"))})
    except Exception as e: return error(e)

@api.post("/<dataset_id>/reshape")
def pandas_reshape(dataset_id):
    try:
        p = request.get_json(force=True)
        result = reshape(get_dataset(dataset_id), p["action"], p.get("params", {}))
        import uuid
        from services.dataset_store import _store
        new_id = uuid.uuid4().hex[:12]
        _store[new_id] = {"df": result, "filename": "reshaped.csv", "path": None}
        return jsonify({"dataset_id": new_id, "overview": overview(result, "reshaped.csv"),
                        "preview": preview(result), "description": describe(result)})
    except Exception as e: return error(e)

@api.post("/merge")
def pandas_merge():
    try:
        p = request.get_json(force=True)
        result = merge_frames(get_dataset(p["left_id"]), get_dataset(p["right_id"]), p)
        import uuid
        from services.dataset_store import _store
        new_id = uuid.uuid4().hex[:12]
        _store[new_id] = {"df": result, "filename": "merged.csv", "path": None}
        return jsonify({"dataset_id": new_id, "overview": overview(result, "merged.csv"),
                        "preview": preview(result), "description": describe(result)})
    except Exception as e: return error(e)

@api.get("/<dataset_id>/chart")
def chart_data(dataset_id):
    try:
        df = get_dataset(dataset_id)
        kind, col = request.args.get("kind", "histogram"), request.args.get("column")
        if col not in df.columns: raise ValueError("Select a valid column.")
        if kind == "histogram":
            import numpy as np
            x = pd.to_numeric(df[col], errors="coerce").dropna().to_numpy(dtype=float)
            counts, edges = np.histogram(x, bins=min(20, max(1, int(len(x)**0.5))))
            return jsonify({"labels": [round(float((edges[i]+edges[i+1])/2), 3) for i in range(len(counts))],
                            "values": counts.tolist()})
        if kind in ("bar", "pie"):
            counts = df[col].astype(str).value_counts().head(15)
            return jsonify({"labels": counts.index.tolist(), "values": counts.values.tolist()})
        if kind in ("line", "scatter"):
            y = pd.to_numeric(df[col], errors="coerce").dropna().head(500)
            return jsonify({"labels": list(range(len(y))), "values": y.tolist()})
        raise ValueError("Unsupported chart type.")
    except Exception as e: return error(e)
