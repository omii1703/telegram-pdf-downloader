import os
import fitz  # PyMuPDF
import psycopg2
import json
from datetime import datetime

# Config
pdf_folder = "downloads"  # Folder containing the PDFs

# Connect to PostgreSQL
conn = psycopg2.connect("postgresql://postgres:om77.it@localhost:5432/postgres")

cur = conn.cursor()

def extract_text(path):
    doc = fitz.open(path)
    text = ""
    for page in doc:
        text += page.get_text()
    return text.strip()

# Loop through PDFs and insert
for file in os.listdir(pdf_folder):
    if not file.endswith(".pdf"):
        continue

    # Categorize the file
    category = None
    if file.startswith("A0001"):
        category = "quality"
    elif "six sigma" in file.lower():
        category = "six_sigma"
    else:
        continue  # Skip other files

    path = os.path.join(pdf_folder, file)
    text = extract_text(path)

    if not text:
        continue

    metadata = {
        "filename": file,
        "path": path,
        "size_bytes": os.path.getsize(path)
    }

    cur.execute("""
        INSERT INTO pdf_documents (document_id, text, metadata_, document_category)
        VALUES (%s, %s, %s, %s)
    """, (
        file,
        text[:10000],  # Optional truncation to avoid overly large rows
        json.dumps(metadata),
        category
    ))
    conn.commit()
    print(f"✅ Inserted '{file}' into category '{category}'.")

cur.close()
conn.close()
print("🚀 Done! Selected PDFs inserted into the database.")
