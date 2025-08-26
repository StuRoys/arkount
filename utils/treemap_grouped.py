import plotly.express as px
import streamlit as st
import pandas as pd
import numpy as np

def create_grouped_treemap(df, metrics):
    """Create a treemap chart showing distribution by region, location or company size"""
    
    st.header("Grouped Data Analysis")
    
    # Choose grouping type
    grouping_type = st.radio("Select Grouping Type:", ["Region", "Location", "Company Size"])
    
    if grouping_type == "Region":
        create_region_treemap(df, metrics)
    elif grouping_type == "Location":
        create_location_treemap(df, metrics)
    else:
        create_company_size_treemap(df, metrics)

def create_region_treemap(df, metrics):
    """Create a treemap based on region grouping"""
    
    # Create region metrics dataframe
    region_metrics = pd.DataFrame()
    
    # Check if multiple years are selected
    unique_years = df['Revenue year'].nunique()
    if unique_years > 1:
        # Group by region AND year to avoid summing across years
        groupby_cols = ['Region', 'Revenue year']
        region_counts = df.groupby(groupby_cols).size()
        region_employees = df.groupby(groupby_cols)['Employees'].sum()
        region_revenue = df.groupby(groupby_cols)['Revenue'].sum()
        region_profit = df.groupby(groupby_cols)['Profit'].sum()
        
        # Calculate average profit margin by region-year
        region_profit_margin = df.groupby(groupby_cols).apply(
            lambda x: (x['Profit'].sum() / x['Revenue'].sum() * 100)
        ).round(2)
    else:
        # Single year: group by region only
        groupby_cols = ['Region']
        region_counts = df.groupby('Region').size()
        region_employees = df.groupby('Region')['Employees'].sum()
        region_revenue = df.groupby('Region')['Revenue'].sum()
        region_profit = df.groupby('Region')['Profit'].sum()
        
        # Calculate average profit margin by region
        region_profit_margin = df.groupby('Region').apply(
            lambda x: (x['Profit'].sum() / x['Revenue'].sum() * 100)
        ).round(2)
    
    # Available metrics for region
    metric_options = {
        "Companies by Region": region_counts,
        "Employees by Region": region_employees,
        "Revenue by Region": region_revenue,
        "Profit by Region": region_profit,
        "Average Profit Margin by Region": region_profit_margin
    }
    
    # Metric selection
    selected_metric = st.selectbox("Select Region Metric:", list(metric_options.keys()))
    
    # Prepare data for treemap
    if unique_years > 1:
        # Multi-index data: reset index to get Region and Revenue year as columns
        region_df = metric_options[selected_metric].reset_index()
        region_df.columns = ['Region', 'Revenue year', 'Value']
        region_df['Revenue year'] = region_df['Revenue year'].astype(str)
        
        # Add additional data for hover information - convert all to string for merging
        companies_df = region_counts.reset_index()
        companies_df['Revenue year'] = companies_df['Revenue year'].astype(str)
        
        employees_df = region_employees.reset_index()  
        employees_df['Revenue year'] = employees_df['Revenue year'].astype(str)
        
        revenue_df = region_revenue.reset_index()
        revenue_df['Revenue year'] = revenue_df['Revenue year'].astype(str)
        
        profit_df = region_profit.reset_index()
        profit_df['Revenue year'] = profit_df['Revenue year'].astype(str)
        
        margin_df = region_profit_margin.reset_index()
        margin_df['Revenue year'] = margin_df['Revenue year'].astype(str)
        
        region_df = region_df.merge(companies_df, on=['Region', 'Revenue year'], suffixes=('', '_companies'))
        region_df = region_df.merge(employees_df, on=['Region', 'Revenue year'], suffixes=('', '_employees'))
        region_df = region_df.merge(revenue_df, on=['Region', 'Revenue year'], suffixes=('', '_revenue'))
        region_df = region_df.merge(profit_df, on=['Region', 'Revenue year'], suffixes=('', '_profit'))
        region_df = region_df.merge(margin_df, on=['Region', 'Revenue year'], suffixes=('', '_margin'))
        
        # Rename columns - use positional indexing since column names might be complex
        region_df.rename(columns={
            region_df.columns[3]: 'Companies',
            region_df.columns[4]: 'Employees', 
            region_df.columns[5]: 'Revenue',
            region_df.columns[6]: 'Profit',
            region_df.columns[7]: 'Profit_Margin'
        }, inplace=True)
        
        region_df['Revenue_MNOK'] = region_df['Revenue'] / 1_000_000
        region_df['Profit_MNOK'] = region_df['Profit'] / 1_000_000
        
        treemap_path = ['Region', 'Revenue year']
    else:
        # Single year data
        region_df = pd.DataFrame({
            'Region': metric_options[selected_metric].index,
            'Value': metric_options[selected_metric].values
        })
        
        # Add additional data for hover information
        region_df['Companies'] = region_counts.loc[region_df['Region']].values
        region_df['Employees'] = region_employees.loc[region_df['Region']].values
        region_df['Revenue_MNOK'] = (region_revenue.loc[region_df['Region']] / 1_000_000).values
        region_df['Profit_MNOK'] = (region_profit.loc[region_df['Region']] / 1_000_000).values
        region_df['Profit_Margin'] = region_profit_margin.loc[region_df['Region']].values
        
        treemap_path = ['Region']
    
    # Calculate percentage of total
    total_value = region_df['Value'].sum()
    region_df['percentage'] = (region_df['Value'] / total_value * 100).round(1)
    
    # Format values for display
    if selected_metric in ["Revenue by Region", "Profit by Region"]:
        region_df['Value'] = region_df['Value'] / 1_000_000  # Convert to MNOK
        value_suffix = " MNOK"
    elif selected_metric == "Average Profit Margin by Region":
        value_suffix = "%"
    else:
        value_suffix = ""
    
    # Create treemap
    fig = px.treemap(
        region_df,
        values='Value',
        path=treemap_path,
        title=f'{selected_metric}',
        custom_data=['percentage', 'Companies', 'Employees', 'Revenue_MNOK', 
                    'Profit_MNOK', 'Profit_Margin']
    )
    
    # Custom hover template
    hover_template = """
    <b>%{label}</b><br>
    Share of Total: %{customdata[0]:.1f}%<br>
    <br>
    Companies: %{customdata[1]:.0f}<br>
    Employees: %{customdata[2]:.0f}<br>
    Revenue: %{customdata[3]:.1f} MNOK<br>
    Profit: %{customdata[4]:.1f} MNOK<br>
    Profit Margin: %{customdata[5]:.1f}%<br>
    """
    
    # Text template based on metric type
    if selected_metric == "Companies by Region":
        text_template = '%{label}<br>%{value:.0f} companies<br>%{customdata[0]:.1f}% of total'
    elif selected_metric == "Employees by Region":
        text_template = '%{label}<br>%{value:.0f} employees<br>%{customdata[0]:.1f}% of total'
    elif selected_metric == "Revenue by Region":
        text_template = '%{label}<br>%{value:.1f} MNOK revenue<br>%{customdata[0]:.1f}% of total'
    elif selected_metric == "Profit by Region":
        text_template = '%{label}<br>%{value:.1f} MNOK profit<br>%{customdata[0]:.1f}% of total'
    elif selected_metric == "Average Profit Margin by Region":
        text_template = '%{label}<br>%{value:.1f}% <br>Companies: %{customdata[1]:.0f}'
    
    fig.update_traces(
        hovertemplate=hover_template,
        texttemplate=text_template,
        textposition='middle center',
        textfont=dict(size=16),  # Larger font size
        marker=dict(
            cornerradius=5,
            pad=dict(t=5, l=5, r=5, b=5)
        )
    )
    
    fig.update_layout(
        height=600,
        margin=dict(l=20, r=20, t=40, b=20)
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Display summary statistics
    if len(region_df) > 0:
        col1, col2, col3 = st.columns(3)
        
        # Format value based on metric type
        format_value = lambda x: f"{x:.1f}%" if selected_metric == "Average Profit Margin by Region" else \
                              f"{x:.1f} MNOK" if selected_metric in ["Revenue by Region", "Profit by Region"] else \
                              f"{x:.0f}"
        
        with col1:
            st.metric(
                f"Highest {selected_metric.split(' by ')[0]}",
                format_value(region_df['Value'].max()),
                f"{region_df.loc[region_df['Value'].idxmax(), 'Region']}"
            )
        
        with col2:
            st.metric(
                f"Average {selected_metric.split(' by ')[0]}",
                format_value(region_df['Value'].mean()),
                f"Total Regions: {len(region_df)}"
            )
        
        with col3:
            # Different third metric based on selected metric
            if selected_metric != "Average Profit Margin by Region":
                st.metric(
                    "Best Profit Margin",
                    f"{region_df['Profit_Margin'].max():.1f}%",
                    f"{region_df.loc[region_df['Profit_Margin'].idxmax(), 'Region']}"
                )
            else:
                st.metric(
                    "Most Companies",
                    f"{region_df['Companies'].max():.0f}",
                    f"{region_df.loc[region_df['Companies'].idxmax(), 'Region']}"
                )
    else:
        st.warning("No data available for the selected filters")

def create_location_treemap(df, metrics):
    """Create a treemap based on location grouping"""
    
    # Create location metrics dataframe
    location_metrics = pd.DataFrame()
    
    # Group by location and calculate metrics
    location_counts = df.groupby('Location').size()
    location_employees = df.groupby('Location')['Employees'].sum()
    location_revenue = df.groupby('Location')['Revenue'].sum()
    location_profit = df.groupby('Location')['Profit'].sum()
    
    # Calculate average profit margin by location
    location_profit_margin = df.groupby('Location').apply(
        lambda x: (x['Profit'].sum() / x['Revenue'].sum() * 100)
    ).round(2)
    
    # Available metrics for location
    metric_options = {
        "Companies by Location": location_counts,
        "Employees by Location": location_employees,
        "Revenue by Location": location_revenue,
        "Profit by Location": location_profit,
        "Average Profit Margin by Location": location_profit_margin
    }
    
    # Metric selection
    selected_metric = st.selectbox("Select Location Metric:", list(metric_options.keys()))
    
    # Prepare data for treemap
    location_df = pd.DataFrame({
        'Location': metric_options[selected_metric].index,
        'Value': metric_options[selected_metric].values
    })
    
    # Add additional data for hover information
    location_df['Companies'] = location_counts.loc[location_df['Location']].values
    location_df['Employees'] = location_employees.loc[location_df['Location']].values
    location_df['Revenue_MNOK'] = (location_revenue.loc[location_df['Location']] / 1_000_000).values
    location_df['Profit_MNOK'] = (location_profit.loc[location_df['Location']] / 1_000_000).values
    location_df['Profit_Margin'] = location_profit_margin.loc[location_df['Location']].values
    
    # Calculate percentage of total
    total_value = location_df['Value'].sum()
    location_df['percentage'] = (location_df['Value'] / total_value * 100).round(1)
    
    # Format values for display
    if selected_metric in ["Revenue by Location", "Profit by Location"]:
        location_df['Value'] = location_df['Value'] / 1_000_000  # Convert to MNOK
        value_suffix = " MNOK"
    elif selected_metric == "Average Profit Margin by Location":
        value_suffix = "%"
    else:
        value_suffix = ""
    
    # Create treemap
    fig = px.treemap(
        location_df,
        values='Value',
        path=['Location'],
        title=f'{selected_metric}',
        custom_data=['percentage', 'Companies', 'Employees', 'Revenue_MNOK', 
                    'Profit_MNOK', 'Profit_Margin']
    )
    
    # Custom hover template
    hover_template = """
    <b>%{label}</b><br>
    Share of Total: %{customdata[0]:.1f}%<br>
    <br>
    Companies: %{customdata[1]:.0f}<br>
    Employees: %{customdata[2]:.0f}<br>
    Revenue: %{customdata[3]:.1f} MNOK<br>
    Profit: %{customdata[4]:.1f} MNOK<br>
    Profit Margin: %{customdata[5]:.1f}%<br>
    """
    
    # Text template based on metric type
    if selected_metric == "Companies by Location":
        text_template = '%{label}<br>%{value:.0f} companies<br>%{customdata[0]:.1f}% of total'
    elif selected_metric == "Employees by Location":
        text_template = '%{label}<br>%{value:.0f} employees<br>%{customdata[0]:.1f}% of total'
    elif selected_metric == "Revenue by Location":
        text_template = '%{label}<br>%{value:.1f} MNOK revenue<br>%{customdata[0]:.1f}% of total'
    elif selected_metric == "Profit by Location":
        text_template = '%{label}<br>%{value:.1f} MNOK profit<br>%{customdata[0]:.1f}% of total'
    elif selected_metric == "Average Profit Margin by Location":
        text_template = '%{label}<br>%{value:.1f}% <br>Companies: %{customdata[1]:.0f}'
    
    fig.update_traces(
        hovertemplate=hover_template,
        texttemplate=text_template,
        textposition='middle center',
        textfont=dict(size=16),  # Larger font size
        marker=dict(
            cornerradius=5,
            pad=dict(t=5, l=5, r=5, b=5)
        )
    )
    
    fig.update_layout(
        height=600,
        margin=dict(l=20, r=20, t=40, b=20)
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Display summary statistics
    if len(location_df) > 0:
        col1, col2, col3 = st.columns(3)
        
        # Format value based on metric type
        format_value = lambda x: f"{x:.1f}%" if selected_metric == "Average Profit Margin by Location" else \
                              f"{x:.1f} MNOK" if selected_metric in ["Revenue by Location", "Profit by Location"] else \
                              f"{x:.0f}"
        
        with col1:
            st.metric(
                f"Highest {selected_metric.split(' by ')[0]}",
                format_value(location_df['Value'].max()),
                f"{location_df.loc[location_df['Value'].idxmax(), 'Location']}"
            )
        
        with col2:
            st.metric(
                f"Average {selected_metric.split(' by ')[0]}",
                format_value(location_df['Value'].mean()),
                f"Total Locations: {len(location_df)}"
            )
        
        with col3:
            # Different third metric based on selected metric
            if selected_metric != "Average Profit Margin by Location":
                st.metric(
                    "Best Profit Margin",
                    f"{location_df['Profit_Margin'].max():.1f}%",
                    f"{location_df.loc[location_df['Profit_Margin'].idxmax(), 'Location']}"
                )
            else:
                st.metric(
                    "Most Companies",
                    f"{location_df['Companies'].max():.0f}",
                    f"{location_df.loc[location_df['Companies'].idxmax(), 'Location']}"
                )
    else:
        st.warning("No data available for the selected filters")

def create_company_size_treemap(df, metrics):
    """Create a treemap based on company size grouping"""
    
    # Define company size ranges
    size_ranges = {
        '5-10': (5, 10),
        '11-25': (11, 25),
        '26-50': (26, 50),
        '51-100': (51, 100),
        '101+': (101, float('inf'))
    }
    
    # Function to categorize companies by size
    def categorize_size(employees):
        for range_name, (min_size, max_size) in size_ranges.items():
            if min_size <= employees <= max_size:
                return range_name
        return 'Other'  # For companies with < 5 employees or any other edge case
    
    # Add size category to dataframe
    df_with_size = df.copy()
    df_with_size['Size Category'] = df_with_size['Employees'].apply(categorize_size)
    
    # Group by size category
    size_metrics = pd.DataFrame()
    
    # Calculate metrics by size category
    size_counts = df_with_size.groupby('Size Category').size()
    size_employees = df_with_size.groupby('Size Category')['Employees'].sum()
    size_revenue = df_with_size.groupby('Size Category')['Revenue'].sum()
    size_profit = df_with_size.groupby('Size Category')['Profit'].sum()
    
    # Calculate average profit margin by size category
    size_profit_margin = df_with_size.groupby('Size Category').apply(
        lambda x: (x['Profit'].sum() / x['Revenue'].sum() * 100) if x['Revenue'].sum() > 0 else 0
    ).round(2)
    
    # Available metrics for company size
    metric_options = {
        "Companies by Size": size_counts,
        "Employees by Size": size_employees,
        "Revenue by Size": size_revenue,
        "Profit by Size": size_profit,
        "Average Profit Margin by Size": size_profit_margin
    }
    
    # Metric selection
    selected_metric = st.selectbox("Select Company Size Metric:", list(metric_options.keys()))
    
    # Prepare data for treemap
    size_df = pd.DataFrame({
        'Size Category': metric_options[selected_metric].index,
        'Value': metric_options[selected_metric].values
    })
    
    # Sort size categories in logical order
    sorted_categories = ['5-10', '11-25', '26-50', '51-100', '101+', 'Other']
    size_df['Size Order'] = size_df['Size Category'].apply(lambda x: sorted_categories.index(x) if x in sorted_categories else 999)
    size_df = size_df.sort_values('Size Order')
    
    # Add additional data for hover information
    size_df['Companies'] = size_counts.loc[size_df['Size Category']].values
    size_df['Employees'] = size_employees.loc[size_df['Size Category']].values
    size_df['Revenue_MNOK'] = (size_revenue.loc[size_df['Size Category']] / 1_000_000).values
    size_df['Profit_MNOK'] = (size_profit.loc[size_df['Size Category']] / 1_000_000).values
    size_df['Profit_Margin'] = size_profit_margin.loc[size_df['Size Category']].values
    
    # Calculate percentage of total
    total_value = size_df['Value'].sum()
    size_df['percentage'] = (size_df['Value'] / total_value * 100).round(1)
    
    # Format values for display
    if selected_metric in ["Revenue by Size", "Profit by Size"]:
        size_df['Value'] = size_df['Value'] / 1_000_000  # Convert to MNOK
        value_suffix = " MNOK"
    elif selected_metric == "Average Profit Margin by Size":
        value_suffix = "%"
    else:
        value_suffix = ""
    
    # Create treemap
    fig = px.treemap(
        size_df,
        values='Value',
        path=['Size Category'],
        title=f'{selected_metric}',
        custom_data=['percentage', 'Companies', 'Employees', 'Revenue_MNOK', 
                    'Profit_MNOK', 'Profit_Margin']
    )
    
    # Custom hover template
    hover_template = """
    <b>%{label}</b><br>
    Share of Total: %{customdata[0]:.1f}%<br>
    <br>
    Companies: %{customdata[1]:.0f}<br>
    Employees: %{customdata[2]:.0f}<br>
    Revenue: %{customdata[3]:.1f} MNOK<br>
    Profit: %{customdata[4]:.1f} MNOK<br>
    Profit Margin: %{customdata[5]:.1f}%<br>
    """
    
    # Text template based on metric type
    if selected_metric == "Companies by Size":
        text_template = '%{label} employees<br>%{value:.0f} companies<br>%{customdata[0]:.1f}% of total'
    elif selected_metric == "Employees by Size":
        text_template = '%{label} employees<br>%{value:.0f} employees<br>%{customdata[0]:.1f}% of total'
    elif selected_metric == "Revenue by Size":
        text_template = '%{label} employees<br>%{value:.1f} MNOK revenue<br>%{customdata[0]:.1f}% of total'
    elif selected_metric == "Profit by Size":
        text_template = '%{label} employees<br>%{value:.1f} MNOK profit<br>%{customdata[0]:.1f}% of total'
    elif selected_metric == "Average Profit Margin by Size":
        text_template = '%{label} employees<br>%{value:.1f}% profit margin'
    
    fig.update_traces(
        hovertemplate=hover_template,
        texttemplate=text_template,
        textposition='middle center',
        textfont=dict(size=16),  # Larger font size
        marker=dict(
            cornerradius=5,
            pad=dict(t=5, l=5, r=5, b=5)
        )
    )
    
    fig.update_layout(
        height=600,
        margin=dict(l=20, r=20, t=40, b=20)
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Display summary statistics
    if len(size_df) > 0:
        col1, col2, col3 = st.columns(3)
        
        # Format value based on metric type
        format_value = lambda x: f"{x:.1f}%" if selected_metric == "Average Profit Margin by Size" else \
                              f"{x:.1f} MNOK" if selected_metric in ["Revenue by Size", "Profit by Size"] else \
                              f"{x:.0f}"
        
        with col1:
            st.metric(
                f"Highest {selected_metric.split(' by ')[0]}",
                format_value(size_df['Value'].max()),
                f"{size_df.loc[size_df['Value'].idxmax(), 'Size Category']}"
            )
        
        with col2:
            st.metric(
                f"Average {selected_metric.split(' by ')[0]}",
                format_value(size_df['Value'].mean()),
                f"Total Size Categories: {len(size_df)}"
            )
        
        with col3:
            # Different third metric based on selected metric
            if selected_metric != "Employees by Size":
                max_employees_idx = size_df['Employees'].idxmax()
                st.metric(
                    "Most Employees",
                    f"{size_df.loc[max_employees_idx, 'Employees']:.0f}",
                    f"{size_df.loc[max_employees_idx, 'Size Category']}"
                )
            else:
                st.metric(
                    "Revenue per Employee",
                    f"{(size_df['Revenue_MNOK'].sum() / size_df['Employees'].sum()):.2f} MNOK",
                    f"Industry Average"
                )
    else:
        st.warning("No data available for the selected filters")