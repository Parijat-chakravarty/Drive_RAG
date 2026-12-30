# Drive Assistant

This is my second AI assignment. It is a small app that reads files from a Google Drive folder and answers questions about them. Each answer shows which file it came from.

Demo video: https://drive.google.com/drive/folders/1dNjtdxi_3NPAZCe8b5c4PB4Op9rknliN?usp=sharing

## What it does

I can sync a Drive folder and then ask questions on a simple web page. It reads PDFs, Google Docs and text files, and uses OCR for scanned pages. If I edit, rename or delete a file, the next sync picks up the change. Files that can't be read are skipped, and files in the Restricted folder need an admin key.

## How it works

The text from each file is cut into small chunks and turned into embeddings using bge-small. When I ask a question, FAISS finds the 5 closest chunks and Gemini writes the answer from them. It is a basic RAG. The backend is FastAPI, and the data is stored in SQLite.

## How to run it (Mac)

First install Tesseract with `brew install tesseract`. Then run:
```
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Fill in `.env`, add your `service_account.json` file, and share your Drive folder with the service account email. Then start the server:

```
uvicorn api.main:app
```

Open http://127.0.0.1:8000 in the browser.

The two APIs are `POST /sync-drive` and `POST /ask`.

## Some questions I tried

**What is our refund policy?**
Customers can ask for a refund within 14 days of delivery. (Refund_Policy.pdf)

**How many earned leaves does an intern get?**
6. (Leave_Policy)

**When are supplier deliveries?**
Every Tuesday and Friday. (Supplier_Email.txt)

After I uploaded the new refund policy and synced again, the answer changed to 10 days.

## What could be better

It only uses vector search, there is just one admin key, and the table handling was made with my sample files in mind.
