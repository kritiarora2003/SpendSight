import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sys
import os

# Add parent dir to path so we can import modules
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if parent_dir not in sys.path:
    sys.path.append(parent_dir)

from analytics import analysis
from ai import insights

st.set_page_config(page_title="SpendSight — Personal Finance AI", layout="wide", page_icon="💡")

st.title("💸 SpendSight — Personal Finance AI")
st.markdown("Analyze your local HDFC bank statements privately using AI.")

# Load data
df = analysis.load_all_transactions()
print("######################")
print(len(df))
print("######################")

if df.empty:
    st.warning("No transactions found in the database. Please run the ingestion pipeline first.")
    st.stop()

# Sidebar for filtering
st.sidebar.header("Filter")
available_years = sorted(df['year'].unique(), reverse=True)
selected_year = st.sidebar.selectbox("Year", available_years)

available_months = sorted(df[df['year'] == selected_year]['month'].unique(), reverse=True)
# Ensure available_months is not empty
if not available_months:
    st.warning("No data for the selected year.")
    st.stop()
    
selected_month = st.sidebar.selectbox("Month", available_months)

# Calculate metrics for the selected month
income, spending, savings, in_count, out_count = analysis.get_monthly_metrics(df, selected_month, selected_year)
cat_df = analysis.get_category_spending(df, selected_month, selected_year)
merchants_df = analysis.get_top_merchants(df, selected_month, selected_year)
largest_expenses_df = analysis.get_largest_expenses(df, selected_month, selected_year)

print("income is ", income)
print("spending is ", spending)
print("savings is ", savings)
print("in_count is ", in_count)
print("out_count is ", out_count)

st.header(f"Overview: {selected_month:02d}/{selected_year}")

# Top Metrics
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Monthly Income", f"₹ {income:,.2f}")
col2.metric("Total Spending", f"₹ {spending:,.2f}")
col3.metric("Savings", f"₹ {savings:,.2f}")
col4.metric("Incoming Txs", f"{in_count}")
col5.metric("Outgoing Txs", f"{out_count}")

st.markdown("---")

# Charts
col4, col5 = st.columns(2)

with col4:
    st.subheader("Category Spending")
    if not cat_df.empty:
        fig_pie = px.pie(cat_df, values='amount', names='category', 
                         hole=0.4, color_discrete_sequence=px.colors.sequential.Teal)
        st.plotly_chart(fig_pie, use_container_width=True)
    else:
        st.info("No expense data available for this month.")

with col5:
    st.subheader("Top Merchants")
    if not merchants_df.empty:
        fig_bar = px.bar(merchants_df, x='amount', y='merchant', orientation='h',
                         color='amount', color_continuous_scale='Mint')
        fig_bar.update_layout(yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig_bar, use_container_width=True)
    else:
        st.info("No merchant data available for this month.")

st.markdown("---")

# Monthly trend
st.subheader("Monthly Spending Trend")
trend_df = analysis.get_monthly_trend(df)
if not trend_df.empty:
    fig_line = px.line(trend_df, x='period', y='amount', markers=True, 
                       line_shape='spline', render_mode='svg')
    fig_line.update_traces(line_color='#17becf')
    st.plotly_chart(fig_line, use_container_width=True)

st.markdown("---")

# Tables and Insights
col6, col7 = st.columns([1.5, 1])

with col6:
    st.subheader("Largest Expenses This Month")
    if not largest_expenses_df.empty:
        st.dataframe(largest_expenses_df[['date', 'description', 'merchant', 'category', 'amount']], 
                     use_container_width=True, hide_index=True)
        
    st.subheader("Recent Transactions")
    m_df = df[(df['month'] == selected_month) & (df['year'] == selected_year)]
    st.dataframe(m_df[['date', 'description', 'merchant', 'amount', 'type', 'category']].head(20), 
                 use_container_width=True, hide_index=True)

with col7:
    st.subheader("🧠 AI Financial Insights")
    st.markdown("Generating insights using Ollama `llama3.1:8b`...")
    
    summary_text = analysis.generate_summary_text(
        selected_month, selected_year, income, spending, savings, in_count, out_count, cat_df, merchants_df
    )
    
    if st.button("Generate AI Insights"):
        with st.spinner("Analyzing your finances..."):
            ai_report = insights.generate_insights(summary_text)
            st.success("Analysis Complete")
            st.info(ai_report)
