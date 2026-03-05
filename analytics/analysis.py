import pandas as pd
from db.database import get_connection

def load_all_transactions():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM transactions", conn)
    conn.close()
    
    if not df.empty:
        df['date'] = pd.to_datetime(df['date'], format='%d/%m/%Y')
        df = df.sort_values(by='date', ascending=False)
    
    return df

def get_monthly_metrics(df, month, year):
    if df.empty:
        return 0, 0, 0, 0, 0
    
    m_df = df[(df['month'] == month) & (df['year'] == year)]
    
    income = m_df[m_df['type'] == 'Credit']['amount'].sum()
    income_list = m_df[m_df['type'] == 'Credit']['amount'].tolist()
    print("income is ", income)
    print("income list is ", income_list)
    spending = m_df[m_df['type'] == 'Debit']['amount'].sum()
    
    in_count = len(m_df[m_df['type'] == 'Credit'])
    out_count = len(m_df[m_df['type'] == 'Debit'])
    
    # Exclude transfers to self or investments if we want true savings, 
    # but for now savings = income - spending
    savings = income - spending
    
    return income, spending, savings, in_count, out_count

def get_category_spending(df, month, year):
    if df.empty:
        return pd.DataFrame()
        
    m_df = df[(df['month'] == month) & (df['year'] == year) & (df['type'] == 'Debit')]
    return m_df.groupby('category')['amount'].sum().reset_index().sort_values(by='amount', ascending=False)

def get_top_merchants(df, month, year, top_n=5):
    if df.empty:
        return pd.DataFrame()
        
    m_df = df[(df['month'] == month) & (df['year'] == year) & (df['type'] == 'Debit')]
    # Exclude UNKNOWN or generic strings if necessary, though we just aggregate
    return m_df.groupby('merchant')['amount'].sum().reset_index().sort_values(by='amount', ascending=False).head(top_n)

def get_largest_expenses(df, month, year, top_n=10):
    if df.empty:
        return pd.DataFrame()
        
    m_df = df[(df['month'] == month) & (df['year'] == year) & (df['type'] == 'Debit')]
    return m_df.sort_values(by='amount', ascending=False).head(top_n)

def get_monthly_trend(df):
    if df.empty:
        return pd.DataFrame()
    
    # Create year-month column for sorting/plotting
    df['period'] = df['date'].dt.to_period('M').dt.to_timestamp()
    trend = df[df['type'] == 'Debit'].groupby('period')['amount'].sum().reset_index()
    return trend.sort_values(by='period')

def generate_summary_text(month, year, income, spending, savings, in_count, out_count, cat_df, merchants_df):
    text = f"Month: {month}/{year}\n"
    text += f"Total Income: ₹{income:,.2f} ({in_count} transactions)\n"
    text += f"Total Spending: ₹{spending:,.2f} ({out_count} transactions)\n"
    text += f"Total Savings: ₹{savings:,.2f}\n\n"
    
    text += "Spending by Category:\n"
    for _, row in cat_df.iterrows():
        text += f"- {row['category'].title()}: ₹{row['amount']:,.2f}\n"
        
    text += "\nTop Merchants:\n"
    for _, row in merchants_df.iterrows():
        text += f"- {row['merchant']}: ₹{row['amount']:,.2f}\n"

    return text
