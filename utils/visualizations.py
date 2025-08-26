# visualizations.py

import plotly.graph_objects as go
import streamlit as st
import pandas as pd

def create_visualization(metrics, df):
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
   col1, col2 = st.columns(2)
   
   with col1:
       display_metric = st.selectbox('Select Metric:', metric_options)
   
   with col2:
       # Year selector with 2024 first
       available_years = sorted(df['Revenue year'].unique().tolist(), reverse=True)  # Descending order
       if len(available_years) > 1:
           year_options = [str(year) for year in available_years] + ['Average', 'Combined']
           year_selection = st.radio('Select Year View:', year_options, horizontal=True)
       else:
           year_selection = str(available_years[0])
   
   # Get actual metric name for data operations
   metric = metric_display_to_data[display_metric]
   
   # Company limit slider with min=1 and dynamic max
   total_companies = df['Company'].nunique()
   num_companies = st.slider('Number of companies to display:', min_value=1, max_value=total_companies, value=min(10, total_companies))

   # Calculate weighted averages for each company
   def calculate_weighted_average(company_data, metric):
       """Calculate weighted average based on metric type"""
       if metric in ['Profit Margin (%)', 'Profit margin %']:
           # For ratios: calculate total profit / total revenue
           total_profit = company_data['Profit'].sum()
           total_revenue = company_data['Revenue'].sum()
           if total_revenue > 0:
               return (total_profit / total_revenue) * 100
           return 0
       elif metric.endswith('/Employee (NOK)') or metric.endswith('/employee'):
           # For per-employee metrics: total metric / total employees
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
           # For absolute values: simple mean
           return company_data[metric].mean()

   # Filter data based on year selection
   if year_selection == 'Average':
       # Calculate weighted averages and take top N
       company_groups = df.groupby('Company')
       weighted_averages = {}
       
       for company, group in company_groups:
           weighted_averages[company] = calculate_weighted_average(group, metric)
       
       # Sort and take top N
       company_avg_series = pd.Series(weighted_averages)
       top_companies = company_avg_series.nlargest(num_companies)
       
       # Create visualization data
       df_viz = pd.DataFrame({
           'Company': top_companies.index,
           'Value': top_companies.values
       })
       
   elif year_selection == 'Combined':
       # Calculate weighted averages for sorting
       company_groups = df.groupby('Company')
       weighted_averages = {}
       
       for company, group in company_groups:
           weighted_averages[company] = calculate_weighted_average(group, metric)
       
       # Sort and take top N companies
       company_avg_series = pd.Series(weighted_averages)
       top_companies_sorted = company_avg_series.nlargest(num_companies).index.tolist()
       
       # Filter to top companies only
       df_viz = df[df['Company'].isin(top_companies_sorted)].copy()
       metrics_viz = metrics[df['Company'].isin(top_companies_sorted)].copy()
       
       # Create sort mapping to maintain average-based order
       sort_order = {company: i for i, company in enumerate(top_companies_sorted)}
       df_viz['sort_key'] = df_viz['Company'].map(sort_order)
       metrics_viz['sort_key'] = df_viz['sort_key']
       
       # Sort by the average-based order
       df_viz = df_viz.sort_values('sort_key')
       metrics_viz = metrics_viz.sort_values('sort_key')
       
       # Store weighted averages for the selected companies in sorted order
       company_averages = company_avg_series.loc[top_companies_sorted]
       
   else:
       # Single year selection
       selected_year = int(year_selection)
       year_mask = df['Revenue year'] == selected_year
       df_single = df[year_mask].copy()
       metrics_single = metrics[year_mask].copy()
       
       # Sort by metric and take top N
       top_indices = metrics_single[metric].nlargest(num_companies).index
       df_viz = df_single.loc[top_indices]
       metrics_viz = metrics_single.loc[top_indices]

   fig = go.Figure()

   # Create visualization based on year selection
   colors = {'2023': '#28a745', '2024': '#007bff', 'Average': '#6c757d'}  # Green, Blue, Gray
   
   if year_selection == 'Average':
       # Show only weighted averages
       fig.add_trace(go.Bar(
           x=df_viz['Company'],
           y=df_viz['Value'],
           name='Average',
           text=df_viz['Value'].round(2),
           textposition='auto',
           marker_color=colors['Average']
       ))
       
   elif year_selection == 'Combined':
       # Calculate YoY changes for each company
       yoy_changes = {}
       for company in top_companies_sorted:
           company_data = df_viz[df_viz['Company'] == company]
           if len(company_data) >= 2:  # Has both years
               val_2024 = metrics_viz[(df_viz['Company'] == company) & 
                                      (df_viz['Revenue year'] == 2024)][metric].values
               val_2023 = metrics_viz[(df_viz['Company'] == company) & 
                                      (df_viz['Revenue year'] == 2023)][metric].values
               if len(val_2023) > 0 and len(val_2024) > 0:
                   if display_metric == 'Profit margin %':
                       # For profit margin, use absolute difference (percentage points)
                       change = val_2024[0] - val_2023[0]
                       yoy_changes[company] = f"{change:+.1f}pp"
                   else:
                       # For other metrics, use percentage change
                       if val_2023[0] != 0:
                           change = ((val_2024[0] - val_2023[0]) / val_2023[0]) * 100
                           yoy_changes[company] = f"{change:+.1f}%"
       
       # Get unique years in descending order (2024, 2023)
       years = sorted(df_viz['Revenue year'].unique(), reverse=True)
       
       for year in years:
           year_data = df_viz[df_viz['Revenue year'] == year]
           year_metrics = metrics_viz[df_viz['Revenue year'] == year]
           
           fig.add_trace(go.Bar(
               x=year_data['Company'],
               y=year_metrics[metric],
               name=f'{year}',
               text=year_metrics[metric].round(1),
               textposition='auto',
               marker_color=colors.get(str(year), '#6c757d')
           ))
       
       # Add YoY change annotations above 2024 bars
       if 2024 in years:
           year_2024_data = df_viz[df_viz['Revenue year'] == 2024]
           year_2024_metrics = metrics_viz[df_viz['Revenue year'] == 2024]
           
           for i, company in enumerate(year_2024_data['Company']):
               yoy_text = yoy_changes.get(company, '')
               if yoy_text:
                   company_value = year_2024_metrics[year_2024_data['Company'] == company][metric].values[0]
                   fig.add_annotation(
                       x=company,
                       y=company_value,
                       text=yoy_text,
                       showarrow=False,
                       yshift=20,  # Position above the bar
                       font=dict(size=10, color='black'),
                       bgcolor='rgba(255, 255, 255, 0.8)',
                       bordercolor='gray',
                       borderwidth=1
                   )
       
       # Add Average as third bar
       fig.add_trace(go.Bar(
           x=company_averages.index,
           y=company_averages.values,
           name='Average',
           text=company_averages.round(2),
           textposition='auto',
           marker_color=colors['Average']
       ))
   else:
       # Single year: use consistent color
       year_color = colors.get(year_selection, '#007bff')
       fig.add_trace(go.Bar(
           x=df_viz['Company'],
           y=metrics_viz[metric],
           name=display_metric,
           text=metrics_viz[metric].round(2),
           textposition='auto',
           marker_color=year_color
       ))

   # Update layout based on year selection
   if year_selection == 'Average':
       fig.update_layout(
           title=f'Top {num_companies} Companies: {display_metric} (Weighted Average)',
           xaxis_title='Company', 
           yaxis_title=display_metric,
           height=600,
           showlegend=False,
           xaxis_tickangle=45
       )
   elif year_selection == 'Combined':
       fig.update_layout(
           title=f'Top {num_companies} Companies: {display_metric} (Sorted by Weighted Average)',
           xaxis_title='Company', 
           yaxis_title=display_metric,
           height=600,
           showlegend=True,
           xaxis_tickangle=45,
           barmode='group'  # Side-by-side bars
       )
   else:
       fig.update_layout(
           title=f'Top {num_companies} Companies: {display_metric} ({year_selection})',
           xaxis_title='Company', 
           yaxis_title=display_metric,
           height=600,
           showlegend=False,
           xaxis_tickangle=45
       )

   st.plotly_chart(fig, use_container_width=True)

   st.subheader(f'Trend Analysis - {display_metric}')
   col1, col2 = st.columns(2)

   with col1:
       if year_selection == 'Average':
           highest_value = df_viz['Value'].max()
           highest_company = df_viz.loc[df_viz['Value'].idxmax(), 'Company']
           st.metric(
               "Highest (displayed)",
               f"{highest_value:,.2f}",
               f"Company: {highest_company}"
           )
       else:
           highest_value = metrics_viz[metric].max()
           highest_company = df_viz.loc[metrics_viz[metric].idxmax(), 'Company']
           st.metric(
               "Highest (displayed)",
               f"{highest_value:,.2f}",
               f"Company: {highest_company}"
           )

   with col2:
       if year_selection == 'Average':
           st.metric(
               "Average (displayed)", 
               f"{df_viz['Value'].mean():,.2f}",
               f"Companies shown: {len(df_viz)}"
           )
       else:
           st.metric(
               "Average (displayed)", 
               f"{metrics_viz[metric].mean():,.2f}",
               f"Companies shown: {len(df_viz)}"
           )