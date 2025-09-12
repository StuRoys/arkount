# calculations.py
"""
Centralized calculation utilities to ensure consistent weighted averages across all chart types.
"""

import pandas as pd

def calculate_weighted_metric(data, metric, display_metric=None, context='overall'):
    """
    Calculate properly weighted metric value based on metric type.
    
    Args:
        data: DataFrame with company data
        metric: The metric column name (e.g., 'Profit Margin (%)')
        display_metric: The display name (e.g., 'Profit margin %') - optional
        context: 'overall' for company averages, 'regional' for employee-weighted - optional
    
    Returns:
        float: Properly weighted metric value
    """
    if len(data) == 0:
        return 0
    
    # Handle profit margin calculations - always use total profit / total revenue
    if metric in ['Profit Margin (%)', 'Profit margin %'] or (display_metric and 'margin' in display_metric.lower()):
        total_profit = data['Profit'].sum()
        total_revenue = data['Revenue'].sum()
        if total_revenue > 0:
            return (total_profit / total_revenue) * 100
        return 0
    
    # Handle per-employee metrics - always use total metric / total employees
    elif metric.endswith('/Employee (NOK)') or (display_metric and '/employee' in display_metric.lower()):
        if metric.endswith('/Employee (NOK)'):
            base_metric = metric.replace('/Employee (NOK)', '')
        else:
            # Handle display names like 'Profit/employee'
            if 'profit' in metric.lower():
                base_metric = 'Profit'
            elif 'revenue' in metric.lower():
                base_metric = 'Revenue'
            elif 'cost' in metric.lower():
                base_metric = 'Cost'
            else:
                base_metric = metric.replace('/employee', '').capitalize()
        
        total_metric = data[base_metric].sum()
        total_employees = data['Employees'].sum()
        if total_employees > 0:
            return total_metric / total_employees
        return 0
    
    # Handle absolute monetary values - context determines weighting approach  
    elif metric in ['Revenue', 'Cost', 'Profit']:
        if context == 'overall':
            # For overall averages: simple mean (average per company)
            return data[metric].mean()
        else:
            # For regional/grouped analysis: employee-weighted averages
            weights = data['Employees']
            total_weight = weights.sum()
            if total_weight > 0:
                return (data[metric] * weights).sum() / total_weight
            else:
                # Fallback to simple mean if no employee data
                return data[metric].mean()
    
    # Handle employee counts - use company-level averages (no weighting)
    elif metric == 'Employees' or (display_metric and 'employee' in display_metric.lower() and 'per' not in display_metric.lower()):
        # For employee counts, we want the average employees per company
        return data.groupby('Company')['Employees'].first().mean() if 'Company' in data.columns else data['Employees'].mean()
    
    # Default: simple arithmetic mean for other metrics
    else:
        return data[metric].mean()

def calculate_top_companies_average(data, metric, display_metric=None, metric_values=None):
    """
    Calculate the average for top N companies based on the metric type.
    
    Args:
        data: DataFrame with the top companies data
        metric: The metric column name
        display_metric: The display name - optional
        metric_values: Pre-calculated metric values (for Average view) - optional
    
    Returns:
        float: Properly weighted average for the top companies
    """
    if metric_values is not None:
        # For Average view where we have pre-calculated weighted averages
        return metric_values.mean()
    
    # Use the standard weighted calculation with 'overall' context for Top X companies
    return calculate_weighted_metric(data, metric, display_metric, context='overall')

def calculate_overall_metric(data, metrics_df, metric, display_metric=None, year=None):
    """
    Calculate overall metric (for all filtered companies) with proper weighting.
    
    Args:
        data: DataFrame with raw company data
        metrics_df: DataFrame with calculated metrics
        metric: The metric column name
        display_metric: The display name - optional
        year: Specific year filter - optional
    
    Returns:
        tuple: (average_value, median_value)
    """
    if year is not None:
        year_data = data[data['Revenue year'] == year]
        year_metrics = metrics_df[data['Revenue year'] == year]
    else:
        year_data = data
        year_metrics = metrics_df
    
    if len(year_data) == 0:
        return 0, 0
    
    # Calculate weighted average with 'overall' context for company averages
    weighted_avg = calculate_weighted_metric(year_data, metric, display_metric, context='overall')
    
    # Median is always from the metrics DataFrame
    median_val = year_metrics[metric].median()
    
    return weighted_avg, median_val

def get_metric_display_format(display_metric, value):
    """
    Format a metric value for display based on the metric type.
    
    Args:
        display_metric: The display metric name
        value: The numeric value to format
    
    Returns:
        str: Formatted string for display
    """
    if 'margin' in display_metric.lower() and '%' in display_metric:
        return f"{value:,.2f}%"
    elif any(keyword in display_metric.lower() for keyword in ['total', '/employee']):
        return f"{value/1000000:,.2f} MNOK"
    elif 'employee' in display_metric.lower() and 'per' not in display_metric.lower():
        return f"{value:,.0f}"  # No decimals for employee counts
    else:
        return f"{value:,.2f}"