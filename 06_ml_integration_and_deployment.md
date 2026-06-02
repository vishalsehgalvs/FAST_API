# 06 — ML Integration and Deployment

## Overview: The Full Stack System

```mermaid
flowchart TB
    subgraph Frontend["Streamlit Frontend (Streamlit Cloud)"]
        UI[User fills in car details form]
    end

    subgraph Backend["FastAPI Backend (Render)"]
        API[FastAPI /predict endpoint]
        Model[Loaded ML Model - scikit-learn]
    end

    UI -->|POST /predict - JSON body| API
    API --> Model
    Model -->|Predicted price| API
    API -->|JSON response with price| UI
```

---

## Project: Car Price Prediction API

### What it does

- User inputs car features: brand, model, year, mileage, fuel type, etc.
- The ML model (trained with scikit-learn) predicts the car's price
- FastAPI serves the model as an API endpoint
- Streamlit provides a web UI that calls the API

---

## Step 1: Train the ML Model

```python
# train.py
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
import pickle

# Load dataset
df = pd.read_csv("cars.csv")

# Encode categorical columns
le = LabelEncoder()
df["brand"] = le.fit_transform(df["brand"])
df["fuel_type"] = le.fit_transform(df["fuel_type"])

# Features and target
X = df[["brand", "year", "mileage", "fuel_type", "engine_cc"]]
y = df["price"]

# Train/test split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train model
model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# Save model to disk
with open("model.pkl", "wb") as f:
    pickle.dump(model, f)

print("Model saved as model.pkl")
```

---

## Step 2: Load the Model in FastAPI

```python
# services/ml_service.py
import pickle
import numpy as np

# Load the model once when the app starts (not on every request)
with open("model.pkl", "rb") as f:
    model = pickle.load(f)

def predict_car_price(features: list) -> float:
    """
    features: [brand_encoded, year, mileage, fuel_type_encoded, engine_cc]
    """
    input_array = np.array([features])
    prediction = model.predict(input_array)
    return round(float(prediction[0]), 2)
```

### Why load the model at startup, not in the route handler?

```mermaid
flowchart LR
    A[App starts] -->|once| B[Load model.pkl into memory]
    B --> C[Model stays in memory]
    C -->|each request - fast| D[Predict using loaded model]

    E[Bad approach] -->|every request - slow| F[Open and load model.pkl]
    F --> G[Memory overhead and slow]
```

Loading once at startup = **fast inference** on every request.

---

## Step 3: Pydantic Model for Prediction Request

```python
# models/prediction.py
from pydantic import BaseModel, Field

class CarPredictionRequest(BaseModel):
    brand: str
    year: int = Field(ge=1990, le=2025)
    mileage: int = Field(ge=0)
    fuel_type: str
    engine_cc: int = Field(gt=0)

class CarPredictionResponse(BaseModel):
    predicted_price: float
    currency: str = "USD"
    brand: str
    year: int
```

---

## Step 4: Prediction Route

```python
# routers/ml.py
from fastapi import APIRouter, HTTPException
from models.prediction import CarPredictionRequest, CarPredictionResponse
from services.ml_service import predict_car_price

router = APIRouter()

# Brand and fuel type encoding maps (must match training data)
BRAND_ENCODING = {"Toyota": 0, "Honda": 1, "BMW": 2, "Ford": 3}
FUEL_ENCODING = {"Petrol": 0, "Diesel": 1, "Electric": 2, "Hybrid": 3}

@router.post("/predict", response_model=CarPredictionResponse)
def predict_price(car: CarPredictionRequest):
    brand_code = BRAND_ENCODING.get(car.brand)
    fuel_code = FUEL_ENCODING.get(car.fuel_type)

    if brand_code is None:
        raise HTTPException(status_code=400, detail=f"Unknown brand: {car.brand}")
    if fuel_code is None:
        raise HTTPException(status_code=400, detail=f"Unknown fuel type: {car.fuel_type}")

    features = [brand_code, car.year, car.mileage, fuel_code, car.engine_cc]
    price = predict_car_price(features)

    return CarPredictionResponse(
        predicted_price=price,
        brand=car.brand,
        year=car.year
    )
```

---

## Step 5: Streamlit Frontend

```python
# streamlit_app.py
import streamlit as st
import requests

st.title("Car Price Predictor")
st.write("Enter car details to get an estimated price.")

# Form inputs
brand = st.selectbox("Brand", ["Toyota", "Honda", "BMW", "Ford"])
year = st.slider("Year", min_value=1990, max_value=2025, value=2018)
mileage = st.number_input("Mileage (km)", min_value=0, value=50000)
fuel_type = st.selectbox("Fuel Type", ["Petrol", "Diesel", "Electric", "Hybrid"])
engine_cc = st.number_input("Engine (cc)", min_value=500, value=1500)

if st.button("Predict Price"):
    payload = {
        "brand": brand,
        "year": year,
        "mileage": mileage,
        "fuel_type": fuel_type,
        "engine_cc": engine_cc
    }

    try:
        response = requests.post("https://your-api.onrender.com/ml/predict", json=payload)
        result = response.json()
        st.success(f"Estimated Price: ${result['predicted_price']:,.2f}")
    except Exception as e:
        st.error(f"Error calling API: {e}")
```

---

## Full System Architecture

```mermaid
graph TB
    subgraph Local["Development"]
        Train[train.py] -->|creates| PKL[model.pkl]
    end

    subgraph API["FastAPI Backend - Render"]
        PKL -->|loaded at startup| Service[ml_service.py]
        Router[routers/ml.py] --> Service
        Main[main.py] --> Router
    end

    subgraph Frontend["Streamlit App - Streamlit Cloud"]
        ST[streamlit_app.py]
    end

    ST -->|POST /ml/predict| Main
    Main -->|predicted price| ST
```

---

## Deploying FastAPI on Render

### Steps

1. Push your project to GitHub

2. Create a `requirements.txt`:

```
fastapi
uvicorn[standard]
pydantic
scikit-learn
numpy
pandas
```

3. Add a start command in `render.yaml` or Render dashboard:

```
uvicorn main:app --host 0.0.0.0 --port $PORT
```

4. On [render.com](https://render.com):
   - Create new **Web Service**
   - Connect your GitHub repo
   - Set **Build Command**: `pip install -r requirements.txt`
   - Set **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
   - Click **Deploy**

```mermaid
flowchart LR
    GitHub[GitHub Repo] -->|connects to| Render[Render.com]
    Render -->|installs deps| Build[pip install -r requirements.txt]
    Build -->|starts server| Start[uvicorn main:app]
    Start -->|serves at| URL[https://your-app.onrender.com]
```

---

## Deploying Streamlit on Streamlit Cloud

### Steps

1. Push Streamlit app to GitHub (can be same or separate repo)

2. Make sure `streamlit_app.py` is in the root

3. Add a `requirements.txt`:

```
streamlit
requests
```

4. On [share.streamlit.io](https://share.streamlit.io):
   - Sign in with GitHub
   - Click **New app**
   - Select your repo and branch
   - Set **Main file path**: `streamlit_app.py`
   - Click **Deploy**

5. Update the API URL in `streamlit_app.py` to point to your Render deployment

```mermaid
flowchart LR
    GitHub[GitHub Repo] -->|connects to| SC[Streamlit Cloud]
    SC -->|installs deps| Build[pip install -r requirements.txt]
    Build -->|runs| App[streamlit run streamlit_app.py]
    App -->|served at| URL[https://your-app.streamlit.app]
    App -->|calls| API[FastAPI on Render]
```

---

## Environment Variables (Best Practice)

Never hardcode API URLs. Use environment variables:

```python
# streamlit_app.py
import os

API_URL = os.getenv("API_URL", "http://localhost:8000")  # fallback for local dev
response = requests.post(f"{API_URL}/ml/predict", json=payload)
```

Set environment variables in:

- **Render**: Dashboard → Environment → Add key-value pairs
- **Streamlit Cloud**: App Settings → Secrets

---

## Quick Reference: Deployment Checklist

| Step             | FastAPI (Render)                               | Streamlit (Streamlit Cloud) |
| ---------------- | ---------------------------------------------- | --------------------------- |
| Code hosting     | GitHub                                         | GitHub                      |
| Entry point      | `main.py` with `app` var                       | `streamlit_app.py`          |
| Dependencies     | `requirements.txt`                             | `requirements.txt`          |
| Start command    | `uvicorn main:app --host 0.0.0.0 --port $PORT` | Auto-detected               |
| Environment vars | Render dashboard                               | Streamlit secrets           |
| Free tier        | Yes (spins down after inactivity)              | Yes                         |
| Custom domain    | Yes                                            | Yes                         |
