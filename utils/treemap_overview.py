import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import pandas as pd

def create_overview_treemap(metrics, df):
    """Create a treemap visualization for the Overview page with same options as bar chart"""
    
    # Create metric name mappings
    metric_display_to_data = {
        'Profit margin %': 'Profit Margin (%)',
        'Profit/employee': 'Profit/Employee (NOK)',
        'Profit total': 'Profit',
        'Revenue/employee': 'Revenue/Employee (NOK)',
        'Revenue total': 'Revenue',
        'Cost/employee': 'Cost/Employee (NOK)',
        'Cost total': 'Cost',
        'Employees': 'Employees'
    }
    
    # Display options with new naming
    metric_options = [
        'Profit margin %',
        'Profit/employee', 
        'Profit total',
        'Revenue/employee',
        'Revenue total',
        'Cost/employee',
        'Cost total',
        'Employees'
    ]
    
    # Side-by-side layout for selectors
    col1, col2, col3 = st.columns(3)
    
    with col1:
        display_metric = st.selectbox('Select Metric:', metric_options, key='treemap_metric_select')
    
    with col2:
        # Year selector with 2024 first
        available_years = sorted(df['Revenue year'].unique().tolist(), reverse=True)
        if len(available_years) > 1:
            year_options = [str(year) for year in available_years] + ['Average']
            year_selection = st.selectbox('Select Year View:', year_options, key='treemap_year_select')
        else:
            year_selection = str(available_years[0])
    
    # Get actual metric name for data operations
    metric = metric_display_to_data[display_metric]
    
    # Calculate overall metrics for ALL companies
    available_years = sorted(df['Revenue year'].unique().tolist())

    with col3:

        # Company limit slider
        total_companies = df['Company'].nunique()
        num_companies = st.slider('Number of companies to display:', 
                                min_value=0, 
                                max_value=total_companies, 
                                value=min(10, total_companies),
                                key='treemap_company_slider')
    
    # Calculate weighted averages for each company
    def calculate_weighted_average(company_data, metric):
        """Calculate weighted average based on metric type"""
        if metric in ['Profit Margin (%)', 'Profit margin %']:
            total_profit = company_data['Profit'].sum()
            total_revenue = company_data['Revenue'].sum()
            if total_revenue > 0:
                return (total_profit / total_revenue) * 100
            return 0
        elif metric.endswith('/Employee (NOK)') or metric.endswith('/employee'):
            if metric.endswith('/Employee (NOK)'):
                base_metric = metric.replace('/Employee (NOK)', '')
            else:
                base_metric = metric.replace('/employee', '').capitalize()
            total_metric = company_data[base_metric].sum()
            total_employees = company_data['Employees'].sum()
            if total_employees > 0:
                return total_metric / total_employees
            return 0
        else:
            return company_data[metric].mean()
    
    # Prepare data based on year selection
    if year_selection == 'Average' or year_selection == 'Combined':
        # Calculate weighted averages for sorting
        company_groups = df.groupby('Company')
        weighted_averages = {}
        
        for company, group in company_groups:
            weighted_averages[company] = calculate_weighted_average(group, metric)
        
        # Sort and take top N companies
        company_avg_series = pd.Series(weighted_averages)
        
        # Handle negative values for profit metrics
        if metric in ['Profit', 'Profit/Employee (NOK)']:
            negative_companies = company_avg_series[company_avg_series < 0]
            if len(negative_companies) > 0:
                st.warning(f"⚠️ {len(negative_companies)} companies have negative {display_metric}. These are excluded from the treemap.")
                # Filter out negative values
                company_avg_series = company_avg_series[company_avg_series >= 0]
        
        top_companies = company_avg_series.nlargest(num_companies)
        
        # Create treemap data
        # Convert values to MNOK for display if needed
        display_values = top_companies.values
        if metric in ['Revenue', 'Cost', 'Profit']:
            display_values = display_values / 1000000
        elif metric in ['Revenue/Employee (NOK)', 'Cost/Employee (NOK)', 'Profit/Employee (NOK)']:
            display_values = display_values / 1000000
            
        treemap_df = pd.DataFrame({
            'Company': top_companies.index,
            'Value': display_values
        })
        
    else:
        # Single year selection
        selected_year = int(year_selection)
        year_mask = df['Revenue year'] == selected_year
        df_single = df[year_mask].copy()
        metrics_single = metrics[year_mask].copy()
        
        # Handle negative values for profit metrics
        if metric in ['Profit', 'Profit/Employee (NOK)']:
            negative_mask = metrics_single[metric] < 0
            negative_count = negative_mask.sum()
            if negative_count > 0:
                st.warning(f"⚠️ {negative_count} companies have negative {display_metric} in {selected_year}. These are excluded from the treemap.")
                # Filter out negative values
                df_single = df_single[~negative_mask]
                metrics_single = metrics_single[~negative_mask]
        
        # Sort by metric and take top N
        if len(metrics_single) > 0:
            top_indices = metrics_single[metric].nlargest(min(num_companies, len(metrics_single))).index
            df_viz = df_single.loc[top_indices]
            metrics_viz = metrics_single.loc[top_indices]
            
            # Convert values to MNOK for display if needed
            display_values = metrics_viz[metric].values
            if metric in ['Revenue', 'Cost', 'Profit']:
                display_values = display_values / 1000000
            elif metric in ['Revenue/Employee (NOK)', 'Cost/Employee (NOK)', 'Profit/Employee (NOK)']:
                display_values = display_values / 1000000
                
            treemap_df = pd.DataFrame({
                'Company': df_viz['Company'].values,
                'Value': display_values
            })
        else:
            st.error("No companies with positive values to display.")
            return
    
    # Create hover data for treemap
    hover_data = []
    for company in treemap_df['Company']:
        company_data = df[df['Company'] == company]
        
        if year_selection in ['Average', 'Combined']:
            # Calculate weighted averages for hover data
            weights = company_data['Employees']
            total_weight = weights.sum()
            
            if total_weight > 0:
                avg_revenue = (company_data['Revenue'] * weights).sum() / total_weight
                avg_cost = (company_data['Cost'] * weights).sum() / total_weight
                avg_profit = avg_revenue - avg_cost
                avg_profit_margin = (avg_profit / avg_revenue * 100) if avg_revenue != 0 else 0
                avg_employees = weights.mean()
                avg_rev_per_emp = avg_revenue / avg_employees if avg_employees != 0 else 0
                avg_profit_per_emp = avg_profit / avg_employees if avg_employees != 0 else 0
                avg_cost_per_emp = avg_cost / avg_employees if avg_employees != 0 else 0
            else:
                avg_revenue = company_data['Revenue'].mean()
                avg_cost = company_data['Cost'].mean()
                avg_profit = company_data['Profit'].mean()
                total_profit = company_data['Profit'].sum()
                total_revenue = company_data['Revenue'].sum()
                avg_profit_margin = (total_profit / total_revenue * 100) if total_revenue != 0 else 0
                avg_employees = company_data['Employees'].mean()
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
                'Cost/Employee': avg_cost_per_emp / 1000000
            })
        else:
            # Single year data
            year_data = company_data[company_data['Revenue year'] == selected_year]
            if len(year_data) > 0:
                hover_data.append({
                    'Revenue': year_data['Revenue'].iloc[0] / 1000000,
                    'Cost': year_data['Cost'].iloc[0] / 1000000,
                    'Profit': year_data['Profit'].iloc[0] / 1000000,
                    'Profit Margin': (year_data['Profit'].iloc[0] / year_data['Revenue'].iloc[0] * 100) if year_data['Revenue'].iloc[0] != 0 else 0,
                    'Employees': year_data['Employees'].iloc[0],
                    'Revenue/Employee': (year_data['Revenue'].iloc[0] / year_data['Employees'].iloc[0] / 1000000) if year_data['Employees'].iloc[0] != 0 else 0,
                    'Profit/Employee': (year_data['Profit'].iloc[0] / year_data['Employees'].iloc[0] / 1000000) if year_data['Employees'].iloc[0] != 0 else 0,
                    'Cost/Employee': (year_data['Cost'].iloc[0] / year_data['Employees'].iloc[0] / 1000000) if year_data['Employees'].iloc[0] != 0 else 0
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
        path=['Company'],
        title=f'Top {num_companies} Companies: {display_metric} ({year_selection})',
        custom_data=['percentage', 'Revenue', 'Cost', 'Profit', 'Profit Margin', 
                     'Employees', 'Revenue/Employee', 'Profit/Employee', 'Cost/Employee']
    )
    
    # Format hover template
    # Determine unit based on metric type
    if display_metric == 'Profit margin %':
        unit = '%'
    elif display_metric in ['Profit total', 'Revenue total', 'Cost total', 'Profit/employee', 'Revenue/employee', 'Cost/employee']:
        unit = ' MNOK'
    else:
        unit = ''
    hover_template = f"""
    <b>%{{label}}</b><br>
    Share of Total: %{{customdata[0]:.1f}}%<br>
    <br>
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
        text_template = '%{label}<br>%{value:.1f}%'
    elif display_metric in ['Profit total', 'Revenue total', 'Cost total']:
        text_template = '%{label}<br>%{value:,.1f} MNOK'
    elif display_metric in ['Profit/employee', 'Revenue/employee', 'Cost/employee']:
        text_template = '%{label}<br>%{value:,.2f} MNOK'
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

    with st.container(border=True):
            # Calculate "Top X Companies" average for displayed data
            if year_selection in ['Average', 'Combined']:
                top_companies_avg = treemap_df['Value'].mean()
                top_companies_data_label = f"Top {num_companies} Companies (Weighted Average)"
            else:
                # Single year - use original values before MNOK conversion
                if metric in ['Revenue', 'Cost', 'Profit']:
                    top_companies_avg = (treemap_df['Value'] * 1000000).mean()  # Convert back from MNOK
                elif metric in ['Revenue/Employee (NOK)', 'Cost/Employee (NOK)', 'Profit/Employee (NOK)']:
                    top_companies_avg = (treemap_df['Value'] * 1000000).mean()  # Convert back from MNOK
                else:
                    top_companies_avg = treemap_df['Value'].mean()
                top_companies_data_label = f"Top {num_companies} Companies ({year_selection})"
            
            # Format the top companies average for display
            if display_metric == 'Profit margin %':
                top_avg_display = f"{top_companies_avg:,.2f}%"
            elif display_metric in ['Profit total', 'Revenue total', 'Cost total', 'Profit/employee', 'Revenue/employee', 'Cost/employee']:
                if year_selection in ['Average', 'Combined']:
                    # treemap_df['Value'] is already in MNOK for these metrics
                    top_avg_display = f"{top_companies_avg:,.2f} MNOK"
                else:
                    # Convert to MNOK
                    top_avg_display = f"{top_companies_avg/1000000:,.2f} MNOK"
            else:
                top_avg_display = f"{top_companies_avg:,.2f}"
            if year_selection == 'Combined' and len(available_years) >= 2:
                # Year-over-year analysis
                col1, col2 = st.columns(2)
                
                # Calculate overall averages and medians for each year
                year_averages = {}
                year_medians = {}
                
                for year in available_years:
                    year_data = df[df['Revenue year'] == year]
                    year_metrics = metrics[df['Revenue year'] == year]
                    
                    if metric in ['Revenue', 'Cost', 'Profit']:
                        # Employee-weighted average for monetary values
                        weights = year_data['Employees']
                        total_weight = weights.sum()
                        if total_weight > 0:
                            year_averages[year] = (year_data[metric] * weights).sum() / total_weight
                        else:
                            year_averages[year] = year_data[metric].mean()
                    else:
                        # Weighted average for profit margin (total profit / total revenue)
                        if metric == 'Profit Margin (%)':
                            total_profit = year_data['Profit'].sum()
                            total_revenue = year_data['Revenue'].sum()
                            if total_revenue > 0:
                                year_averages[year] = (total_profit / total_revenue) * 100
                            else:
                                year_averages[year] = year_metrics[metric].mean()
                        else:
                            # Simple average for other ratios and percentages
                            year_averages[year] = year_metrics[metric].mean()
                    
                    # Calculate median for each year
                    year_medians[year] = year_metrics[metric].median()
                
                # Calculate year-over-year changes
                latest_year = max(available_years)
                previous_year = max([y for y in available_years if y < latest_year])
                
                latest_avg = year_averages[latest_year]
                previous_avg = year_averages[previous_year]
                latest_median = year_medians[latest_year]
                previous_median = year_medians[previous_year]
                
                # Calculate YoY change for average
                if display_metric == 'Profit margin %':
                    # For profit margin, show percentage difference
                    avg_yoy_change = latest_avg - previous_avg
                    avg_yoy_delta = f"{avg_yoy_change:+.2f}%"
                else:
                    # Percentage change for other metrics
                    if previous_avg != 0:
                        avg_yoy_change = ((latest_avg - previous_avg) / previous_avg) * 100
                        avg_yoy_delta = f"{avg_yoy_change:+.2f}%"
                    else:
                        avg_yoy_delta = "N/A"
                
                # Calculate YoY change for median
                if display_metric == 'Profit margin %':
                    # For profit margin, show percentage difference
                    median_yoy_change = latest_median - previous_median
                    median_yoy_delta = f"{median_yoy_change:+.2f}%"
                else:
                    # Percentage change for other metrics
                    if previous_median != 0:
                        median_yoy_change = ((latest_median - previous_median) / previous_median) * 100
                        median_yoy_delta = f"{median_yoy_change:+.2f}%"
                    else:
                        median_yoy_delta = "N/A"
                
                with col1:
                    st.metric(
                        f"Overall {display_metric} Avg YoY",
                        avg_yoy_delta,
                        f"All filtered companies: {previous_year}→{latest_year}"
                    )
                
                with col2:
                    st.metric(
                        f"Overall {display_metric} Median YoY",
                        median_yoy_delta,
                        f"All filtered companies: {previous_year}→{latest_year}"
                    )
                    
            elif year_selection == 'Average':
                # Weighted average across all years
                col1, col2, col3 = st.columns(3)
                
                # Add Top X Companies metric
                with col3:
                    st.metric(
                        f"Top {num_companies} Avg",
                        top_avg_display,
                        top_companies_data_label
                    )
                
                if metric in ['Revenue', 'Cost', 'Profit']:
                    # Employee-weighted average
                    weights = df['Employees']
                    total_weight = weights.sum()
                    if total_weight > 0:
                        overall_avg = (df[metric] * weights).sum() / total_weight
                    else:
                        overall_avg = df[metric].mean()
                else:
                    # Weighted average for profit margin (total profit / total revenue)
                    if metric == 'Profit Margin (%)':
                        total_profit = df['Profit'].sum()
                        total_revenue = df['Revenue'].sum()
                        if total_revenue > 0:
                            overall_avg = (total_profit / total_revenue) * 100
                        else:
                            overall_avg = metrics[metric].mean()
                    else:
                        # Simple average for other ratios
                        overall_avg = metrics[metric].mean()
                
                # Calculate median across all data
                if metric == 'Profit Margin (%)':
                    overall_median = metrics[metric].median()
                else:
                    overall_median = metrics[metric].median()
                
                # Format values for display
                if display_metric == 'Profit margin %':
                    avg_display = f"{overall_avg:,.2f}%"
                    median_display = f"{overall_median:,.2f}%"
                elif display_metric in ['Profit total', 'Revenue total', 'Cost total', 'Profit/employee', 'Revenue/employee', 'Cost/employee']:
                    avg_display = f"{overall_avg/1000000:,.2f} MNOK"
                    median_display = f"{overall_median/1000000:,.2f} MNOK"
                else:
                    avg_display = f"{overall_avg:,.2f}"
                    median_display = f"{overall_median:,.2f}"
                
                with col1:
                    st.metric(
                        f"Overall {display_metric} Average",
                        avg_display,
                        f"All filtered companies: {min(available_years)}-{max(available_years)}"
                    )
                
                with col2:
                    st.metric(
                        f"Overall {display_metric} Median",
                        median_display,
                        f"All filtered companies (middle value)"
                    )
                    
            else:
                # Single year analysis
                col1, col2, col3 = st.columns(3)
                
                # Add Top X Companies metric
                with col3:
                    st.metric(
                        f"Top {num_companies} Avg",
                        top_avg_display,
                        top_companies_data_label
                    )
                
                selected_year = int(year_selection)
                year_data = df[df['Revenue year'] == selected_year]
                year_metrics = metrics[df['Revenue year'] == selected_year]
                
                if metric in ['Revenue', 'Cost', 'Profit']:
                    # Employee-weighted average
                    weights = year_data['Employees']
                    total_weight = weights.sum()
                    if total_weight > 0:
                        year_avg = (year_data[metric] * weights).sum() / total_weight
                    else:
                        year_avg = year_data[metric].mean()
                else:
                    # Weighted average for profit margin (total profit / total revenue)
                    if metric == 'Profit Margin (%)':
                        total_profit = year_data['Profit'].sum()
                        total_revenue = year_data['Revenue'].sum()
                        if total_revenue > 0:
                            year_avg = (total_profit / total_revenue) * 100
                        else:
                            year_avg = year_metrics[metric].mean()
                    else:
                        # Simple average for other ratios
                        year_avg = year_metrics[metric].mean()
                
                year_median = year_metrics[metric].median()
                
                # Format values for display
                if display_metric == 'Profit margin %':
                    avg_display = f"{year_avg:,.2f}%"
                    median_display = f"{year_median:,.2f}%"
                elif display_metric in ['Profit total', 'Revenue total', 'Cost total', 'Profit/employee', 'Revenue/employee', 'Cost/employee']:
                    avg_display = f"{year_avg/1000000:,.2f} MNOK"
                    median_display = f"{year_median/1000000:,.2f} MNOK"
                else:
                    avg_display = f"{year_avg:,.2f}"
                    median_display = f"{year_median:,.2f}"
                
                with col1:
                    st.metric(
                        f"Overall {display_metric} Average",
                        avg_display,
                        f"All filtered companies: {selected_year}"
                    )
                
                with col2:
                    st.metric(
                        f"Overall {display_metric} Median",
                        median_display,
                        f"All filtered companies: {selected_year}"
                    )