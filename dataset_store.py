import uuid
import pandas as pd
from utils.config import DATA_DIR
import os

_store = {}

def load_csv(file_storage, filename):
    dataset_id = uuid.uuid4().hex[:12]
    path = os.path.join(DATA_DIR, f"{dataset_id}_{filename}")
    file_storage.save(path)
    try:
        df = pd.read_csv(path)
    except Exception:
        os.remove(path)
        raise ValueError("Could not parse this CSV. Check its delimiter, encoding, and contents.")
    if df.empty and len(df.columns) == 0:
        raise ValueError("CSV contains no tabular data.")
    _store[dataset_id] = {"df": df, "filename": filename, "path": path}
    return dataset_id, df

def get_dataset(dataset_id):
    if dataset_id not in _store:
        raise KeyError("Dataset not found. Upload it again to start a new session.")
    return _store[dataset_id]["df"]

def get_metadata(dataset_id):
    return _store[dataset_id]
