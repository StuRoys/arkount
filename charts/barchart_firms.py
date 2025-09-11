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
  col1, col2, col3 = st.columns(3)
  
  with col1:
      display_metric = st.selectbox('Metric:', metric_options)
  
  with col2:
      # Year selector with 2024 first
      available_years = sorted(df['Revenue year'].unique().tolist(), reverse=True)  # Descending order
      if len(available_years) > 1:
          year_options = [str(year) for year in available_years] + ['Average', 'Combined']
          year_selection = st.selectbox('Period:', year_options,)
      else:
          year_selection = str(available_years[0])
  
  # Get actual metric name for data operations
  metric = metric_display_to_data[display_metric]
  
  # Calculate overall metrics for ALL companies, not just displayed ones
  available_years = sorted(df['Revenue year'].unique().tolist())

  with col3:
            # Dynamic company count based on selected period
            if year_selection in ['Average', 'Combined']:
                # For Average/Combined: all companies across all years
                period_companies = df['Company'].nunique()
            else:
                # For single year: companies in that specific year
                selected_year = int(year_selection)
                period_companies = df[df['Revenue year'] == selected_year]['Company'].nunique()
            
            # Company limit slider with period-specific max
            if period_companies == 1:
                # If only 1 company, show a disabled text instead of slider
                st.text(f'Chart count: 1 (only 1 company available)')
                num_companies = 1
            else:
                num_companies = st.slider(f'Chart count:', 
                                        min_value=1, 
                                        max_value=period_companies, 
                                        value=min(100, period_companies))
  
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
  colors = {'2023': '#e74c3c', '2024': '#3498db', 'Average': '#9b59b6'}  # Modern red, blue, purple
  
  # Import plotly express for color scales
  import plotly.express as px
  
  # Import centralized styling functions
  from utils.chartstyles import (get_profit_margin_color, get_profit_total_color, get_profit_employee_color, 
                                 get_smooth_profit_margin_color, get_smooth_revenue_employee_color, 
                                 get_smooth_revenue_total_color, get_smooth_cost_employee_color, 
                                 get_smooth_cost_total_color, get_smooth_employees_color)
  
  if year_selection == 'Average':
      # Create hover data for Average view using weighted averages
      avg_hover_data = []
      for company in df_viz['Company']:
          company_data = df[df['Company'] == company]
          if len(company_data) > 0:
              # Calculate weighted averages for this company
              weights = company_data['Employees']
              total_weight = weights.sum()
              
              if total_weight > 0:
                  avg_revenue = (company_data['Revenue'] * weights).sum() / total_weight
                  avg_cost = (company_data['Cost'] * weights).sum() / total_weight
                  avg_profit = avg_revenue - avg_cost
                  avg_profit_margin = (avg_profit / avg_revenue * 100) if avg_revenue != 0 else 0
                  avg_employees = weights.mean()  # Average employee count
                  avg_rev_per_emp = avg_revenue / avg_employees if avg_employees != 0 else 0
                  avg_profit_per_emp = avg_profit / avg_employees if avg_employees != 0 else 0
                  avg_cost_per_emp = avg_cost / avg_employees if avg_employees != 0 else 0
              else:
                  # Fallback to simple averages if no employee data
                  avg_revenue = company_data['Revenue'].mean()
                  avg_cost = company_data['Cost'].mean() 
                  avg_profit = company_data['Profit'].mean()
                  # Weighted average for profit margin (even in fallback)
                  total_profit = company_data['Profit'].sum()
                  total_revenue = company_data['Revenue'].sum()
                  avg_profit_margin = (total_profit / total_revenue * 100) if total_revenue != 0 else 0
                  avg_employees = company_data['Employees'].mean()
                  avg_rev_per_emp = avg_revenue / avg_employees if avg_employees != 0 else 0
                  avg_profit_per_emp = avg_profit / avg_employees if avg_employees != 0 else 0
                  avg_cost_per_emp = avg_cost / avg_employees if avg_employees != 0 else 0
              
              avg_hover_data.append([
                  avg_revenue / 1000000,  # Revenue in MNOK
                  avg_cost / 1000000,  # Cost in MNOK
                  avg_profit / 1000000,  # Profit in MNOK
                  avg_profit_margin,  # Profit Margin
                  avg_employees,  # Employees
                  avg_rev_per_emp / 1000000,  # Revenue/Employee in MNOK
                  avg_profit_per_emp / 1000000,  # Profit/Employee in MNOK
                  avg_cost_per_emp / 1000000  # Cost/Employee in MNOK
              ])
      
      # Format text for Average view
      if display_metric == 'Profit margin %':
          avg_text = [f"{v:.1f}%" for v in df_viz['Value']]
      elif display_metric in ['Profit total', 'Revenue total', 'Cost total']:
          avg_text = [f"{v/1000000:.1f} MNOK" for v in df_viz['Value']]
      elif display_metric in ['Profit/employee', 'Revenue/employee', 'Cost/employee']:
          avg_text = [f"{v/1000000:.2f} MNOK" for v in df_viz['Value']]
      elif display_metric == 'Employees':
          avg_text = [f"{v:.0f}" for v in df_viz['Value']]  # No decimals for employee count
      else:
          avg_text = [f"{v:.1f}" for v in df_viz['Value']]
      
      # Determine unit based on metric type
      if display_metric == 'Profit margin %':
          unit = '%'
      elif display_metric in ['Profit total', 'Revenue total', 'Cost total', 'Profit/employee', 'Revenue/employee', 'Cost/employee']:
          unit = ' MNOK'
      else:
          unit = ''
      avg_hover_template = f"""
      <b>%{{x}}</b> (Weighted Average)<br>
      <br>
      Revenue: %{{customdata[0]:,.1f}} MNOK<br>
      Cost: %{{customdata[1]:,.1f}} MNOK<br>
      Profit: %{{customdata[2]:,.1f}} MNOK<br>
      Profit Margin: %{{customdata[3]:.1f}}%<br>
      Employees: %{{customdata[4]:.0f}}<br>
      Revenue/Employee: %{{customdata[5]:,.2f}} MNOK<br>
      Profit/Employee: %{{customdata[6]:,.2f}} MNOK<br>
      Cost/Employee: %{{customdata[7]:,.2f}} MNOK<br>
      <extra></extra>
      """
      
      # Show only weighted averages
      fig.add_trace(go.Bar(
          x=df_viz['Company'],
          y=df_viz['Value'],
          name='Average',
          text=avg_text,
          textposition='outside',
          textfont=dict(size=12, color='black'),
          hovertemplate=avg_hover_template,
          hoverlabel=dict(
              font=dict(size=16),
              bordercolor="white",
              bgcolor="rgba(255,255,255,0.95)",
              align="left"
          ),
          customdata=avg_hover_data,
          marker=dict(
              color=[get_smooth_profit_margin_color(value) for value in df_viz['Value']] if display_metric == 'Profit margin %' else 
                     [get_profit_total_color(value) for value in df_viz['Value']] if display_metric == 'Profit total' else
                     [get_profit_employee_color(value) for value in df_viz['Value']] if display_metric == 'Profit/employee' else
                     [get_smooth_revenue_employee_color(value) for value in df_viz['Value']] if display_metric == 'Revenue/employee' else
                     [get_smooth_revenue_total_color(value) for value in df_viz['Value']] if display_metric == 'Revenue total' else
                     [get_smooth_cost_employee_color(value) for value in df_viz['Value']] if display_metric == 'Cost/employee' else
                     [get_smooth_cost_total_color(value) for value in df_viz['Value']] if display_metric == 'Cost total' else
                     [get_smooth_employees_color(value) for value in df_viz['Value']] if display_metric == 'Employees' else
                     [px.colors.sample_colorscale('Viridis', [0.5])[0] for _ in df_viz['Company']],
              cornerradius=3
          )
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
          
          # Create hover template data for each company
          hover_data = []
          for company in year_data['Company']:
              # Filter by both company AND year to get correct data
              company_year_row = df_viz[(df_viz['Company'] == company) & (df_viz['Revenue year'] == year)]
              company_year_metrics = metrics_viz[(df_viz['Company'] == company) & (df_viz['Revenue year'] == year)]
              if len(company_year_row) > 0:
                  row_idx = company_year_row.index[0]
                  # Get YoY change for this company if it exists
                  yoy_change = yoy_changes.get(company, 'N/A')
                  hover_data.append([
                      yoy_change,  # YoY Change
                      df_viz.loc[row_idx, 'Revenue'] / 1000000,  # Revenue in MNOK
                      df_viz.loc[row_idx, 'Cost'] / 1000000,  # Cost in MNOK
                      df_viz.loc[row_idx, 'Profit'] / 1000000,  # Profit in MNOK
                      company_year_metrics['Profit Margin (%)'].iloc[0],  # Profit Margin
                      df_viz.loc[row_idx, 'Employees'],  # Employees
                      company_year_metrics['Revenue/Employee (NOK)'].iloc[0] / 1000000,  # Revenue/Employee in MNOK
                      company_year_metrics['Profit/Employee (NOK)'].iloc[0] / 1000000,  # Profit/Employee in MNOK
                      company_year_metrics['Cost/Employee (NOK)'].iloc[0] / 1000000  # Cost/Employee in MNOK
                  ])
          
          # Format text for year bars - values above bars
          if display_metric == 'Profit margin %':
              year_text = [f"{v:.1f}%" for v in year_metrics[metric]]
          elif display_metric in ['Profit total', 'Revenue total', 'Cost total']:
              year_text = [f"{v/1000000:.1f}M" for v in year_metrics[metric]]
          elif display_metric in ['Profit/employee', 'Revenue/employee', 'Cost/employee']:
              year_text = [f"{v/1000000:.1f}M" for v in year_metrics[metric]]
          elif display_metric == 'Employees':
              year_text = [f"{v:.0f}" for v in year_metrics[metric]]  # No decimals for employee count
          else:
              year_text = [f"{v:.1f}" for v in year_metrics[metric]]
          
          # Create hover template
          # Determine unit based on metric type
          if display_metric == 'Profit margin %':
              unit = '%'
          elif display_metric in ['Profit total', 'Revenue total', 'Cost total', 'Profit/employee', 'Revenue/employee', 'Cost/employee']:
              unit = ' MNOK'
          else:
              unit = ''
          
          hover_template = f"""
          <b>%{{x}}</b><br>
          Year: %{{fullData.name}}<br>
          <br>
          {display_metric}: %{{y:.1f}}{unit}<br>
          YoY Change: %{{customdata[0]}}<br>
          <br>
          Revenue: %{{customdata[1]:,.0f}} NOK<br>
          Cost: %{{customdata[2]:,.0f}} NOK<br>
          Profit: %{{customdata[3]:,.0f}} NOK<br>
          Profit Margin: %{{customdata[4]:.1f}}%<br>
          Employees: %{{customdata[5]:.0f}}<br>
          Revenue/Employee: %{{customdata[6]:,.0f}} NOK<br>
          Profit/Employee: %{{customdata[7]:,.0f}} NOK<br>
          Cost/Employee: %{{customdata[8]:,.0f}} NOK<br>
          <extra></extra>
          """
          
          fig.add_trace(go.Bar(
              x=year_data['Company'],
              y=year_metrics[metric],
              name=f'{year}',
              text=year_text,
              textposition='outside',  # Values above bars
              textfont=dict(size=12, color='black'),
              hovertemplate=hover_template,
              hoverlabel=dict(
                  font=dict(size=16),
                  bordercolor="white",
                  bgcolor="rgba(255,255,255,0.95)",
                  align="left"
              ),
              customdata=hover_data,
              marker=dict(
                  color=[get_smooth_profit_margin_color(value) for value in year_metrics[metric]] if display_metric == 'Profit margin %' else 
                         [get_profit_total_color(value) for value in year_metrics[metric]] if display_metric == 'Profit total' else
                         [get_profit_employee_color(value) for value in year_metrics[metric]] if display_metric == 'Profit/employee' else
                         [get_smooth_revenue_employee_color(value) for value in year_metrics[metric]] if display_metric == 'Revenue/employee' else
                         [get_smooth_revenue_total_color(value) for value in year_metrics[metric]] if display_metric == 'Revenue total' else
                         [get_smooth_cost_employee_color(value) for value in year_metrics[metric]] if display_metric == 'Cost/employee' else
                         [get_smooth_cost_total_color(value) for value in year_metrics[metric]] if display_metric == 'Cost total' else
                         [get_smooth_employees_color(value) for value in year_metrics[metric]] if display_metric == 'Employees' else
                         colors.get(str(year), '#6c757d'),
                  cornerradius=3
              )
          ))
      
      # Add Average as third bar
      # Create hover data for average bars using weighted averages
      avg_hover_data = []
      for company in company_averages.index:
          company_data = df[df['Company'] == company]
          if len(company_data) > 0:
              # Calculate weighted averages for this company
              weights = company_data['Employees']
              total_weight = weights.sum()
              
              if total_weight > 0:
                  avg_revenue = (company_data['Revenue'] * weights).sum() / total_weight
                  avg_cost = (company_data['Cost'] * weights).sum() / total_weight
                  avg_profit = avg_revenue - avg_cost
                  avg_profit_margin = (avg_profit / avg_revenue * 100) if avg_revenue != 0 else 0
                  avg_employees = weights.mean()  # Average employee count
                  avg_rev_per_emp = avg_revenue / avg_employees if avg_employees != 0 else 0
                  avg_profit_per_emp = avg_profit / avg_employees if avg_employees != 0 else 0
                  avg_cost_per_emp = avg_cost / avg_employees if avg_employees != 0 else 0
              else:
                  # Fallback to simple averages if no employee data
                  avg_revenue = company_data['Revenue'].mean()
                  avg_cost = company_data['Cost'].mean() 
                  avg_profit = company_data['Profit'].mean()
                  # Weighted average for profit margin (even in fallback)
                  total_profit = company_data['Profit'].sum()
                  total_revenue = company_data['Revenue'].sum()
                  avg_profit_margin = (total_profit / total_revenue * 100) if total_revenue != 0 else 0
                  avg_employees = company_data['Employees'].mean()
                  avg_rev_per_emp = avg_revenue / avg_employees if avg_employees != 0 else 0
                  avg_profit_per_emp = avg_profit / avg_employees if avg_employees != 0 else 0
                  avg_cost_per_emp = avg_cost / avg_employees if avg_employees != 0 else 0
              
              avg_hover_data.append([
                  avg_revenue / 1000000,  # Revenue in MNOK
                  avg_cost / 1000000,  # Cost in MNOK
                  avg_profit / 1000000,  # Profit in MNOK
                  avg_profit_margin,  # Profit Margin
                  avg_employees,  # Employees
                  avg_rev_per_emp / 1000000,  # Revenue/Employee in MNOK
                  avg_profit_per_emp / 1000000,  # Profit/Employee in MNOK
                  avg_cost_per_emp / 1000000  # Cost/Employee in MNOK
              ])
      
      # Format text for Average bars - values above bars
      if display_metric == 'Profit margin %':
          avg_text = [f"{v:.1f}%" for v in company_averages.values]
      elif display_metric in ['Profit total', 'Revenue total', 'Cost total']:
          avg_text = [f"{v/1000000:.1f}M" for v in company_averages.values]
      elif display_metric in ['Profit/employee', 'Revenue/employee', 'Cost/employee']:
          avg_text = [f"{v/1000000:.1f}M" for v in company_averages.values]
      elif display_metric == 'Employees':
          avg_text = [f"{v:.0f}" for v in company_averages.values]  # No decimals for employee count
      else:
          avg_text = [f"{v:.1f}" for v in company_averages.values]
      
      # Determine unit based on metric type
      if display_metric == 'Profit margin %':
          unit = '%'
      elif display_metric in ['Profit total', 'Revenue total', 'Cost total', 'Profit/employee', 'Revenue/employee', 'Cost/employee']:
          unit = ' MNOK'
      else:
          unit = ''
      avg_hover_template = f"""
      <b>%{{x}}</b> (Average)<br>
      <br>
      Revenue: %{{customdata[0]:,.1f}} MNOK<br>
      Cost: %{{customdata[1]:,.1f}} MNOK<br>
      Profit: %{{customdata[2]:,.1f}} MNOK<br>
      Profit Margin: %{{customdata[3]:.1f}}%<br>
      Employees: %{{customdata[4]:.0f}}<br>
      Revenue/Employee: %{{customdata[5]:,.2f}} MNOK<br>
      Profit/Employee: %{{customdata[6]:,.2f}} MNOK<br>
      Cost/Employee: %{{customdata[7]:,.2f}} MNOK<br>
      <extra></extra>
      """
      
      fig.add_trace(go.Bar(
          x=company_averages.index,
          y=company_averages.values,
          name='Average',
          text=avg_text,
          textposition='outside',  # Values above bars
          textfont=dict(size=12, color='black'),
          hovertemplate=avg_hover_template,
          hoverlabel=dict(
              font=dict(size=16),
              bordercolor="white",
              bgcolor="rgba(255,255,255,0.95)",
              align="left"
          ),
          customdata=avg_hover_data,
          marker=dict(
              color=[get_smooth_profit_margin_color(value) for value in company_averages.values] if display_metric == 'Profit margin %' else 
                     [get_profit_total_color(value) for value in company_averages.values] if display_metric == 'Profit total' else
                     [get_profit_employee_color(value) for value in company_averages.values] if display_metric == 'Profit/employee' else
                     [get_smooth_revenue_employee_color(value) for value in company_averages.values] if display_metric == 'Revenue/employee' else
                     [get_smooth_revenue_total_color(value) for value in company_averages.values] if display_metric == 'Revenue total' else
                     [get_smooth_cost_employee_color(value) for value in company_averages.values] if display_metric == 'Cost/employee' else
                     [get_smooth_cost_total_color(value) for value in company_averages.values] if display_metric == 'Cost total' else
                     [get_smooth_employees_color(value) for value in company_averages.values] if display_metric == 'Employees' else
                     colors['Average'],
              cornerradius=3
          )
      ))
  else:
      # Single year: create hover data
      single_hover_data = []
      for company in df_viz['Company']:
          company_row = df_viz[df_viz['Company'] == company]
          company_metrics = metrics_viz[df_viz['Company'] == company]
          if len(company_row) > 0:
              row_idx = company_row.index[0]
              single_hover_data.append([
                  df_viz.loc[row_idx, 'Revenue'] / 1000000,  # Revenue in MNOK
                  df_viz.loc[row_idx, 'Cost'] / 1000000,  # Cost in MNOK
                  df_viz.loc[row_idx, 'Profit'] / 1000000,  # Profit in MNOK
                  company_metrics['Profit Margin (%)'].iloc[0],  # Profit Margin
                  df_viz.loc[row_idx, 'Employees'],  # Employees
                  company_metrics['Revenue/Employee (NOK)'].iloc[0] / 1000000,  # Revenue/Employee in MNOK
                  company_metrics['Profit/Employee (NOK)'].iloc[0] / 1000000,  # Profit/Employee in MNOK
                  company_metrics['Cost/Employee (NOK)'].iloc[0] / 1000000  # Cost/Employee in MNOK
              ])
      
      # Format text for single year view
      if display_metric == 'Profit margin %':
          single_text = [f"{v:.1f}%" for v in metrics_viz[metric]]
      elif display_metric in ['Profit total', 'Revenue total', 'Cost total']:
          single_text = [f"{v/1000000:.1f} MNOK" for v in metrics_viz[metric]]
      elif display_metric in ['Profit/employee', 'Revenue/employee', 'Cost/employee']:
          single_text = [f"{v/1000000:.2f} MNOK" for v in metrics_viz[metric]]
      elif display_metric == 'Employees':
          single_text = [f"{v:.0f}" for v in metrics_viz[metric]]  # No decimals for employee count
      else:
          single_text = [f"{v:.1f}" for v in metrics_viz[metric]]
      
      # Determine unit based on metric type
      if display_metric == 'Profit margin %':
          unit = '%'
      elif display_metric in ['Profit total', 'Revenue total', 'Cost total', 'Profit/employee', 'Revenue/employee', 'Cost/employee']:
          unit = ' MNOK'
      else:
          unit = ''
      single_hover_template = f"""
      <b>%{{x}}</b> ({year_selection})<br>
      <br>
      Revenue: %{{customdata[0]:,.1f}} MNOK<br>
      Cost: %{{customdata[1]:,.1f}} MNOK<br>
      Profit: %{{customdata[2]:,.1f}} MNOK<br>
      Profit Margin: %{{customdata[3]:.1f}}%<br>
      Employees: %{{customdata[4]:.0f}}<br>
      Revenue/Employee: %{{customdata[5]:,.2f}} MNOK<br>
      Profit/Employee: %{{customdata[6]:,.2f}} MNOK<br>
      Cost/Employee: %{{customdata[7]:,.2f}} MNOK<br>
      <extra></extra>
      """
      
      # Single year: use smooth colors for all metrics
      if display_metric == 'Profit margin %':
          bar_colors = [get_smooth_profit_margin_color(value) for value in metrics_viz[metric]]
      elif display_metric == 'Profit total':
          bar_colors = [get_profit_total_color(value) for value in metrics_viz[metric]]
      elif display_metric == 'Profit/employee':
          bar_colors = [get_profit_employee_color(value) for value in metrics_viz[metric]]
      elif display_metric == 'Revenue/employee':
          bar_colors = [get_smooth_revenue_employee_color(value) for value in metrics_viz[metric]]
      elif display_metric == 'Revenue total':
          bar_colors = [get_smooth_revenue_total_color(value) for value in metrics_viz[metric]]
      elif display_metric == 'Cost/employee':
          bar_colors = [get_smooth_cost_employee_color(value) for value in metrics_viz[metric]]
      elif display_metric == 'Cost total':
          bar_colors = [get_smooth_cost_total_color(value) for value in metrics_viz[metric]]
      elif display_metric == 'Employees':
          bar_colors = [get_smooth_employees_color(value) for value in metrics_viz[metric]]
      else:
          # Fallback to Turbo color scale for unknown metrics
          turbo_colors = px.colors.sequential.Turbo
          num_companies = len(df_viz['Company'])
          if num_companies == 1:
              bar_colors = [turbo_colors[len(turbo_colors)//2]]
          else:
              color_indices = [int(i * (len(turbo_colors)-1) / (num_companies-1)) for i in range(num_companies)]
              bar_colors = [turbo_colors[i] for i in color_indices]
      
      fig.add_trace(go.Bar(
          x=df_viz['Company'],
          y=metrics_viz[metric],
          name=display_metric,
          text=single_text,
          textposition='outside',
          textfont=dict(size=12, color='black'),
          hovertemplate=single_hover_template,
          hoverlabel=dict(
              font=dict(size=16),
              bordercolor="white",
              bgcolor="rgba(255,255,255,0.95)",
              align="left"
          ),
          customdata=single_hover_data,
          marker=dict(
              color=bar_colors,
              cornerradius=3
          )
      ))

  # Update layout based on year selection
  if year_selection == 'Average':
      fig.update_layout(
          title=dict(
              text=f'Top {num_companies} Companies: {display_metric} (Weighted Average)',
              font=dict(size=18, color='#2c3e50')
          ),
          xaxis_title=dict(
              text='',
              font=dict(size=14, color='#34495e')
          ), 
          yaxis_title=dict(
              text=display_metric,
              font=dict(size=14, color='#34495e')
          ),
          height=600,
          showlegend=False,
          xaxis_tickangle=45,
          xaxis=dict(
              tickfont=dict(size=14, color='#34495e')
          ),
          yaxis=dict(
              tickfont=dict(size=14, color='#34495e'),
              gridcolor='rgba(128,128,128,0.2)'
          ),
          plot_bgcolor='rgba(0,0,0,0)',
          paper_bgcolor='rgba(0,0,0,0)'
      )
  elif year_selection == 'Combined':
      fig.update_layout(
          title=dict(
              text=f'Top {num_companies} Companies: {display_metric} (Sorted by Weighted Average)',
              font=dict(size=18, color='#2c3e50')
          ),
          xaxis_title=dict(
              text='',
              font=dict(size=14, color='#34495e')
          ), 
          yaxis_title=dict(
              text=display_metric,
              font=dict(size=14, color='#34495e')
          ),
          height=600,
          showlegend=False,  # Hide legend since labels are now inside bars
          xaxis_tickangle=45,
          barmode='group',  # Side-by-side bars
          bargap=0.15,  # Space between different x-axis categories
          bargroupgap=0.1,  # Space between bars within same category (between years)
          xaxis=dict(
              tickfont=dict(size=14, color='#34495e')
          ),
          yaxis=dict(
              tickfont=dict(size=14, color='#34495e'),
              gridcolor='rgba(128,128,128,0.2)'
          ),
          plot_bgcolor='rgba(0,0,0,0)',
          paper_bgcolor='rgba(0,0,0,0)',
          legend=dict(
              font=dict(size=12, color='#34495e')
          )
      )
  else:
      fig.update_layout(
          title=dict(
              text=f'Top {num_companies} Companies: {display_metric} ({year_selection})',
              font=dict(size=18, color='#2c3e50')
          ),
          xaxis_title=dict(
              text='',
              font=dict(size=14, color='#34495e')
          ), 
          yaxis_title=dict(
              text=display_metric,
              font=dict(size=14, color='#34495e')
          ),
          height=600,
          showlegend=False,
          xaxis_tickangle=45,
          xaxis=dict(
              tickfont=dict(size=14, color='#34495e')
          ),
          yaxis=dict(
              tickfont=dict(size=14, color='#34495e'),
              gridcolor='rgba(128,128,128,0.2)'
          ),
          plot_bgcolor='rgba(0,0,0,0)',
          paper_bgcolor='rgba(0,0,0,0)'
      )

  st.plotly_chart(fig, use_container_width=True)

  with st.container(border=True):
          # Calculate "Top X Companies" average for displayed data
          if year_selection == 'Average':
              if metric == 'Profit Margin (%)':
                  # For profit margin: use weighted calculation like other views
                  # Get the actual companies from df_viz and calculate from original data
                  top_companies_data = df[df['Company'].isin(df_viz['Company'])]
                  total_profit = top_companies_data['Profit'].sum()
                  total_revenue = top_companies_data['Revenue'].sum()
                  if total_revenue > 0:
                      top_companies_avg = (total_profit / total_revenue) * 100
                  else:
                      top_companies_avg = 0
              else:
                  # For other metrics, use the calculated weighted averages
                  top_companies_avg = df_viz['Value'].mean()
              top_companies_data_label = f"Top {num_companies} Companies (Weighted Average)"
          elif year_selection == 'Combined':
              # Calculate weighted average for top companies like overall metrics
              if metric == 'Profit Margin (%)':
                  # For profit margin: total profit / total revenue of top companies
                  top_companies_data = df_viz
                  total_profit = top_companies_data['Profit'].sum()
                  total_revenue = top_companies_data['Revenue'].sum()
                  
                  if total_revenue > 0:
                      top_companies_avg = (total_profit / total_revenue) * 100
                  else:
                      top_companies_avg = 0
              else:
                  # For other metrics, use simple mean of company averages
                  top_companies_avg = company_averages.mean()
              top_companies_data_label = f"Top {num_companies} Companies (Weighted Average)"
          else:
              # Single year
              if metric == 'Profit Margin (%)':
                  # For profit margin: use weighted calculation like overall metrics
                  total_profit = df_viz['Profit'].sum()
                  total_revenue = df_viz['Revenue'].sum()
                  if total_revenue > 0:
                      top_companies_avg = (total_profit / total_revenue) * 100
                  else:
                      top_companies_avg = 0
              else:
                  # For other metrics, use simple mean
                  top_companies_avg = metrics_viz[metric].mean()
              top_companies_data_label = f"Top {num_companies} Companies ({year_selection})"
          
          # Format the top companies average for display
          if display_metric == 'Profit margin %':
              top_avg_display = f"{top_companies_avg:,.2f}%"
          elif display_metric in ['Profit total', 'Revenue total', 'Cost total', 'Profit/employee', 'Revenue/employee', 'Cost/employee']:
              top_avg_display = f"{top_companies_avg/1000000:,.2f} MNOK"
          else:
              top_avg_display = f"{top_companies_avg:,.2f}"
          if year_selection == 'Combined' and len(available_years) >= 2:
              # Year-over-year analysis
              col1, col2, col3 = st.columns(3)
              
              # Add Top X Companies metric
              with col3:
                  st.metric(
                      f"{display_metric} Avg",
                      top_avg_display,
                      top_companies_data_label
                  )
              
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