# DataLab — NumPy & Pandas Analytics Platform

A modular Flask + vanilla HTML/CSS/JS analytics application. CSV ingestion, summaries,
transformations, grouping, reshaping, matrix math and statistical calculations are performed
with **Pandas and NumPy**. The browser only handles interaction and Canvas rendering.

## Requirements
- Python 3.10+
- pip

## Run locally
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

## Project layout
```text
app.py
routes/api.py
services/dataset_store.py
analytics/{summary,numpy_ops,pandas_ops}.py
utils/{config,validation}.py
frontend/{index.html,styles.css,app.js}
uploads/
```

## API
- `POST /api/upload` multipart `file`
- `GET /api/<id>/overview`
- `GET /api/<id>/data?start=0&limit=50`
- `POST /api/<id>/numpy/stats` `{ "column": "amount" }`
- `POST /api/<id>/numpy/correlation` `{ "columns": ["x","y"] }`
- `POST /api/numpy/matrix` `{ "operation":"dot", "a":[[1,2]], "b":[[3],[4]] }`
- `POST /api/<id>/transform` `{ "action":"sort", "params":{"column":"amount","ascending":false} }`
- `POST /api/<id>/groupby` `{ "column":"category", "operation":"count" }`
- `POST /api/<id>/reshape` `{ "action":"melt", "params":{"id_vars":["id"]} }`
- `POST /api/merge` `{ "left_id":"...", "right_id":"...", "on":"id", "how":"inner" }`
- `GET /api/<id>/chart?kind=histogram&column=amount`

## Notes
Datasets are held in process memory for the active server session; uploaded CSV originals are
stored in `uploads/`. Restarting the server clears in-memory dataset IDs. This starter is intended
for local development, not multi-user production deployment. For production, add authentication,
persistent dataset metadata/storage, CSRF protection, rate limiting, background jobs, and a
production WSGI server. Do not expose the Flask development server publicly.
