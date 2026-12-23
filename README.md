# Heart Disease Prediction API

[Live API on Render](https://hdp-api-xgai.onrender.com) · [Swagger UI](https://hdp-api-xgai.onrender.com/docs) · [Health check](https://hdp-api-xgai.onrender.com/health) · [Model info](https://hdp-api-xgai.onrender.com/info)

Ostad Module 17 assignment. This FastAPI app uses a Random Forest classifier
to predict the binary target in the [Kaggle Heart Disease Dataset](https://www.kaggle.com/datasets/johnsmith88/heart-disease-dataset).
The Docker image includes the trained model, so you can run the API without
downloading the dataset or training anything.

Use synthetic inputs only. This course demo is unsuitable for diagnosis or medical decisions.

The root URL redirects to Swagger UI. The first request after a period of
inactivity may take a minute while the free Render service starts up.

## Run with Docker

Start Docker and run these commands from a terminal.

```bash
git clone https://github.com/nazmulh0/heart-disease-prediction-api.git
cd heart-disease-prediction-api
docker-compose build
docker-compose up
```

Open [Swagger UI](http://localhost:8000/docs). Expand **POST /predict**, choose
**Try it out**, and click **Execute** to submit the example. Use a second
terminal for the curl commands below. Run `docker-compose down` to stop the service.

If your installation uses the Compose plugin, use `docker compose` in place of
`docker-compose`.

## API

| Method | Path | Response |
| --- | --- | --- |
| GET | `/health` | `{"status":"ok"}` once the model has loaded |
| GET | `/info` | Model type and the 13 feature names in training order |
| POST | `/predict` | `heart_disease` as a JSON boolean |

```bash
BASE_URL=http://localhost:8000
curl "$BASE_URL/health"
curl "$BASE_URL/info"
curl -X POST "$BASE_URL/predict" \
  -H "Content-Type: application/json" \
  -d '{
    "age": 52, "sex": 1, "cp": 1, "trestbps": 125, "chol": 215,
    "fbs": 0, "restecg": 1, "thalach": 165, "exang": 0,
    "oldpeak": 0.8, "slope": 2, "ca": 0, "thal": 2
  }'
```

To test the deployed service, replace the first line with
`BASE_URL=https://hdp-api-xgai.onrender.com`.
The included model returns `{"heart_disease":true}` for this example.
Following the dataset description, class 1 maps to `true` and class 0 to
`false`. All 13 numeric fields are required. Missing fields, unknown fields
and invalid codes return HTTP 422. See [the schema](app/schemas.py) for units and bounds.

## Develop and test with uv

From the repository root, use [uv](https://docs.astral.sh/uv/) with Python 3.13.

```bash
uv sync --locked
uv run python -m pytest -q
uv run uvicorn app.main:app --reload
```

Stop the Docker service before starting Uvicorn on the same port.
After changing runtime dependencies, refresh the Docker requirements with
`uv export --locked --no-dev --no-hashes --no-annotate -o requirements.txt`.

## Reproduce the model

1. Run `uv run scripts/download_data.py` to download version 2 from Kaggle
   and verify the checksum of `data/heart.csv`. The CSV stays local.
2. Open [the training notebook](notebooks/train_model.ipynb) in VS Code with
   the Jupyter extension. Select the project's `.venv` Python kernel and run all cells.
3. The last cell writes [the model and feature order](model/heart_model.joblib)
   and verifies that reloading the file preserves all test predictions.
   Rebuild the container with `docker-compose up --build` after retraining.

The notebook removes 723 duplicate rows from 1,025 records before splitting
the 302 unique rows. It compares four classifiers on 241 training rows using
stratified five-fold cross-validation with seed 42.

| Classifier | Mean validation accuracy |
| --- | ---: |
| Random Forest | 84.64% |
| Logistic Regression | 83.79% |
| K-Nearest Neighbors | 82.98% |
| Decision Tree | 78.01% |

Random Forest had the highest mean score. It classified 46 of 61 held-out
rows correctly (75.41%). This small test set limits how broadly the result applies.

## Deploy on Render

1. Create a Web Service and connect the GitHub repository on branch `main`.
2. Select Docker, leave the root directory at the repository root, and use
   `./Dockerfile` with build context `.`.
3. Choose the Free instance and set the health check path to `/health`.
   The image starts Uvicorn on `0.0.0.0` using Render's `PORT` environment variable.
4. Once the service is live, set `BASE_URL` to its HTTPS origin and repeat
   the curl requests above. Open `/docs` for the interactive API.
