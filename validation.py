from werkzeug.utils import secure_filename
from utils.config import ALLOWED_EXTENSIONS, MAX_FILE_BYTES

def validate_upload(file):
    if not file or not file.filename:
        raise ValueError("Choose a CSV file.")
    name = secure_filename(file.filename)
    if not name or "." not in name or name.rsplit(".", 1)[1].lower() not in ALLOWED_EXTENSIONS:
        raise ValueError("Only .csv files are supported.")
    file.seek(0, 2)
    size = file.tell()
    file.seek(0)
    if size > MAX_FILE_BYTES:
        raise ValueError("File exceeds the 50 MB upload limit.")
    if size == 0:
        raise ValueError("The uploaded file is empty.")
    return name
