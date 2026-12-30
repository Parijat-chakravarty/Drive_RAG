import sqlite3, faiss, numpy as np

def db():
    c = sqlite3.connect("rag.db")
    c.execute("CREATE TABLE IF NOT EXISTS docs(id TEXT PRIMARY KEY, name TEXT, folder TEXT, sig TEXT, status TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS chunks(doc_id TEXT, text TEXT, vec BLOB)")
    return c

def search(c, qvec, is_admin, k=5):
    rows = c.execute("SELECT d.name, d.folder, c.text, c.vec FROM chunks c JOIN docs d ON d.id=c.doc_id").fetchall()
    # metadata filter: old files are hidden, Restricted is for admins only
    rows = [r for r in rows if not r[1].startswith("Archive")
            and (is_admin or not r[1].startswith("Restricted"))]
    if not rows:
        return []
    vecs = np.stack([np.frombuffer(r[3], dtype="float32") for r in rows])
    index = faiss.IndexFlatIP(vecs.shape[1])
    index.add(vecs)
    _, ids = index.search(qvec, min(k, len(rows)))
    return [{"file": rows[i][0], "text": rows[i][2]} for i in ids[0]]
