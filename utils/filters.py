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
    employee_ranges = [
        'All',
        '5-10',
        '11-25',
        '26-50',
        '51-100',
        '101+'
    ]
    selected_emp_range = st.sidebar.selectbox('Employee Size', employee_ranges)

    # Revenue range filter
    revenue_ranges = [
        'All',
        '1-5M',
        '10-25M',
        '25-50M', 
        '50-100M',
        '100M+'
    ]
    selected_rev_range = st.sidebar.selectbox('Revenue Range (NOK)', revenue_ranges)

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

    if selected_emp_range != 'All':
        if selected_emp_range == '101+':
            filtered_df = filtered_df[filtered_df['Employees'] >= 101]
        else:
            min_emp, max_emp = map(int, selected_emp_range.split('-'))
            filtered_df = filtered_df[
                (filtered_df['Employees'] >= min_emp) & 
                (filtered_df['Employees'] <= max_emp)
            ]

    if selected_rev_range != 'All':
        if selected_rev_range == '100M+':
            filtered_df = filtered_df[filtered_df['Revenue'] >= 100_000_000]
        else:
            min_rev, max_rev = map(lambda x: float(x.rstrip('M')) * 1_000_000, 
                                 selected_rev_range.split('-'))
            filtered_df = filtered_df[
                (filtered_df['Revenue'] >= min_rev) & 
                (filtered_df['Revenue'] <= max_rev)
            ]

    profit_margin = (filtered_df['Profit'] / filtered_df['Revenue'] * 100)
    filtered_df = filtered_df[
        (profit_margin >= profit_margin_range[0]) & 
        (profit_margin <= profit_margin_range[1])
    ]

    # Add summary stats to sidebar
    total_companies = len(df)
    total_revenue = df['Revenue'].sum() / 1_000_000
    total_employees = df['Employees'].sum()
    st.sidebar.subheader('Filter Summary')
    st.sidebar.text(f"Companies: {len(filtered_df)} / {total_companies} ({(len(filtered_df)/total_companies*100):.1f}%)")
    st.sidebar.text(f"Revenue: {filtered_df['Revenue'].sum()/1_000_000:.1f} / {total_revenue:.1f} MNOK ({(filtered_df['Revenue'].sum()/df['Revenue'].sum()*100):.1f}%)")
    st.sidebar.text(f"Employees: {filtered_df['Employees'].sum():.0f} / {total_employees:.0f} ({(filtered_df['Employees'].sum()/total_employees*100):.1f}%)")
    st.sidebar.text(f"Avg Employees: {filtered_df['Employees'].mean():,.1f}")

    return filtered_df