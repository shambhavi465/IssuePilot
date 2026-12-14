"""
FastAPI backend for IssuePilot triage inference, metrics, and experiments.
"""
import json
import sys
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from ml.predict import load_artifacts, predict_all

MODELS_DIR = ROOT / "models"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load model artifacts once on startup."""
    print("Loading IssuePilot models into memory...")
    load_artifacts()
    yield
    print("Shutting down IssuePilot backend.")


app = FastAPI(
    title="IssuePilot API",
    description="Explainable ML-based GitHub issue triage API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class IssueRequest(BaseModel):
    title: str = Field(..., example="App crashes on startup")
    body: str = Field("", example="Clicking icon triggers NullPointerException")


class TermWeight(BaseModel):
    term: str
    weight: float


class TaskPrediction(BaseModel):
    label: str
    confidence: float
    second_label: Optional[str] = None
    second_conf: Optional[float] = None
    explanation: list[TermWeight]


class SimilarIssue(BaseModel):
    number: int
    title: str
    repo: str
    url: str
    similarity: float
    likely_duplicate: bool = False


class PredictResponse(BaseModel):
    issue_type: TaskPrediction
    priority: TaskPrediction
    category: TaskPrediction
    similar_issues: list[SimilarIssue] = Field(default_factory=list)


@app.get("/health")
def health():
    return {"status": "ok", "service": "IssuePilot API"}


@app.post("/predict", response_model=PredictResponse)
def predict(req: IssueRequest):
    if not req.title.strip():
        raise HTTPException(status_code=400, detail="Title cannot be empty")
    try:
        return predict_all(req.title, req.body)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/metrics")
def get_metrics():
    metrics_path = MODELS_DIR / "metrics.json"
    if not metrics_path.exists():
        raise HTTPException(status_code=404, detail="Metrics file not found. Run ml/train.py first.")
    with open(metrics_path, "r") as f:
        return json.load(f)


@app.get("/experiments")
def get_experiments():
    exp_path = MODELS_DIR / "experiments.json"
    if not exp_path.exists():
        raise HTTPException(status_code=404, detail="Experiments file not found. Run ml/evaluate.py first.")
    with open(exp_path, "r") as f:
        return json.load(f)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8001)
