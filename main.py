import os, json, uuid, datetime, csv
from fastapi import FastAPI, UploadFile, File, Form, Header, HTTPException
from fastapi.responses import FileResponse

app = FastAPI()

PROFILES = ["X10", "X11", "X12", "X14", "K20", "K30"]

DATA_DIR = os.getenv("DATA_DIR", "/data")
IMAGES_DIR = os.path.join(DATA_DIR, "images")
CSV_PATH = os.path.join(DATA_DIR, "captures.csv")

TOKENS = os.getenv("POTUZ_TOKENS", "1234").split(",")

def auth(header):
    if not header or not header.startswith("Bearer "):
        raise HTTPException(status_code=401)
    token = header.replace("Bearer ", "")
    if token not in TOKENS:
        raise HTTPException(status_code=401)

def ensure():
    os.makedirs(IMAGES_DIR, exist_ok=True)
    if not os.path.exists(CSV_PATH):
        with open(CSV_PATH, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow([
                "id","created_at","profile","side","ref","notes","path"
            ])

@app.get("/api/profiles")
def profiles(authorization: str = Header(None)):
    auth(authorization)
    return {"profiles": PROFILES}

@app.post("/api/captures")
async def capture(
    meta_json: str = Form(...),
    image: UploadFile = File(...),
    authorization: str = Header(None)
):
    auth(authorization)
    ensure()

    meta = json.loads(meta_json)
    cid = str(uuid.uuid4())
    ts = datetime.datetime.utcnow().isoformat()

    path = f"{IMAGES_DIR}/{cid}.jpg"
    with open(path, "wb") as f:
        f.write(await image.read())

    with open(CSV_PATH, "a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow([
            cid,
            ts,
            meta["profile_id"],
            meta["side"],
            meta["has_reference_object"],
            meta.get("notes",""),
            path
        ])

    return {"id": cid}

@app.get("/api/export.csv")
def export(authorization: str = Header(None)):
    auth(authorization)
    return FileResponse(CSV_PATH)
