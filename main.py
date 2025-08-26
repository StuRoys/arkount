# main.py

import streamlit as st
import pandas as pd
import os
from utils.visualizations import create_visualization
from utils.filters import apply_filters
from utils.treemap import create_company_treemap
from utils.treemap_grouped import create_grouped_treemap
from utils.description import get_info_expander_content

st.set_page_config(
    page_title="ARKOUNT",
    layout="wide",
    initial_sidebar_state="expanded"
)

def load_data():
    """Load the combined CSV dataset"""
    try:
        data_path = os.path.join(os.path.dirname(__file__), 'data', 'dataset_combined.csv')
        
        # Read as strings first
        df = pd.read_csv(
            data_path,
            sep=',',
            dtype=str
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
        
        # Convert Revenue year to integer
        if 'Revenue year' in df.columns:
            df['Revenue year'] = pd.to_numeric(df['Revenue year'], errors='coerce').fillna(0).astype(int)
        
        # Filter out invalid years (0, NaN) and empty rows
        df = df[df['Revenue year'] > 0]
        df = df.dropna(subset=['Company', 'Region', 'Location'])
        
        # Calculate Profit as Revenue - Cost
        df['Profit'] = df['Revenue'] - df['Cost']
        
        return df
        
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        return None

# Info dialog
@st.dialog("About ARKOUNT")
def show_info():
    st.markdown(get_info_expander_content(), unsafe_allow_html=True)

if st.sidebar.button("ℹ️ About this app"):
    show_info()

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

# Calculate metrics - preserve company-year combinations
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

# Create company-year identifier for display
df['Company_Year'] = df['Company'] + ' (' + df['Revenue year'].astype(str) + ')'

# Main visualization: Bar chart for year comparisons
create_visualization(metrics, df)

# Secondary visualizations in tabs
tab1, tab2 = st.tabs(["Individual Treemap", "Grouped Analysis"])

with tab1:
    # Individual company treemap (single year only)
    create_company_treemap(df, metrics)

with tab2:
    # Grouped data treemap (can handle multi-year)
    create_grouped_treemap(df, metrics)

# Display results
st.header('Financial Metrics')
metrics.index = df['Company_Year']  # Use company-year identifier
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