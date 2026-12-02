# Call QA and Compliance

A rules-based FastAPI demo that checks synthetic transcripts for a recording disclosure. It returns timestamped evidence when the disclosure is present or the transcript includes an inaudible segment.

## Run locally

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app:app --port 8002
```

Open http://127.0.0.1:8002/docs and try `POST /score`.

```json
{"complete":true,"segments":[{"timestamp":"00:00:04","text":"This call may be recorded."}]}
```

| Transcript case | Expected result | Evidence |
| --- | --- | --- |
| Disclosure present | `pass` | [Timestamped disclosure](screenshots/disclosure-pass.webp) |
| Disclosure omitted from a complete transcript | `fail` | [Missing disclosure](screenshots/disclosure-missing.webp) |
| Inaudible segment | `needs_review` | Change the example text to `[inaudible]` |
