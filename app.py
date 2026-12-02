from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="Call QA and Compliance Demo")


class Segment(BaseModel):
    timestamp: str
    text: str


class Call(BaseModel):
    complete: bool = True
    segments: list[Segment] = Field(min_length=1)


@app.post("/score")
def score(call: Call):
    for segment in call.segments:
        if "this call may be recorded." in segment.text.casefold():
            return {"outcome": "pass", "evidence": segment.model_dump()}

    for segment in call.segments:
        if "[inaudible]" in segment.text.casefold():
            return {"outcome": "needs_review", "evidence": segment.model_dump()}

    if not call.complete:
        return {"outcome": "needs_review", "reason": "Transcript incomplete."}

    return {"outcome": "fail", "reason": "Disclosure absent from the complete transcript."}
