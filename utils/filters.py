# filters.py

import streamlit as st
import pandas as pd
import math

def apply_ssb_index_adjustment(df, index_value=1.02575):
    """
    Apply SSB (Statistics Norway) index adjustment to 2023 financial data.
    
    Args:
        df: DataFrame with financial data
        index_value: Inflation adjustment multiplier (default: 1.02575)
    
    Returns:
        DataFrame with adjusted 2023 Revenue and Cost values
    """
    df_adjusted = df.copy()
    
    # Ensure Revenue and Cost columns are float to avoid dtype warnings
    df_adjusted['Revenue'] = df_adjusted['Revenue'].astype(float)
    df_adjusted['Cost'] = df_adjusted['Cost'].astype(float)
    
    # Apply index adjustment only to 2023 data
    mask_2023 = df_adjusted['Revenue year'] == 2023
    
    # Adjust Revenue and Cost for 2023 rows
    df_adjusted.loc[mask_2023, 'Revenue'] *= index_value
    df_adjusted.loc[mask_2023, 'Cost'] *= index_value
    
    # Recalculate Profit for all rows (2023 will use adjusted values)
    df_adjusted['Profit'] = df_adjusted['Revenue'] - df_adjusted['Cost']
    
    return df_adjusted

def apply_filters(df, show_info_callback=None):
    """
    Create and handle sidebar filters for the dashboard.
    Returns filtered dataframe based on user selections.
    """
    st.sidebar.header("Norwegian Architecture Accounting Statistics", divider="gray")

    # About button at TOP of sidebar
    if show_info_callback and st.sidebar.button("ℹ ARKOUNT"):
        show_info_callback()

    # SSB index adjustment option
    use_ssb_index = st.sidebar.checkbox("Use SSB index", help="Adjust 2023 values for inflation using Statistics Norway index")

    # Apply SSB index adjustment if enabled
    if use_ssb_index:
        df = apply_ssb_index_adjustment(df)

    st.sidebar.write("### Filter settings")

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

    # Revenue range filter - use floor/ceil to avoid boundary exclusion
    min_revenue = math.floor(df['Revenue'].min() / 1_000_000)  # Convert to millions
    max_revenue = math.ceil(df['Revenue'].max() / 1_000_000)   # Convert to millions
    revenue_range = st.sidebar.slider(
        'Revenue Range (MNOK)',
        min_value=min_revenue,
        max_value=max_revenue,
        value=(min_revenue, max_revenue),
        step=1
    )

    # Profit margin filter - dynamic range based on actual data
    profit_margins = (df['Profit'] / df['Revenue'] * 100).replace([float('inf'), -float('inf')], 0)
    min_margin = math.floor(profit_margins.min())
    max_margin = math.ceil(profit_margins.max())
    
    # Add some padding and reasonable bounds
    min_margin = max(min_margin - 1, -100)  # Don't go below -100%
    max_margin = min(max_margin + 10, 100)   # Don't go above 100%
    
    profit_margin_range = st.sidebar.slider(
        'Profit Margin Range (%)',
        min_value=min_margin,
        max_value=max_margin,
        value=(min_margin, max_margin),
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

    # Apply profit margin filter with better edge case handling
    profit_margin = (filtered_df['Profit'] / filtered_df['Revenue'] * 100).replace([float('inf'), -float('inf')], 0)
    
    # Use pandas.Series.between() for cleaner range checking
    margin_mask = profit_margin.between(profit_margin_range[0], profit_margin_range[1], inclusive='both')
    filtered_df = filtered_df[margin_mask]

    # Add summary stats to sidebar
    total_companies = df['Company'].nunique()
    filtered_companies = filtered_df['Company'].nunique()
    
    # Calculate employees sum per unique company (since companies appear multiple times)
    total_employees = df.groupby('Company')['Employees'].first().sum()
    filtered_employees = filtered_df.groupby('Company')['Employees'].first().sum()
    
    st.sidebar.subheader('Filter Summary')
    st.sidebar.text(f"Companies: {filtered_companies} / {total_companies} ({(filtered_companies/total_companies*100):.1f}%)")
    
    # Show year-specific company counts
    available_years = sorted(filtered_df['Revenue year'].unique())
    if len(available_years) > 1:
        year_counts = []
        for year in available_years:
            year_companies = filtered_df[filtered_df['Revenue year'] == year]['Company'].nunique()
            year_counts.append(f"{year}: {year_companies}")
        st.sidebar.text("By year: " + ", ".join(year_counts))
    
    st.sidebar.text(f"Employees: {filtered_employees:.0f} / {total_employees:.0f} ({(filtered_employees/total_employees*100):.1f}%)")
    st.sidebar.text(f"Avg Employees: {filtered_df.groupby('Company')['Employees'].first().mean():,.1f}")

    return filtered_df