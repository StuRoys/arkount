# filters.py

import streamlit as st
import pandas as pd

def apply_filters(df):
    """
    Create and handle sidebar filters for the dashboard.
    Returns filtered dataframe based on user selections.
    """
    st.sidebar.header('Filters')

    # Company multi-selector
    companies = sorted(df['Company'].dropna().unique().tolist())
    selected_companies = st.sidebar.multiselect('Companies', companies)

    # Region filter
    regions = ['All'] + sorted(df['Region'].dropna().unique().tolist())
    selected_region = st.sidebar.selectbox('Region', regions)

    # Location filter - dynamic based on selected region
    if selected_region != 'All':
        location_options = sorted(df[df['Region'] == selected_region]['Location'].dropna().unique().tolist())
        locations = ['All'] + location_options
    else:
        locations = ['All'] + sorted(df['Location'].dropna().unique().tolist())
    
    selected_location = st.sidebar.selectbox('Location', locations)

    # Employee size filter
    min_employees = int(df['Employees'].min())
    max_employees = int(df['Employees'].max())
    employee_range = st.sidebar.slider(
        'Employee Count Range',
        min_value=min_employees,
        max_value=max_employees,
        value=(min_employees, max_employees),
        step=1
    )

    # Revenue range filter
    min_revenue = int(df['Revenue'].min() / 1_000_000)  # Convert to millions
    max_revenue = int(df['Revenue'].max() / 1_000_000)  # Convert to millions
    revenue_range = st.sidebar.slider(
        'Revenue Range (MNOK)',
        min_value=min_revenue,
        max_value=max_revenue,
        value=(min_revenue, max_revenue),
        step=1
    )

    # Profit margin filter
    profit_margin_range = st.sidebar.slider(
        'Profit Margin Range (%)',
        min_value=-100,
        max_value=100,
        value=(-100, 100),
        step=1
    )

    # Apply filters
    filtered_df = df.copy()

    if selected_companies:
        filtered_df = filtered_df[filtered_df['Company'].isin(selected_companies)]

    if selected_region != 'All':
        filtered_df = filtered_df[filtered_df['Region'] == selected_region]

    if selected_location != 'All':
        filtered_df = filtered_df[filtered_df['Location'] == selected_location]

    # Apply employee range filter
    filtered_df = filtered_df[
        (filtered_df['Employees'] >= employee_range[0]) & 
        (filtered_df['Employees'] <= employee_range[1])
    ]

    # Apply revenue range filter (convert back from millions)
    filtered_df = filtered_df[
        (filtered_df['Revenue'] >= revenue_range[0] * 1_000_000) & 
        (filtered_df['Revenue'] <= revenue_range[1] * 1_000_000)
    ]

    profit_margin = (filtered_df['Profit'] / filtered_df['Revenue'] * 100)
    filtered_df = filtered_df[
        (profit_margin >= profit_margin_range[0]) & 
        (profit_margin <= profit_margin_range[1])
    ]

    # Add summary stats to sidebar
    total_companies = df['Company'].nunique()
    filtered_companies = filtered_df['Company'].nunique()
    total_revenue = df['Revenue'].sum() / 1_000_000
    total_employees = df['Employees'].sum()
    st.sidebar.subheader('Filter Summary')
    st.sidebar.text(f"Companies: {filtered_companies} / {total_companies} ({(filtered_companies/total_companies*100):.1f}%)")
    st.sidebar.text(f"Revenue: {filtered_df['Revenue'].sum()/1_000_000:.1f} / {total_revenue:.1f} MNOK ({(filtered_df['Revenue'].sum()/df['Revenue'].sum()*100):.1f}%)")
    st.sidebar.text(f"Employees: {filtered_df['Employees'].sum():.0f} / {total_employees:.0f} ({(filtered_df['Employees'].sum()/total_employees*100):.1f}%)")
    st.sidebar.text(f"Avg Employees: {filtered_df['Employees'].mean():,.1f}")

    return filtered_df