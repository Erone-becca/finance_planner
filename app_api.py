# app_api.py
from fastapi import FastAPI
from pydantic import BaseModel, Field
import joblib
import numpy as np

# 1. Initialize the FastAPI application instance
app = FastAPI(
    title="Personal Finance Predictor API", 
    description="Backend ML service for predicting optimal monthly investment capacity."
)

# 2. Load our trained machine learning model into memory
try:
    model = joblib.load("finance_model.joblib")
    print("🚀 ML Model loaded successfully into FastAPI!")
except Exception as e:
    print(f"❌ Error loading model: {e}")

# 3. Define the Input Data Schema using Pydantic
# This acts as a strict guardrail, validating user inputs before they ever hit our model.
class FinancialProfile(BaseModel):
    age: int = Field(..., ge=18, le=100, description="Age must be between 18 and 100")
    annual_income: float = Field(..., ge=0, description="Annual income cannot be negative")
    dependents: int = Field(..., ge=0, le=10, description="Dependents must be between 0 and 10")
    current_savings: float = Field(..., ge=0, description="Current savings cannot be negative")
    monthly_debt: float = Field(..., ge=0, description="Monthly debt payments cannot be negative")

# 4. Create the core prediction endpoint
@app.post("/predict")
def predict_investment(profile: FinancialProfile):
    # Calculate the engineered feature (DTI Ratio) exactly like we did during training
    # Handle division by zero gracefully if income is zero
    if profile.annual_income > 0:
        monthly_income = profile.annual_income / 12
        dti_ratio = (profile.monthly_debt / monthly_income) * 100
    else:
        dti_ratio = 0.0

    # Arrange features into the precise 2D shape/order expected by the Scikit-Learn pipeline
    # Order: ['age', 'annual_income', 'dependents', 'current_savings', 'dti_ratio']
    features = np.array([[
        profile.age,
        profile.annual_income,
        profile.dependents,
        profile.current_savings,
        dti_ratio
    ]])

    # Generate the prediction from our Random Forest pipeline
    prediction = model.predict(features)[0]

    # Return the clean prediction result as JSON
    return {
        "status": "success",
        "optimal_monthly_investment": round(float(prediction), 2)
    }

# Quick testing endpoint to ensure the server is alive
@app.get("/")
def read_root():
    return {"message": "Finance Planner API is running smoothly!"}