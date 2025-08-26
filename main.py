# main.py

import streamlit as st
import pandas as pd
import os
from utils.visualizations import create_visualization
from utils.filters import apply_filters
from utils.treemap import create_company_treemap
from utils.treemap_grouped import create_grouped_treemap
from utils.treemap_overview import create_overview_treemap
from utils.treemap_overview_grouped import create_overview_grouped_treemap
from utils.description import get_info_expander_content

st.set_page_config(
    page_title="ARKOUNT",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS to make elements more compact
st.markdown("""
    <style>
    /* Reduce padding and margins */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    
    /* Make sidebar elements more compact */
    .sidebar .stSelectbox > div > div {
        font-size: 14px;
        padding: 4px 8px;
    }
    
    .sidebar .stMultiSelect > div > div {
        font-size: 14px;
        padding: 4px 8px;
    }
    
    .sidebar .stSlider > div > div {
        font-size: 14px;
    }
    
    /* Specific sidebar selectors for modern Streamlit */
    .stSidebar .stSelectbox label {
        font-size: 14px !important;
        margin-bottom: 0.25rem !important;
    }
    
    .stSidebar .stMultiSelect label {
        font-size: 14px !important;
        margin-bottom: 0.25rem !important;
    }
    
    .stSidebar .stSlider label {
        font-size: 14px !important;
        margin-bottom: 0.25rem !important;
    }
    
    .stSidebar .stRadio label {
        font-size: 14px !important;
        margin-bottom: 0.25rem !important;
    }
    
    /* Reduce spacing between sidebar elements */
    .stSidebar .stSelectbox {
        margin-bottom: 1rem !important;
    }
    
    .stSidebar .stMultiSelect {
        margin-bottom: 1rem !important;
    }
    
    .stSidebar .stSlider {
        margin-bottom: 1rem !important;
    }
    
    /* Make sidebar subheaders more compact */
    .stSidebar h3 {
        font-size: 16px !important;
        margin-top: 1rem !important;
        margin-bottom: 0.5rem !important;
    }
    
    /* Reduce metric container sizes */
    .metric-container {
        padding: 0.5rem;
    }
    
    /* Make headers more compact */
    h1, h2, h3 {
        margin-top: 0.5rem;
        margin-bottom: 0.5rem;
    }
    
    /* Reduce chart margins */
    .js-plotly-plot {
        margin-bottom: 1rem;
    }
    
    /* Make tabs more compact */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    
    .stTabs [data-baseweb="tab"] {
        padding: 8px 12px;
        font-size: 14px;
    }
    </style>
    """, unsafe_allow_html=True)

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

# Load data
df = load_data()

# Check if data loaded successfully
if df is None:
    st.error("Failed to load data. Please check the error messages.")
    st.stop()  # Stop execution if data loading failed


# Apply filters
df = apply_filters(df, show_info)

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

# Functions for each page
def overview_page(metrics, df):
    st.header("Financial Overview")
    
    # Visualization type selector
    viz_type = st.radio("Select Visualization:", ["Company/Industry (Bar Chart)", "Company/Industry (Treemap)", "Region/Location (Treemap)"], horizontal=True)
    
    if viz_type == "Company/Industry (Bar Chart)":
        # Main visualization: Bar chart for year comparisons
        create_visualization(metrics, df)
    elif viz_type == "Company/Industry (Treemap)":
        # Individual company treemap visualization
        create_overview_treemap(metrics, df)
    else:  # "Region/Location (Treemap)"
        # Grouped treemap visualization
        create_overview_grouped_treemap(df, metrics)
    
    # Display results table
    st.header('Financial Metrics')
    display_metrics = metrics.copy()
    display_metrics.index = df['Company_Year']  # Use company-year identifier
    st.dataframe(display_metrics.style.format({
        'Revenue': '{:,.0f}',
        'Cost': '{:,.0f}',
        'Profit': '{:,.0f}',
        'Employees': '{:,.0f}',            
        'Profit Margin (%)': '{:.2f}%',
        'Revenue/Employee (NOK)': '{:,.0f}',
        'Profit/Employee (NOK)': '{:,.0f}',
        'Cost/Employee (NOK)': '{:,.0f}'
    }))

def individual_treemap_page(df, metrics):
    st.header("Individual Company Analysis")
    # Individual company treemap (single year only)
    create_company_treemap(df, metrics)

def grouped_treemap_page(df, metrics):
    st.header("Grouped Analysis")
    # Grouped data treemap (can handle multi-year)
    create_grouped_treemap(df, metrics)

# Create wrapper functions with unique names
def run_overview_page():
    return overview_page(metrics, df)

def run_individual_treemap_page():
    return individual_treemap_page(df, metrics)

def run_grouped_treemap_page():
    return grouped_treemap_page(df, metrics)

# Navigation
page = st.navigation({
    "Analysis": [
        st.Page(run_overview_page, title="Overview", icon="📊"),
        st.Page(run_individual_treemap_page, title="Individual Treemap", icon="🌳"),
        st.Page(run_grouped_treemap_page, title="Grouped Analysis", icon="📈")
    ]
})

# Run the selected page
page.run()