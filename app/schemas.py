from pydantic import BaseModel, ConfigDict, Field


class PredictionInput(BaseModel):
    """Use numeric feature codes from the Kaggle heart.csv dataset."""

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        allow_inf_nan=False,
        json_schema_extra={
            "examples": [
                {
                    "age": 52,
                    "sex": 1,
                    "cp": 1,
                    "trestbps": 125,
                    "chol": 215,
                    "fbs": 0,
                    "restecg": 1,
                    "thalach": 165,
                    "exang": 0,
                    "oldpeak": 0.8,
                    "slope": 2,
                    "ca": 0,
                    "thal": 2,
                }
            ]
        },
    )

    age: int = Field(gt=0, le=120, description="Age in years")
    sex: int = Field(ge=0, le=1, description="Sex code")
    cp: int = Field(ge=0, le=3, description="Chest pain type")
    trestbps: int = Field(gt=0, le=500, description="Resting blood pressure in mmHg")
    chol: int = Field(gt=0, le=2000, description="Serum cholesterol in mg/dL")
    fbs: int = Field(ge=0, le=1, description="Fasting blood sugar above 120 mg/dL")
    restecg: int = Field(ge=0, le=2, description="Resting ECG code")
    thalach: int = Field(gt=0, le=400, description="Maximum heart rate achieved")
    exang: int = Field(ge=0, le=1, description="Exercise-induced angina code")
    oldpeak: float = Field(ge=0, le=100, description="Exercise-induced ST depression")
    slope: int = Field(ge=0, le=2, description="Peak exercise ST segment slope code")
    ca: int = Field(ge=0, le=4, description="Major vessel code")
    thal: int = Field(ge=0, le=3, description="Thal code")


class PredictionResponse(BaseModel):
    heart_disease: bool
