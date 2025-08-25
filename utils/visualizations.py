# visualizations.py

import plotly.graph_objects as go
import streamlit as st

def create_visualization(metrics, df):
   st.header('Visualization')

   metric_options = {
       'Revenue Analysis': ['Revenue', 'Revenue/Employee (NOK)'],
       'Cost Analysis': ['Cost', 'Cost/Employee (NOK)'],
       'Profit Analysis': ['Profit', 'Profit/Employee (NOK)', 'Profit Margin (%)']
   }

   metric_type = st.radio('Select Analysis Type:', list(metric_options.keys()))
   metric = st.selectbox('Select Metric:', metric_options[metric_type])

   fig = go.Figure()

   fig.add_trace(go.Bar(
       x=df['Company'],
       y=metrics[metric],
       name=metric,
       text=metrics[metric].round(2),
       textposition='auto',
   ))

   fig.update_layout(
       title=f'{metric} by Company',
       xaxis_title='Company', 
       yaxis_title=metric,
       height=600,
       showlegend=False,
       xaxis_tickangle=45
   )

   st.plotly_chart(fig, use_container_width=True)

   st.subheader(f'Trend Analysis - {metric}')
   col1, col2 = st.columns(2)

   with col1:
       st.metric(
           "Highest",
           f"{metrics[metric].max():,.2f}",
           f"Company: {metrics[metric].idxmax()}"
       )

   with col2:
       st.metric(
           "Average", 
           f"{metrics[metric].mean():,.2f}",
           f"Total Companies: {len(metrics)}"
       )