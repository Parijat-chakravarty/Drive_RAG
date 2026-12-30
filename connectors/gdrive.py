import os
from google.oauth2 import service_account
from googleapiclient.discovery import build

GDOC = "application/vnd.google-apps.document"
DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
FOLDER = "application/vnd.google-apps.folder"

def service():
    creds = service_account.Credentials.from_service_account_file(
        os.getenv("GOOGLE_KEY_FILE", "service_account.json"),
        scopes=["https://www.googleapis.com/auth/drive.readonly"])
    return build("drive", "v3", credentials=creds, cache_discovery=False)

def list_files(svc, folder_id, path=""):
    token = None
    while True:
        r = svc.files().list(
            q=f"'{folder_id}' in parents and trashed=false", pageToken=token,
            fields="nextPageToken, files(id,name,mimeType,modifiedTime,md5Checksum)").execute()
        for f in r.get("files", []):
            if f["mimeType"] == FOLDER:
                yield from list_files(svc, f["id"], f"{path}/{f['name']}".strip("/"))
            else:
                yield {**f, "folder": path}
        token = r.get("nextPageToken")
        if not token:
            return

def download(svc, f):
    if f["mimeType"] == GDOC:  # Google Docs must be exported
        return svc.files().export(fileId=f["id"], mimeType=DOCX).execute(), ".docx"
    data = svc.files().get_media(fileId=f["id"]).execute()
    return data, os.path.splitext(f["name"])[1].lower()
