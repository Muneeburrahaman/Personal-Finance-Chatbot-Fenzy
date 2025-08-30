import streamlit as st
import sys
import os

# Add the 'backend' folder to the Python path so we can find main.py
sys.path.append(os.path.abspath('./backend'))
try:
    from main import chatbot
except ImportError as e:
    st.error(f"Could not import the chatbot instance from backend/main.py. Error: {e}")
    st.stop()

# --- Page Configuration ---
st.set_page_config(
    page_title="Finzy",
    page_icon="💰",
    layout="centered"
)

# --- Initialize Session State for the Expense Calculator ---
if 'food' not in st.session_state: st.session_state.food = 0.0
if 'rent' not in st.session_state: st.session_state.rent = 0.0
if 'transport' not in st.session_state: st.session_state.transport = 0.0
if 'other' not in st.session_state: st.session_state.other = 0.0

# --- Callback function to reset expenses ---
def reset_expenses():
    st.session_state.food = 0.0
    st.session_state.rent = 0.0
    st.session_state.transport = 0.0
    st.session_state.other = 0.0

# --- Page Rendering Functions ---
def render_chatbot_page():
    """Renders the main chatbot interface."""
    st.header("Financial Advice & Planning")
    
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Text input and chat logic
    if prompt := st.chat_input("Ask about budgeting, savings, or investments..."):
        # Add user message to history and display it
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Generate and display assistant response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response_text = chatbot.process_query(prompt)
            st.markdown(response_text)
            
        # Add assistant response to history
        st.session_state.messages.append({"role": "assistant", "content": response_text})

def render_loan_calculator_page():
    """Renders the loan calculator page."""
    st.header("Calculate Your Loan Payments")
    loan_amount = st.number_input("Loan Amount (₹)", min_value=1000, step=1000, value=100000)
    annual_rate = st.slider("Annual Interest Rate (%)", min_value=1.0, max_value=25.0, step=0.1, value=8.5)
    years = st.number_input("Loan Term (Years)", min_value=1, max_value=30, step=1, value=5)
    if st.button("Calculate Monthly Payment", type="primary"):
        monthly_payment = chatbot.utils.calculate_monthly_payment(loan_amount, annual_rate / 100, years)
        st.success(f"Your estimated monthly payment (EMI) is: **₹{monthly_payment:,.2f}**")

# --- Main App ---
def main():
    st.title("💰 Finzy")
    
    with st.sidebar:
        st.header("Navigation")
        if 'page' not in st.session_state:
            st.session_state.page = 'Chatbot'

        if st.button("Financial Advice (Chatbot)"):
            st.session_state.page = 'Chatbot'
        if st.button("Loan Calculator"):
            st.session_state.page = 'Loan Calculator'
        
        st.divider()
        st.header("Expense Calculator")
        
        st.number_input("Food (₹)", key="food", min_value=0.0, step=50.0)
        st.number_input("Rent/EMI (₹)", key="rent", min_value=0.0, step=100.0)
        st.number_input("Transport (₹)", key="transport", min_value=0.0, step=50.0)
        st.number_input("Other (₹)", key="other", min_value=0.0, step=100.0)
        
        total_expenses = st.session_state.food + st.session_state.rent + st.session_state.transport + st.session_state.other
        st.metric(label="Total Monthly Expenses", value=f"₹{total_expenses:,.2f}")
        
        st.button("Reset Expenses", on_click=reset_expenses)

        st.divider()
        st.header("API Status")
        openrouter_status = "✅ Connected" if chatbot.client else "❌ Not configured"
        watson_status = "✅ Connected" if chatbot.nlu_service else "❌ Not configured"
        st.write(f"OpenRouter: {openrouter_status}")
        st.write(f"IBM Watson NLU: {watson_status}")
    
    # --- Page Routing ---
    if st.session_state.page == 'Chatbot':
        render_chatbot_page()
    elif st.session_state.page == 'Loan Calculator':
        render_loan_calculator_page()

if __name__ == "__main__":
    main()