# app_ui.py
import streamlit as st
import requests

# 1. Page Configuration & Styling
st.set_page_config(
    page_title="Personal Finance Planner",
    page_icon="💰",
    layout="centered"
)

st.title("💰 AI Personal Finance Planner")
st.write("Adjust the financial metrics below to instantly calculate your optimal monthly investment capacity using our live machine learning model.")

st.markdown("---")

# 2. Construct the Interactive Form Layout
st.subheader("📊 Your Financial Profile")

# Wrap inputs in a clean form component
with st.form("financial_form"):
    # Two-column layout for scannability
    col1, col2 = st.columns(2)
    
    with col1:
        age = st.slider("Your Age", min_value=18, max_value=100, value=25)
        annual_income = st.number_input("Annual Income ($)", min_value=0.0, value=50000.0, step=1000.0)
        dependents = st.number_input("Number of Dependents", min_value=0, max_value=10, value=0, step=1)
        
    with col2:
        current_savings = st.number_input("Total Current Savings ($)", min_value=0.0, value=5000.0, step=500.0)
        monthly_debt = st.number_input("Total Monthly Debt Payments ($)", min_value=0.0, value=200.0, step=50.0)

    # Form Submission Button
    submit_button = st.form_submit_button(label="Calculate Investment Capacity")

# 3. Handle Form Submission & API Request
if submit_button:
    # Package the frontend form values into the exact JSON format our FastAPI expects
    payload = {
        "age": int(age),
        "annual_income": float(annual_income),
        "dependents": int(dependents),
        "current_savings": float(current_savings),
        "monthly_debt": float(monthly_debt)
    }
    
    # URL pointing directly to our live running FastAPI backend service
    api_url = "http://127.0.0.1:8000/predict"
    
    with st.spinner("Analyzing profile with Machine Learning..."):
        try:
            # Send the data over the local network via POST request
            response = requests.post(api_url, json=payload)
            
            if response.status_code == 200:
                result = response.json()
                prediction = result["optimal_monthly_investment"]
                
                # Display the result to the user beautifully
                st.success("### 🎉 Analysis Complete!")
                st.metric(
                    label="Recommended Monthly Investment Capacity", 
                    value=f"${prediction:,.2f}"
                )
                st.info("💡 *Tip: Setting this amount aside automatically at the start of the month maximizes long-term compound interest growth.*")
            else:
                st.error(f"❌ Backend API returned an error code: {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            st.error("❌ Could not connect to the backend server. Make sure your FastAPI server is running on port 8000!")