"""
Streamlit Dashboard for Smart-Switch LLM Gateway.

Displays routing metrics, cost savings, and model usage analytics.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine

# Database configuration
DATABASE_URL = "sqlite:///./smart_router.db"

st.set_page_config(
    page_title="Smart-Switch Dashboard",
    page_icon="🚀",
    layout="wide"
)

st.title("🚀 Smart-Switch LLM Gateway Dashboard")
st.markdown("---")


@st.cache_data(ttl=30)
def load_data():
    """Load request logs from the database."""
    engine = create_engine(DATABASE_URL)
    query = "SELECT * FROM request_logs ORDER BY timestamp DESC"
    df = pd.read_sql(query, engine)
    return df


# Load data
try:
    df = load_data()
    
    if df.empty:
        st.warning("⚠️ No requests logged yet. Send some requests to the API first!")
    else:
        # ============================================================
        # Key Metrics
        # ============================================================
        col1, col2, col3, col4 = st.columns(4)
        
        total_savings = df["savings_vs_premium"].sum()
        total_cost = df["actual_cost"].sum()
        total_requests = len(df)
        avg_latency = df["latency_ms"].mean()
        
        with col1:
            st.metric(
                label="💰 Total Savings",
                value=f"${total_savings:.4f}",
                help="Money saved vs always using premium model"
            )
        
        with col2:
            st.metric(
                label="💵 Total Cost",
                value=f"${total_cost:.4f}",
                help="Actual cost of all requests"
            )
        
        with col3:
            st.metric(
                label="📊 Total Requests",
                value=f"{total_requests:,}",
                help="Number of requests processed"
            )
        
        with col4:
            st.metric(
                label="⏱️ Avg Latency",
                value=f"{avg_latency:.0f}ms",
                help="Average response latency"
            )
        
        st.markdown("---")
        
        # ============================================================
        # Charts Section
        # ============================================================
        chart_col1, chart_col2 = st.columns(2)
        
        with chart_col1:
            st.subheader("🤖 Model Usage Distribution")
            
            # Count requests per model
            model_counts = df["selected_model"].value_counts().reset_index()
            model_counts.columns = ["Model", "Count"]
            
            # Create pie chart
            fig_pie = px.pie(
                model_counts,
                values="Count",
                names="Model",
                title="Requests by Model",
                color_discrete_sequence=px.colors.qualitative.Set2
            )
            fig_pie.update_traces(textposition="inside", textinfo="percent+label")
            fig_pie.update_layout(showlegend=True)
            
            st.plotly_chart(fig_pie, use_container_width=True)
        
        with chart_col2:
            st.subheader("📈 Complexity Distribution")
            
            # Map complexity scores to names
            complexity_map = {1: "Easy", 2: "Medium", 3: "Hard"}
            df["complexity_name"] = df["complexity_score"].map(complexity_map)
            
            complexity_counts = df["complexity_name"].value_counts().reset_index()
            complexity_counts.columns = ["Complexity", "Count"]
            
            # Create pie chart for complexity
            fig_complexity = px.pie(
                complexity_counts,
                values="Count",
                names="Complexity",
                title="Requests by Complexity Tier",
                color_discrete_map={"Easy": "#2ecc71", "Medium": "#f39c12", "Hard": "#e74c3c"}
            )
            fig_complexity.update_traces(textposition="inside", textinfo="percent+label")
            
            st.plotly_chart(fig_complexity, use_container_width=True)
        
        st.markdown("---")
        
        # ============================================================
        # Recent Requests Table
        # ============================================================
        st.subheader("📝 Recent Requests")
        
        # Display recent requests
        display_df = df[["timestamp", "prompt_text", "complexity_score", "selected_model", 
                         "tokens_in", "tokens_out", "actual_cost", "savings_vs_premium"]].head(20)
        display_df.columns = ["Timestamp", "Prompt", "Tier", "Model", 
                              "Tokens In", "Tokens Out", "Cost ($)", "Savings ($)"]
        
        # Truncate prompt text for display
        display_df["Prompt"] = display_df["Prompt"].str[:80] + "..."
        
        st.dataframe(display_df, use_container_width=True)
        
        # ============================================================
        # Refresh Button
        # ============================================================
        if st.button("🔄 Refresh Data"):
            st.cache_data.clear()
            st.rerun()

except Exception as e:
    st.error(f"❌ Error connecting to database: {str(e)}")
    st.info("💡 Make sure the server has processed some requests first.")
