from fastapi import FastAPI
import csv

app = FastAPI()


@app.get("/tenders")
def get_tenders():
    tenders = []
    try:
        with open("tenders.csv", newline='', encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                tenders.append(row)
    except FileNotFoundError:
        return {"error": "tenders.csv not found. Run main.py first."}

    return {"count": len(tenders), "data": tenders}
