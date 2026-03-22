import pandas as pd
from flask import Flask, render_template, request, send_file
import os

app = Flask(__name__)

# Paths setup
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
CLEANED_FOLDER = os.path.join(BASE_DIR, "cleaned")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(CLEANED_FOLDER, exist_ok=True)

@app.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        file_name = request.form.get("output_name", "cleaned_data")
        file = request.files.get("file")

        if not file:
            return "No file uploaded", 400

        file_path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(file_path)

        # 1. Load Data
        if file.filename.endswith(".csv"):
            df = pd.read_csv(file_path, low_memory=False)
        elif file.filename.endswith(".xlsx"):
            df = pd.read_excel(file_path)

        # --- STRICT CLEANING START ---

        # A. Remove Duplicates
        df = df.drop_duplicates()

        # B. Strip extra spaces from string columns (Cleaning)
        df = df.applymap(lambda x: x.strip() if isinstance(x, str) else x)

        # C. DROP ROWS (Strict Method)
        # how='any' ka matlab hai: agar ek bhi cell null hai toh poori row drop kar do.
        df = df.dropna(how='any')

        # D. Column Names Formatting (Capitalize/Title)
        df.columns = [str(col).strip().replace("_", " ").title() for col in df.columns]

        # --- STRICT CLEANING END ---

        if not file_name.endswith(".csv"):
            file_name += ".csv"

        cleaned_path = os.path.join(CLEANED_FOLDER, file_name)
        df.to_csv(cleaned_path, index=False)

        return render_template('result.html', filename=file_name)

    return render_template("upload.html")

@app.route('/download/<filename>')
def download_file(filename):
    return send_file(os.path.join(CLEANED_FOLDER, filename), as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)