import plotly.express as px
import streamlit as st
import pandas as pd
import numpy as np
from utils.calculations import calculate_weighted_metric

def create_overview_grouped_treemap(df, metrics):
    """Create a grouped treemap for Overview page using same filtered data"""
    
    # Create metric name mappings for grouped analysis
    metric_display_to_data = {
        'Avg. Profit margin %': 'Profit Margin (%)',
        'Avg. Profit/employee': 'Profit/Employee (NOK)',
        'Avg. Profit per company': 'Profit',
        'Avg. Revenue/employee': 'Revenue/Employee (NOK)',
        'Avg. Revenue per company': 'Revenue',
        'Avg. Cost/employee': 'Cost/Employee (NOK)',
        'Avg. Cost per company': 'Cost',
        'Avg. Employees per company': 'Employees',
        'Total Revenue': 'Revenue',
        'Total Profit': 'Profit',
        'Total Cost': 'Cost',
        'Total Employees': 'Employees',
        'Total Companies': 'Company'
    }
    
    # Display options with clear average/total distinctions
    metric_options = [
        'Avg. Profit margin %',
        'Avg. Profit/employee', 
        'Avg. Profit per company',
        'Avg. Revenue/employee',
        'Avg. Revenue per company',
        'Avg. Cost/employee',
        'Avg. Cost per company',
        'Avg. Employees per company',
        'Total Revenue',
        'Total Profit',
        'Total Cost', 
        'Total Employees',
        'Total Companies'
    ]
    
    # Side-by-side layout for selectors (matching individual treemap)
    col1, col2 = st.columns(2)
    
    with col1:
        display_metric = st.selectbox('Select Metric:', metric_options, key='grouped_metric_select')
    
    with col2:
        # Year selector with 2024 first (same as individual treemap)
        available_years = sorted(df['Revenue year'].unique().tolist(), reverse=True)
        if len(available_years) > 1:
            year_options = [str(year) for year in available_years] + ['Average']
            year_selection = st.selectbox('Select Year View:', year_options, key='grouped_year_select')
        else:
            year_selection = str(available_years[0])
    
    # Get actual metric name for data operations
    metric = metric_display_to_data[display_metric]
    
    # Choose grouping type
    grouping_type = st.radio("Group by:", ["Region", "Location"], horizontal=True, key="overview_grouping_type")
    
    if grouping_type == "Region":
        create_overview_region_treemap(df, metrics, metric, display_metric, year_selection)
    else:  # "Location"
        create_overview_location_treemap(df, metrics, metric, display_metric, year_selection)

def create_overview_region_treemap(df, metrics, metric, display_metric, year_selection):
    """Create a treemap based on region grouping for Overview page"""
    
    # Calculate metrics for each region based on type
    def calculate_region_metric(region_data, metric, display_metric):
        """Calculate metric based on whether it's average or total"""
        if display_metric.startswith('Total '):
            # Handle total metrics
            if display_metric == 'Total Companies':
                return region_data['Company'].nunique()
            else:
                # Sum the metric values
                return region_data[metric].sum()
        else:
            # Handle average metrics
            if metric in ['Profit Margin (%)', 'Profit margin %']:
                total_profit = region_data['Profit'].sum()
                total_revenue = region_data['Revenue'].sum()
                if total_revenue > 0:
                    return (total_profit / total_revenue) * 100
                return 0
            elif metric.endswith('/Employee (NOK)') or metric.endswith('/employee'):
                if metric.endswith('/Employee (NOK)'):
                    base_metric = metric.replace('/Employee (NOK)', '')
                else:
                    base_metric = metric.replace('/employee', '').capitalize()
                total_metric = region_data[base_metric].sum()
                total_employees = region_data['Employees'].sum()
                if total_employees > 0:
                    return total_metric / total_employees
                return 0
            else:
                # Use centralized weighted calculation for consistency
                return calculate_weighted_metric(region_data, metric, display_metric, context='regional')
    
    # Prepare data based on year selection
    if year_selection == 'Average':
        # Calculate weighted averages for sorting
        region_groups = df.groupby('Region')
        weighted_averages = {}
        
        for region, group in region_groups:
            weighted_averages[region] = calculate_region_metric(group, metric, display_metric)
        
        # Sort regions by metric
        region_avg_series = pd.Series(weighted_averages)
        
        # Handle negative values for profit metrics (only for average metrics)
        if not display_metric.startswith('Total ') and metric in ['Profit', 'Profit/Employee (NOK)']:
            negative_regions = region_avg_series[region_avg_series < 0]
            if len(negative_regions) > 0:
                st.warning(f"⚠️ {len(negative_regions)} regions have negative {display_metric}. These are excluded from the treemap.")
                # Filter out negative values
                region_avg_series = region_avg_series[region_avg_series >= 0]
        
        # Create treemap data with MNOK conversion if needed
        display_values = region_avg_series.values
        if display_metric in ['Total Revenue', 'Total Cost', 'Total Profit', 'Avg. Revenue per company', 'Avg. Cost per company', 'Avg. Profit per company']:
            display_values = display_values / 1000000
        elif display_metric in ['Avg. Revenue/employee', 'Avg. Cost/employee', 'Avg. Profit/employee']:
            display_values = display_values / 1000000
            
        treemap_df = pd.DataFrame({
            'Region': region_avg_series.index,
            'Value': display_values
        })
        
    else:
        # Single year selection
        selected_year = int(year_selection)
        year_mask = df['Revenue year'] == selected_year
        df_single = df[year_mask].copy()
        metrics_single = metrics[year_mask].copy()
        
        # Group by region for single year
        region_groups = df_single.groupby('Region')
        region_values = {}
        
        for region, group in region_groups:
            region_values[region] = calculate_region_metric(group, metric, display_metric)
        
        region_series = pd.Series(region_values)
        
        # Handle negative values for profit metrics (only for average metrics)
        if not display_metric.startswith('Total ') and metric in ['Profit', 'Profit/Employee (NOK)']:
            negative_regions = region_series[region_series < 0]
            if len(negative_regions) > 0:
                st.warning(f"⚠️ {len(negative_regions)} regions have negative {display_metric} in {selected_year}. These are excluded from the treemap.")
                # Filter out negative values
                region_series = region_series[region_series >= 0]
        
        # Create treemap data with MNOK conversion if needed
        if len(region_series) > 0:
            display_values = region_series.values
            if display_metric in ['Total Revenue', 'Total Cost', 'Total Profit', 'Avg. Revenue per company', 'Avg. Cost per company', 'Avg. Profit per company']:
                display_values = display_values / 1000000
            elif display_metric in ['Avg. Revenue/employee', 'Avg. Cost/employee', 'Avg. Profit/employee']:
                display_values = display_values / 1000000
                
            treemap_df = pd.DataFrame({
                'Region': region_series.index,
                'Value': display_values
            })
        else:
            st.error("No regions with positive values to display.")
            return
    
    # Create hover data for treemap
    hover_data = []
    for region in treemap_df['Region']:
        region_data = df[df['Region'] == region]
        
        if year_selection == 'Average':
            # Calculate weighted averages for hover data
            weights = region_data['Employees']
            total_weight = weights.sum()
            
            if total_weight > 0:
                avg_revenue = (region_data['Revenue'] * weights).sum() / total_weight
                avg_cost = (region_data['Cost'] * weights).sum() / total_weight
                avg_profit = avg_revenue - avg_cost
                avg_profit_margin = (avg_profit / avg_revenue * 100) if avg_revenue != 0 else 0
                avg_employees = weights.mean()
                avg_rev_per_emp = avg_revenue / avg_employees if avg_employees != 0 else 0
                avg_profit_per_emp = avg_profit / avg_employees if avg_employees != 0 else 0
                avg_cost_per_emp = avg_cost / avg_employees if avg_employees != 0 else 0
            else:
                avg_revenue = region_data['Revenue'].mean()
                avg_cost = region_data['Cost'].mean()
                avg_profit = region_data['Profit'].mean()
                total_profit = region_data['Profit'].sum()
                total_revenue = region_data['Revenue'].sum()
                avg_profit_margin = (total_profit / total_revenue * 100) if total_revenue != 0 else 0
                avg_employees = region_data['Employees'].mean()
                avg_rev_per_emp = avg_revenue / avg_employees if avg_employees != 0 else 0
                avg_profit_per_emp = avg_profit / avg_employees if avg_employees != 0 else 0
                avg_cost_per_emp = avg_cost / avg_employees if avg_employees != 0 else 0
            
            hover_data.append({
                'Revenue': avg_revenue / 1000000,
                'Cost': avg_cost / 1000000,
                'Profit': avg_profit / 1000000,
                'Profit Margin': avg_profit_margin,
                'Employees': avg_employees,
                'Revenue/Employee': avg_rev_per_emp / 1000000,
                'Profit/Employee': avg_profit_per_emp / 1000000,
                'Cost/Employee': avg_cost_per_emp / 1000000,
                'Companies': region_data['Company'].nunique()
            })
        else:
            # Single year data
            selected_year = int(year_selection)
            year_data = region_data[region_data['Revenue year'] == selected_year]
            if len(year_data) > 0:
                # Aggregate data for the region in this year
                total_revenue = year_data['Revenue'].sum()
                total_cost = year_data['Cost'].sum()
                total_profit = year_data['Profit'].sum()
                total_employees = year_data['Employees'].sum()
                
                hover_data.append({
                    'Revenue': total_revenue / 1000000,
                    'Cost': total_cost / 1000000,
                    'Profit': total_profit / 1000000,
                    'Profit Margin': (total_profit / total_revenue * 100) if total_revenue != 0 else 0,
                    'Employees': total_employees,
                    'Revenue/Employee': (total_revenue / total_employees / 1000000) if total_employees != 0 else 0,
                    'Profit/Employee': (total_profit / total_employees / 1000000) if total_employees != 0 else 0,
                    'Cost/Employee': (total_cost / total_employees / 1000000) if total_employees != 0 else 0,
                    'Companies': year_data['Company'].nunique()
                })
            else:
                # Fallback empty data
                hover_data.append({
                    'Revenue': 0, 'Cost': 0, 'Profit': 0, 'Profit Margin': 0,
                    'Employees': 0, 'Revenue/Employee': 0, 'Profit/Employee': 0, 
                    'Cost/Employee': 0, 'Companies': 0
                })
    
    # Calculate percentage of total
    total_value = treemap_df['Value'].sum()
    treemap_df['percentage'] = (treemap_df['Value'] / total_value * 100).round(1)
    
    # Add hover data to dataframe
    hover_df = pd.DataFrame(hover_data)
    treemap_df = pd.concat([treemap_df, hover_df], axis=1)
    
    # Create treemap
    fig = px.treemap(
        treemap_df,
        values='Value',
        path=['Region'],
        title=f'Region Analysis: {display_metric} ({year_selection})',
        custom_data=['percentage', 'Revenue', 'Cost', 'Profit', 'Profit Margin', 
                     'Employees', 'Revenue/Employee', 'Profit/Employee', 'Cost/Employee', 'Companies']
    )
    
    # Format hover template
    # Determine unit based on metric type
    if display_metric == 'Avg. Profit margin %':
        unit = '%'
    elif display_metric in ['Total Revenue', 'Total Cost', 'Total Profit', 'Avg. Revenue per company', 'Avg. Cost per company', 'Avg. Profit per company', 'Avg. Revenue/employee', 'Avg. Cost/employee', 'Avg. Profit/employee']:
        unit = ' MNOK'
    else:
        unit = ''
    hover_template = f"""
    <b>%{{label}}</b><br>
    Share of Total: %{{customdata[0]:.1f}}%<br>
    <br>
    Companies: %{{customdata[9]:.0f}}<br>
    Revenue: %{{customdata[1]:,.1f}} MNOK<br>
    Cost: %{{customdata[2]:,.1f}} MNOK<br>
    Profit: %{{customdata[3]:,.1f}} MNOK<br>
    Profit Margin: %{{customdata[4]:.1f}}%<br>
    Employees: %{{customdata[5]:.0f}}<br>
    Revenue/Employee: %{{customdata[6]:,.2f}} MNOK<br>
    Profit/Employee: %{{customdata[7]:,.2f}} MNOK<br>
    Cost/Employee: %{{customdata[8]:,.2f}} MNOK
    """
    
    # Format text template
    if display_metric == 'Avg. Profit margin %':
        text_template = '%{label}<br>%{value:.1f}%'
    elif display_metric == 'Total Companies':
        text_template = '%{label}<br>%{value:.0f} companies'
    elif display_metric in ['Total Revenue', 'Total Cost', 'Total Profit']:
        text_template = '%{label}<br>%{value:,.1f} MNOK'
    elif display_metric in ['Avg. Revenue per company', 'Avg. Cost per company', 'Avg. Profit per company']:
        text_template = '%{label}<br>%{value:,.1f} MNOK'
    elif display_metric in ['Avg. Revenue/employee', 'Avg. Cost/employee', 'Avg. Profit/employee']:
        text_template = '%{label}<br>%{value:,.2f} MNOK'
    elif display_metric.startswith('Total '):
        text_template = '%{label}<br>%{value:,.0f}'
    else:
        text_template = '%{label}<br>%{value:,.0f}'
    
    # Update traces
    fig.update_traces(
        hovertemplate=hover_template,
        hoverlabel=dict(
            font=dict(size=16),
            bordercolor="white",
            bgcolor="rgba(255,255,255,0.95)", 
            align="left"
        ),
        texttemplate=text_template,
        textposition='middle center',
        marker=dict(
            cornerradius=5,
            pad=dict(t=5, l=5, r=5, b=5)
        )
    )
    
    # Update layout
    fig.update_layout(
        height=600,
        margin=dict(l=20, r=20, t=40, b=20)
    )
    
    st.plotly_chart(fig, use_container_width=True)

def create_overview_location_treemap(df, metrics, metric, display_metric, year_selection):
    """Create a treemap based on location grouping for Overview page"""
    
    # Calculate metrics for each location based on type
    def calculate_location_metric(location_data, metric, display_metric):
        """Calculate metric based on whether it's average or total"""
        if display_metric.startswith('Total '):
            # Handle total metrics
            if display_metric == 'Total Companies':
                return location_data['Company'].nunique()
            else:
                # Sum the metric values
                return location_data[metric].sum()
        else:
            # Handle average metrics
            if metric in ['Profit Margin (%)', 'Profit margin %']:
                total_profit = location_data['Profit'].sum()
                total_revenue = location_data['Revenue'].sum()
                if total_revenue > 0:
                    return (total_profit / total_revenue) * 100
                return 0
            elif metric.endswith('/Employee (NOK)') or metric.endswith('/employee'):
                if metric.endswith('/Employee (NOK)'):
                    base_metric = metric.replace('/Employee (NOK)', '')
                else:
                    base_metric = metric.replace('/employee', '').capitalize()
                total_metric = location_data[base_metric].sum()
                total_employees = location_data['Employees'].sum()
                if total_employees > 0:
                    return total_metric / total_employees
                return 0
            else:
                # Use centralized weighted calculation for consistency
                return calculate_weighted_metric(location_data, metric, display_metric, context='regional')
    
    # Prepare data based on year selection
    if year_selection == 'Average':
        # Calculate weighted averages for sorting
        location_groups = df.groupby('Location')
        weighted_averages = {}
        
        for location, group in location_groups:
            weighted_averages[location] = calculate_location_metric(group, metric, display_metric)
        
        # Sort locations by metric
        location_avg_series = pd.Series(weighted_averages)
        
        # Handle negative values for profit metrics (only for average metrics)
        if not display_metric.startswith('Total ') and metric in ['Profit', 'Profit/Employee (NOK)']:
            negative_locations = location_avg_series[location_avg_series < 0]
            if len(negative_locations) > 0:
                st.warning(f"⚠️ {len(negative_locations)} locations have negative {display_metric}. These are excluded from the treemap.")
                # Filter out negative values
                location_avg_series = location_avg_series[location_avg_series >= 0]
        
        # Create treemap data with MNOK conversion if needed
        display_values = location_avg_series.values
        if display_metric in ['Total Revenue', 'Total Cost', 'Total Profit', 'Avg. Revenue per company', 'Avg. Cost per company', 'Avg. Profit per company']:
            display_values = display_values / 1000000
        elif display_metric in ['Avg. Revenue/employee', 'Avg. Cost/employee', 'Avg. Profit/employee']:
            display_values = display_values / 1000000
            
        treemap_df = pd.DataFrame({
            'Location': location_avg_series.index,
            'Value': display_values
        })
        
    else:
        # Single year selection
        selected_year = int(year_selection)
        year_mask = df['Revenue year'] == selected_year
        df_single = df[year_mask].copy()
        metrics_single = metrics[year_mask].copy()
        
        # Group by location for single year
        location_groups = df_single.groupby('Location')
        location_values = {}
        
        for location, group in location_groups:
            location_values[location] = calculate_location_metric(group, metric, display_metric)
        
        location_series = pd.Series(location_values)
        
        # Handle negative values for profit metrics (only for average metrics)
        if not display_metric.startswith('Total ') and metric in ['Profit', 'Profit/Employee (NOK)']:
            negative_locations = location_series[location_series < 0]
            if len(negative_locations) > 0:
                st.warning(f"⚠️ {len(negative_locations)} locations have negative {display_metric} in {selected_year}. These are excluded from the treemap.")
                # Filter out negative values
                location_series = location_series[location_series >= 0]
        
        # Create treemap data with MNOK conversion if needed
        if len(location_series) > 0:
            display_values = location_series.values
            if display_metric in ['Total Revenue', 'Total Cost', 'Total Profit', 'Avg. Revenue per company', 'Avg. Cost per company', 'Avg. Profit per company']:
                display_values = display_values / 1000000
            elif display_metric in ['Avg. Revenue/employee', 'Avg. Cost/employee', 'Avg. Profit/employee']:
                display_values = display_values / 1000000
                
            treemap_df = pd.DataFrame({
                'Location': location_series.index,
                'Value': display_values
            })
        else:
            st.error("No locations with positive values to display.")
            return
    
    # Create hover data for treemap
    hover_data = []
    for location in treemap_df['Location']:
        location_data = df[df['Location'] == location]
        
        if year_selection == 'Average':
            # Calculate weighted averages for hover data
            weights = location_data['Employees']
            total_weight = weights.sum()
            
            if total_weight > 0:
                avg_revenue = (location_data['Revenue'] * weights).sum() / total_weight
                avg_cost = (location_data['Cost'] * weights).sum() / total_weight
                avg_profit = avg_revenue - avg_cost
                avg_profit_margin = (avg_profit / avg_revenue * 100) if avg_revenue != 0 else 0
                avg_employees = weights.mean()
                avg_rev_per_emp = avg_revenue / avg_employees if avg_employees != 0 else 0
                avg_profit_per_emp = avg_profit / avg_employees if avg_employees != 0 else 0
                avg_cost_per_emp = avg_cost / avg_employees if avg_employees != 0 else 0
            else:
                avg_revenue = location_data['Revenue'].mean()
                avg_cost = location_data['Cost'].mean()
                avg_profit = location_data['Profit'].mean()
                total_profit = location_data['Profit'].sum()
                total_revenue = location_data['Revenue'].sum()
                avg_profit_margin = (total_profit / total_revenue * 100) if total_revenue != 0 else 0
                avg_employees = location_data['Employees'].mean()
                avg_rev_per_emp = avg_revenue / avg_employees if avg_employees != 0 else 0
                avg_profit_per_emp = avg_profit / avg_employees if avg_employees != 0 else 0
                avg_cost_per_emp = avg_cost / avg_employees if avg_employees != 0 else 0
            
            hover_data.append({
                'Revenue': avg_revenue,
                'Cost': avg_cost,
                'Profit': avg_profit,
                'Profit Margin': avg_profit_margin,
                'Employees': avg_employees,
                'Revenue/Employee': avg_rev_per_emp,
                'Profit/Employee': avg_profit_per_emp,
                'Cost/Employee': avg_cost_per_emp,
                'Companies': location_data['Company'].nunique()
            })
        else:
            # Single year data
            selected_year = int(year_selection)
            year_data = location_data[location_data['Revenue year'] == selected_year]
            if len(year_data) > 0:
                # Aggregate data for the location in this year
                total_revenue = year_data['Revenue'].sum()
                total_cost = year_data['Cost'].sum()
                total_profit = year_data['Profit'].sum()
                total_employees = year_data['Employees'].sum()
                
                hover_data.append({
                    'Revenue': total_revenue / 1000000,
                    'Cost': total_cost / 1000000,
                    'Profit': total_profit / 1000000,
                    'Profit Margin': (total_profit / total_revenue * 100) if total_revenue != 0 else 0,
                    'Employees': total_employees,
                    'Revenue/Employee': (total_revenue / total_employees / 1000000) if total_employees != 0 else 0,
                    'Profit/Employee': (total_profit / total_employees / 1000000) if total_employees != 0 else 0,
                    'Cost/Employee': (total_cost / total_employees / 1000000) if total_employees != 0 else 0,
                    'Companies': year_data['Company'].nunique()
                })
            else:
                # Fallback empty data
                hover_data.append({
                    'Revenue': 0, 'Cost': 0, 'Profit': 0, 'Profit Margin': 0,
                    'Employees': 0, 'Revenue/Employee': 0, 'Profit/Employee': 0, 
                    'Cost/Employee': 0, 'Companies': 0
                })
    
    # Calculate percentage of total
    total_value = treemap_df['Value'].sum()
    treemap_df['percentage'] = (treemap_df['Value'] / total_value * 100).round(1)
    
    # Add hover data to dataframe
    hover_df = pd.DataFrame(hover_data)
    treemap_df = pd.concat([treemap_df, hover_df], axis=1)
    
    # Create treemap
    fig = px.treemap(
        treemap_df,
        values='Value',
        path=['Location'],
        title=f'Location Analysis: {display_metric} ({year_selection})',
        custom_data=['percentage', 'Revenue', 'Cost', 'Profit', 'Profit Margin', 
                     'Employees', 'Revenue/Employee', 'Profit/Employee', 'Cost/Employee', 'Companies']
    )
    
    # Format hover template
    # Determine unit based on metric type
    if display_metric == 'Avg. Profit margin %':
        unit = '%'
    elif display_metric in ['Total Revenue', 'Total Cost', 'Total Profit', 'Avg. Revenue per company', 'Avg. Cost per company', 'Avg. Profit per company', 'Avg. Revenue/employee', 'Avg. Cost/employee', 'Avg. Profit/employee']:
        unit = ' MNOK'
    else:
        unit = ''
    hover_template = f"""
    <b>%{{label}}</b><br>
    Share of Total: %{{customdata[0]:.1f}}%<br>
    <br>
    Companies: %{{customdata[9]:.0f}}<br>
    Revenue: %{{customdata[1]:,.1f}} MNOK<br>
    Cost: %{{customdata[2]:,.1f}} MNOK<br>
    Profit: %{{customdata[3]:,.1f}} MNOK<br>
    Profit Margin: %{{customdata[4]:.1f}}%<br>
    Employees: %{{customdata[5]:.0f}}<br>
    Revenue/Employee: %{{customdata[6]:,.2f}} MNOK<br>
    Profit/Employee: %{{customdata[7]:,.2f}} MNOK<br>
    Cost/Employee: %{{customdata[8]:,.2f}} MNOK
    """
    
    # Format text template
    if display_metric == 'Avg. Profit margin %':
        text_template = '%{label}<br>%{value:.1f}%'
    elif display_metric == 'Total Companies':
        text_template = '%{label}<br>%{value:.0f} companies'
    elif display_metric in ['Total Revenue', 'Total Cost', 'Total Profit']:
        text_template = '%{label}<br>%{value:,.1f} MNOK'
    elif display_metric in ['Avg. Revenue per company', 'Avg. Cost per company', 'Avg. Profit per company']:
        text_template = '%{label}<br>%{value:,.1f} MNOK'
    elif display_metric in ['Avg. Revenue/employee', 'Avg. Cost/employee', 'Avg. Profit/employee']:
        text_template = '%{label}<br>%{value:,.2f} MNOK'
    elif display_metric.startswith('Total '):
        text_template = '%{label}<br>%{value:,.0f}'
    else:
        text_template = '%{label}<br>%{value:,.0f}'
    
    # Update traces
    fig.update_traces(
        hovertemplate=hover_template,
        hoverlabel=dict(
            font=dict(size=16),
            bordercolor="white",
            bgcolor="rgba(255,255,255,0.95)", 
            align="left"
        ),
        texttemplate=text_template,
        textposition='middle center',
        marker=dict(
            cornerradius=5,
            pad=dict(t=5, l=5, r=5, b=5)
        )
    )
    
    # Update layout
    fig.update_layout(
        height=600,
        margin=dict(l=20, r=20, t=40, b=20)
    )
    
    st.plotly_chart(fig, use_container_width=True)

def create_overview_company_size_treemap(df, metrics, metric, display_metric, year_selection):
    """Create a treemap based on company size grouping for Overview page"""
    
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
    
    # Calculate metrics for each size category based on type
    def calculate_size_metric(size_data, metric, display_metric):
        """Calculate metric based on whether it's average or total"""
        if display_metric.startswith('Total '):
            # Handle total metrics
            if display_metric == 'Total Companies':
                return size_data['Company'].nunique()
            else:
                # Sum the metric values
                return size_data[metric].sum()
        else:
            # Handle average metrics
            if metric in ['Profit Margin (%)', 'Profit margin %']:
                total_profit = size_data['Profit'].sum()
                total_revenue = size_data['Revenue'].sum()
                if total_revenue > 0:
                    return (total_profit / total_revenue) * 100
                return 0
            elif metric.endswith('/Employee (NOK)') or metric.endswith('/employee'):
                if metric.endswith('/Employee (NOK)'):
                    base_metric = metric.replace('/Employee (NOK)', '')
                else:
                    base_metric = metric.replace('/employee', '').capitalize()
                total_metric = size_data[base_metric].sum()
                total_employees = size_data['Employees'].sum()
                if total_employees > 0:
                    return total_metric / total_employees
                return 0
            else:
                # Use centralized weighted calculation for consistency
                return calculate_weighted_metric(size_data, metric, display_metric, context='regional')
    
    # Prepare data based on year selection
    if year_selection == 'Average':
        # Calculate weighted averages for sorting
        size_groups = df_with_size.groupby('Size Category')
        weighted_averages = {}
        
        for size_cat, group in size_groups:
            weighted_averages[size_cat] = calculate_size_metric(group, metric, display_metric)
        
        # Sort size categories by metric
        size_avg_series = pd.Series(weighted_averages)
        
        # Handle negative values for profit metrics (only for average metrics)
        if not display_metric.startswith('Total ') and metric in ['Profit', 'Profit/Employee (NOK)']:
            negative_sizes = size_avg_series[size_avg_series < 0]
            if len(negative_sizes) > 0:
                st.warning(f"⚠️ {len(negative_sizes)} size categories have negative {display_metric}. These are excluded from the treemap.")
                # Filter out negative values
                size_avg_series = size_avg_series[size_avg_series >= 0]
        
        # Create treemap data with MNOK conversion if needed
        display_values = size_avg_series.values
        if display_metric in ['Total Revenue', 'Total Cost', 'Total Profit', 'Avg. Revenue per company', 'Avg. Cost per company', 'Avg. Profit per company']:
            display_values = display_values / 1000000
        elif display_metric in ['Avg. Revenue/employee', 'Avg. Cost/employee', 'Avg. Profit/employee']:
            display_values = display_values / 1000000
            
        treemap_df = pd.DataFrame({
            'Size Category': size_avg_series.index,
            'Value': display_values
        })
        
    else:
        # Single year selection
        selected_year = int(year_selection)
        year_mask = df_with_size['Revenue year'] == selected_year
        df_single = df_with_size[year_mask].copy()
        
        # Group by size category for single year
        size_groups = df_single.groupby('Size Category')
        size_values = {}
        
        for size_cat, group in size_groups:
            size_values[size_cat] = calculate_size_metric(group, metric, display_metric)
        
        size_series = pd.Series(size_values)
        
        # Handle negative values for profit metrics (only for average metrics)
        if not display_metric.startswith('Total ') and metric in ['Profit', 'Profit/Employee (NOK)']:
            negative_sizes = size_series[size_series < 0]
            if len(negative_sizes) > 0:
                st.warning(f"⚠️ {len(negative_sizes)} size categories have negative {display_metric} in {selected_year}. These are excluded from the treemap.")
                # Filter out negative values
                size_series = size_series[size_series >= 0]
        
        # Create treemap data with MNOK conversion if needed
        if len(size_series) > 0:
            display_values = size_series.values
            if display_metric in ['Total Revenue', 'Total Cost', 'Total Profit', 'Avg. Revenue per company', 'Avg. Cost per company', 'Avg. Profit per company']:
                display_values = display_values / 1000000
            elif display_metric in ['Avg. Revenue/employee', 'Avg. Cost/employee', 'Avg. Profit/employee']:
                display_values = display_values / 1000000
                
            treemap_df = pd.DataFrame({
                'Size Category': size_series.index,
                'Value': display_values
            })
        else:
            st.error("No size categories with positive values to display.")
            return
    
    # Sort size categories in logical order
    sorted_categories = ['5-10', '11-25', '26-50', '51-100', '101+', 'Other']
    treemap_df['Size Order'] = treemap_df['Size Category'].apply(lambda x: sorted_categories.index(x) if x in sorted_categories else 999)
    treemap_df = treemap_df.sort_values('Size Order')
    
    # Create hover data for treemap
    hover_data = []
    for size_cat in treemap_df['Size Category']:
        size_data = df_with_size[df_with_size['Size Category'] == size_cat]
        
        if year_selection == 'Average':
            # Calculate weighted averages for hover data
            weights = size_data['Employees']
            total_weight = weights.sum()
            
            if total_weight > 0:
                avg_revenue = (size_data['Revenue'] * weights).sum() / total_weight
                avg_cost = (size_data['Cost'] * weights).sum() / total_weight
                avg_profit = avg_revenue - avg_cost
                avg_profit_margin = (avg_profit / avg_revenue * 100) if avg_revenue != 0 else 0
                avg_employees = weights.mean()
                avg_rev_per_emp = avg_revenue / avg_employees if avg_employees != 0 else 0
                avg_profit_per_emp = avg_profit / avg_employees if avg_employees != 0 else 0
                avg_cost_per_emp = avg_cost / avg_employees if avg_employees != 0 else 0
            else:
                avg_revenue = size_data['Revenue'].mean()
                avg_cost = size_data['Cost'].mean()
                avg_profit = size_data['Profit'].mean()
                total_profit = size_data['Profit'].sum()
                total_revenue = size_data['Revenue'].sum()
                avg_profit_margin = (total_profit / total_revenue * 100) if total_revenue != 0 else 0
                avg_employees = size_data['Employees'].mean()
                avg_rev_per_emp = avg_revenue / avg_employees if avg_employees != 0 else 0
                avg_profit_per_emp = avg_profit / avg_employees if avg_employees != 0 else 0
                avg_cost_per_emp = avg_cost / avg_employees if avg_employees != 0 else 0
            
            hover_data.append({
                'Revenue': avg_revenue,
                'Cost': avg_cost,
                'Profit': avg_profit,
                'Profit Margin': avg_profit_margin,
                'Employees': avg_employees,
                'Revenue/Employee': avg_rev_per_emp,
                'Profit/Employee': avg_profit_per_emp,
                'Cost/Employee': avg_cost_per_emp,
                'Companies': size_data['Company'].nunique()
            })
        else:
            # Single year data
            selected_year = int(year_selection)
            year_data = size_data[size_data['Revenue year'] == selected_year]
            if len(year_data) > 0:
                # Aggregate data for the size category in this year
                total_revenue = year_data['Revenue'].sum()
                total_cost = year_data['Cost'].sum()
                total_profit = year_data['Profit'].sum()
                total_employees = year_data['Employees'].sum()
                
                hover_data.append({
                    'Revenue': total_revenue / 1000000,
                    'Cost': total_cost / 1000000,
                    'Profit': total_profit / 1000000,
                    'Profit Margin': (total_profit / total_revenue * 100) if total_revenue != 0 else 0,
                    'Employees': total_employees,
                    'Revenue/Employee': (total_revenue / total_employees / 1000000) if total_employees != 0 else 0,
                    'Profit/Employee': (total_profit / total_employees / 1000000) if total_employees != 0 else 0,
                    'Cost/Employee': (total_cost / total_employees / 1000000) if total_employees != 0 else 0,
                    'Companies': year_data['Company'].nunique()
                })
            else:
                # Fallback empty data
                hover_data.append({
                    'Revenue': 0, 'Cost': 0, 'Profit': 0, 'Profit Margin': 0,
                    'Employees': 0, 'Revenue/Employee': 0, 'Profit/Employee': 0, 
                    'Cost/Employee': 0, 'Companies': 0
                })
    
    # Calculate percentage of total
    total_value = treemap_df['Value'].sum()
    treemap_df['percentage'] = (treemap_df['Value'] / total_value * 100).round(1)
    
    # Add hover data to dataframe
    hover_df = pd.DataFrame(hover_data)
    treemap_df = pd.concat([treemap_df, hover_df], axis=1)
    
    # Create treemap
    fig = px.treemap(
        treemap_df,
        values='Value',
        path=['Size Category'],
        title=f'Company Size Analysis: {display_metric} ({year_selection})',
        custom_data=['percentage', 'Revenue', 'Cost', 'Profit', 'Profit Margin', 
                     'Employees', 'Revenue/Employee', 'Profit/Employee', 'Cost/Employee', 'Companies']
    )
    
    # Format hover template
    # Determine unit based on metric type
    if display_metric == 'Avg. Profit margin %':
        unit = '%'
    elif display_metric in ['Total Revenue', 'Total Cost', 'Total Profit', 'Avg. Revenue per company', 'Avg. Cost per company', 'Avg. Profit per company', 'Avg. Revenue/employee', 'Avg. Cost/employee', 'Avg. Profit/employee']:
        unit = ' MNOK'
    else:
        unit = ''
    hover_template = f"""
    <b>%{{label}} employees</b><br>
    {display_metric}: %{{value:.1f}}{unit}<br>
    Share of Total: %{{customdata[0]:.1f}}%<br>
    <br>
    Companies: %{{customdata[9]:.0f}}<br>
    Revenue: %{{customdata[1]:,.1f}} MNOK<br>
    Cost: %{{customdata[2]:,.1f}} MNOK<br>
    Profit: %{{customdata[3]:,.1f}} MNOK<br>
    Profit Margin: %{{customdata[4]:.1f}}%<br>
    Employees: %{{customdata[5]:.0f}}<br>
    Revenue/Employee: %{{customdata[6]:,.2f}} MNOK<br>
    Profit/Employee: %{{customdata[7]:,.2f}} MNOK<br>
    Cost/Employee: %{{customdata[8]:,.2f}} MNOK
    """
    
    # Format text template
    if display_metric == 'Profit margin %':
        text_template = '%{label} employees<br>%{value:.1f}%'
    else:
        text_template = '%{label} employees<br>%{value:,.0f}'
    
    # Update traces
    fig.update_traces(
        hovertemplate=hover_template,
        hoverlabel=dict(
            font=dict(size=16),
            bordercolor="white",
            bgcolor="rgba(255,255,255,0.95)", 
            align="left"
        ),
        texttemplate=text_template,
        textposition='middle center',
        marker=dict(
            cornerradius=5,
            pad=dict(t=5, l=5, r=5, b=5)
        )
    )
    
    # Update layout
    fig.update_layout(
        height=600,
        margin=dict(l=20, r=20, t=40, b=20)
    )
    
    st.plotly_chart(fig, use_container_width=True)