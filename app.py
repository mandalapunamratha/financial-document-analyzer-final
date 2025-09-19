import os
import tempfile
from pathlib import Path
from typing import Dict, Any
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse

try:
    from crewai import Crew, Process  # type: ignore
    from agents import build_crewai_task  # type: ignore
    CREW_AVAILABLE = True
except Exception:
    CREW_AVAILABLE = False

def extract_text_fallback(file_path: str) -> str:
    text = ""
    try:
        if str(file_path).lower().endswith(".txt"):
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
        else:
            import PyPDF2  # type: ignore
            with open(file_path, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    text += page.extract_text() or ""
    except Exception as e:
        raise RuntimeError(f"Failed to extract text: {e}")
    if not text.strip():
        raise RuntimeError("No text extracted from the document.")
    return text

def simple_rules_analysis(text: str) -> Dict[str, Any]:
    import re
    out = {}
    rev = re.findall(r"revenue[^0-9$₹€¥]*([\$₹€¥]?\s?[0-9][0-9,\.]*)", text, flags=re.I)
    prof = re.findall(r"(?:net\s+income|profit)[^0-9$₹€¥]*([\$₹€¥]?\s?[0-9][0-9,\.]*)", text, flags=re.I)
    eps = re.findall(r"EPS[^0-9\-]*([-+]?[0-9][0-9,\.]*)", text, flags=re.I)
    def clean(nums):
        res = []
        for n in nums:
            n = n.replace(",", "").replace(" ", "").replace("₹","").replace("$","").replace("€","").replace("¥","")
            try:
                res.append(float(n))
            except:
                pass
        return res
    out["revenues"] = clean(rev)[:5]
    out["profits"] = clean(prof)[:5]
    out["eps"] = clean(eps)[:5]
    tone_pos = len(re.findall(r"\b(record|strong|growth|beat|above guidance)\b", text, re.I))
    tone_neg = len(re.findall(r"\b(loss|decline|below|miss|challenges)\b", text, re.I))
    out["tone"] = "positive" if tone_pos >= tone_neg else "cautious"
    return out

app = FastAPI(title="Financial Document Analyzer (Fixed)")

@app.get("/health")
def health():
    return {"status": "ok", "mode": "full" if CREW_AVAILABLE else "lite"}

@app.post("/analyze")
async def analyze(file: UploadFile = File(...)):
    suffix = Path(file.filename).suffix or ".pdf"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        data = await file.read()
        tmp.write(data)
        tmp_path = tmp.name

    try:
        if CREW_AVAILABLE:
            task = build_crewai_task()
            result = task(tmp_path)
            return JSONResponse({"mode": "full", "result": result})
        else:
            text = extract_text_fallback(tmp_path)
            result = simple_rules_analysis(text)
            return JSONResponse({"mode": "lite", "result": result})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        try:
            os.unlink(tmp_path)
        except Exception:
            pass

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)