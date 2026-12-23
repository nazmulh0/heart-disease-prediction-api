from pathlib import Path

import joblib
from fastapi import FastAPI
from fastapi.responses import RedirectResponse

from .schemas import PredictionInput, PredictionResponse

MODEL_PATH = Path(__file__).resolve().parents[1] / "model" / "heart_model.joblib"
bundle = joblib.load(MODEL_PATH)
model = bundle["model"]
features = bundle["features"]

if features != list(PredictionInput.model_fields) or len(features) != model.n_features_in_:
    raise RuntimeError("The API schema and trained model have different features.")

app = FastAPI(
    title="Heart Disease Prediction API",
    description="Course demo for synthetic inputs. Do not submit patient data or use for diagnosis.",
    version="0.1.0",
)


@app.get("/", include_in_schema=False)
def root() -> RedirectResponse:
    return RedirectResponse(url="/docs")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/info")
def info() -> dict[str, str | list[str]]:
    return {"model_type": type(model).__name__, "features": features}


@app.post("/predict")
def predict(payload: PredictionInput) -> PredictionResponse:
    """Return true when the model predicts class 1."""
    row = [getattr(payload, name) for name in features]
    prediction = model.predict([row])[0]
    return PredictionResponse(heart_disease=bool(prediction == 1))
