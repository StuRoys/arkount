# main.py

import streamlit as st
import pandas as pd
import os
from utils.visualizations import create_visualization
from utils.filters import apply_filters
from utils.treemap import create_company_treemap
from utils.treemap_grouped import create_grouped_treemap
from utils.description import get_info_expander_content

st.set_page_config(page_title="ARKOUNT")

def load_data():
    """Load and cache the CSV data with a simplified approach"""
    try:
        data_path = os.path.join(os.path.dirname(__file__), 'data', 'dataset.csv')
        
        # Simple approach: Read everything as strings first
        df = pd.read_csv(
            data_path,
            sep=',',  # Using comma as separator
            dtype=str  # Read all columns as strings initially
        )
        
        # Now convert numeric columns one by one with error handling
        numeric_columns = ['Employees', 'Revenue', 'Cost']
        for col in numeric_columns:
            if col in df.columns:
                # Clean the strings: remove spaces, replace commas with periods
                df[col] = df[col].str.replace(' ', '', regex=False)
                df[col] = df[col].str.replace('\xa0', '', regex=False)  # Remove non-breaking spaces
                df[col] = df[col].str.replace(',', '.', regex=False)
                
                # Convert to numeric, coercing errors to NaN
                df[col] = pd.to_numeric(df[col], errors='coerce')
                
                # Replace NaN with 0
                df[col] = df[col].fillna(0)
        
        # Calculate Profit as Revenue - Cost
        df['Profit'] = df['Revenue'] - df['Cost']
        
        return df
        
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        return None

# Main application
st.title('Norwegian Architecture Industry: Accounting Analysis')

# Load the info expander with content from description.py
with st.expander("ℹ️ Please read this before using app!"):
    st.markdown(get_info_expander_content(), unsafe_allow_html=True)

# Load data
df = load_data()

# Check if data loaded successfully
if df is None:
    st.error("Failed to load data. Please check the error messages.")
    st.stop()  # Stop execution if data loading failed

# Add a basic debug option
if st.sidebar.checkbox("Show data preview"):
    st.sidebar.write("DataFrame columns:", df.columns.tolist())
    st.sidebar.write("Preview:", df.head())

# Apply filters
df = apply_filters(df)

# Calculate metrics
metrics = pd.DataFrame()

# Revenue
metrics['Revenue'] = (df['Revenue']).round(0)

# Cost
metrics['Cost'] = (df['Cost']).round(0)

# Profit
metrics['Profit'] = (df['Profit']).round(0)

# Employees
metrics['Employees'] = (df['Employees']).round(0)

# Profit margin
metrics['Profit Margin (%)'] = (df['Profit'] / df['Revenue'] * 100).round(2)

# Revenue per employee
metrics['Revenue/Employee (NOK)'] = (df['Revenue'] / df['Employees']).round(0)

# Profit per employee
metrics['Profit/Employee (NOK)'] = (df['Profit'] / df['Employees']).round(0)

# Cost per employee
metrics['Cost/Employee (NOK)'] = (df['Cost'] / df['Employees']).round(0)

# Replace the current treemap call with tabs
tab1, tab2 = st.tabs(["Individual Data", "Grouped Data"])

with tab1:
    # Individual company treemap (existing)
    create_company_treemap(df, metrics)

with tab2:
    # New grouped data treemap
    create_grouped_treemap(df, metrics)

# Display results
st.header('Financial Metrics')
metrics.index = df['Company']
st.dataframe(metrics.style.format({
    'Revenue': '{:,.0f}',
    'Cost': '{:,.0f}',
    'Profit': '{:,.0f}',
    'Employees': '{:,.0f}',            
    'Profit Margin (%)': '{:.2f}%',
    'Revenue/Employee (NOK)': '{:,.0f}',
    'Profit/Employee (NOK)': '{:,.0f}',
    'Cost/Employee (NOK)': '{:,.0f}'
}))