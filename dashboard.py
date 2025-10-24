import streamlit as st
import pandas as pd
import plotly.express as px
import json
from openai import OpenAI

# --- Page Configuration ---
st.set_page_config(layout="wide", page_title="DriveCoach Debrief")
st.title("🚗 DriveCoach: AI Performance Debrief")

# --- Helper Functions (with Caching) ---
@st.cache_data
def load_data():
    """Loads all analysis files safely."""
    try:
        fused_df = pd.read_csv("fused_session_data.csv")
        with open("analysis_report.json") as f:
            report = json.load(f)
        return fused_df, report
    except FileNotFoundError:
        return None, None

def get_rag_context(df, report):
    """Creates a text-based context for the AI model."""
    context = "--- START CONTEXT ---\n"
    context += "## Key Insights Found:\n"
    for insight in report['insights']:
        context += f"- {insight}\n"
    
    context += "\n## Data Summary:\n"
    context += df[['speed', 'brake', 'throttle', 'stress', 'fatigue']].describe().to_string()
    context += "\n--- END CONTEXT ---"
    return context

# --- Main Application ---
fused_df, report = load_data()

if fused_df is None or report is None:
    st.error("Analysis files not found! Please run `python analysis_engine.py` first.")
else:
    # --- Pillar 1: Key Insights ---
    st.header("Executive Summary: Key Insights")
    st.info("Your AI coach analyzed your session and found these key cognitive-performance correlations.")
    
    for insight in report['insights']:
        st.warning(f"💡 {insight}")

    # --- Pillar 2: Interactive Timeline ---
    st.header("Full Session Timeline")
    st.info("Explore your entire session. Zoom in and double-click to reset.")
    
    # Create a long-form DataFrame for easier plotting with Plotly
    plot_df = fused_df.melt(
        id_vars=['timestamp'], 
        value_vars=['speed', 'brake', 'throttle', 'stress', 'fatigue'],
        var_name='Metric', 
        value_name='Value'
    )
    
    fig = px.line(
        plot_df, 
        x='timestamp', 
        y='Value', 
        color='Metric',
        facet_row='Metric',  # Creates separate subplots
        title="Fused Telemetry & Cognitive Data"
    )
    
    # Improve layout
    fig.update_layout(height=800, showlegend=False)
    fig.update_yaxes(matches=None) # Allow y-axes to have different scales
    st.plotly_chart(fig, use_container_width=True)

    # --- Pillar 3: AI Coach Chat (RAG) ---
    st.header("💬 Ask Your AI Coach")
    st.info("Ask a question about your performance. The AI will use your session data to answer.")

    # Get OpenAI API Key
    api_key = st.text_input("Enter your OpenAI API Key to enable the coach:", type="password")

    if api_key:
        query = st.text_input("Ask a question:", "Why was my stress high during the session?")
        
        if st.button("Get Answer"):
            with st.spinner("AI Coach is analyzing your data..."):
                try:
                    # 1. Create the RAG context
                    rag_context = get_rag_context(fused_df, report)
                    
                    # 2. Prepare the prompt
                    system_prompt = "You are 'DriveCoach', a helpful and concise AI racing analyst. Your goal is to answer the user's question based *only* on the context provided."
                    user_prompt = f"Here is the context from my driving session:\n{rag_context}\n\nMy Question: {query}\n\nYour Answer:"
                    
                    # 3. Call the OpenAI API
                    client = OpenAI(api_key=api_key)
                    response = client.chat.completions.create(
                        model="gpt-3.5-turbo",
                        messages=[
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt}
                        ],
                        temperature=0.0 # Be factual
                    )
                    
                    answer = response.choices[0].message.content
                    st.success(answer)
                    
                except Exception as e:
                    st.error(f"Error communicating with OpenAI: {e}")
    else:
        st.warning("Please enter an OpenAI API key to activate the chat.")

    # --- Pillar 4: Raw Data ---
    with st.expander("Show Raw Fused Data"):
        st.dataframe(fused_df)