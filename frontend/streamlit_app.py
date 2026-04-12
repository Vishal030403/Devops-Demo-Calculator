import streamlit as st
import requests


API_URL = "http://backend-service:8000/calculate"

st.set_page_config(page_title="Scientific Calculator", layout="centered")

st.title("🧮 Scientific Calculator")
st.markdown("Enter a mathematical expression and get instant results")

# Session state for history
if "history" not in st.session_state:
    st.session_state.history = []

# Input field
expression = st.text_input(
    "Enter Expression",
    placeholder="e.g., sin(pi/2) + sqrt(16)"
)

col1, col2 = st.columns(2)

with col1:
    calculate = st.button("Calculate")

with col2:
    clear = st.button("Clear")

# Clear input/history
if clear:
    st.session_state.history = []
    st.experimental_rerun()

if calculate and expression:
    try:
        response = requests.post(API_URL, json={"expression": expression})

        st.write("STATUS:", response.status_code)
        st.write("RESPONSE:", response.text)

        if response.status_code == 200:
            result = response.json()["result"]
            st.success(f"Result: {result}")
        else:
            st.error(f"Error: {response.text}")

    except Exception as e:
        st.error(f"ERROR: {str(e)}")

# Quick buttons
st.markdown("### ⚡ Quick Functions")

quick_exprs = [
    "sin(pi/2)", "cos(0)", "tan(pi/4)",
    "sqrt(16)", "log(10)", "factorial(5)"
]

cols = st.columns(3)

for i, expr in enumerate(quick_exprs):
    if cols[i % 3].button(expr):
        st.session_state["quick_expr"] = expr

# Autofill from quick button
if "quick_expr" in st.session_state:
    expression = st.session_state["quick_expr"]
    st.text_input("Selected Expression", value=expression, disabled=True)

# History
st.markdown("### 📜 History")

if st.session_state.history:
    for expr, res in st.session_state.history:
        st.write(f"`{expr}` = **{res}**")
else:
    st.write("No history yet.")
    