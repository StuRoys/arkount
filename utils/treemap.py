import plotly.express as px
import streamlit as st

def create_company_treemap(df, metrics):
    """Create a treemap chart showing distribution by selected metric (single year only)"""
    
    st.subheader("Individual Company Treemap")
    
    # Year selector for treemap (single year only)
    available_years = sorted(df['Revenue year'].unique().tolist())
    if len(available_years) > 1:
        selected_year = st.selectbox("Select Year for Treemap:", available_years, key="treemap_year")
        # Filter data to selected year
        df_filtered = df[df['Revenue year'] == selected_year]
        metrics_filtered = metrics[df['Revenue year'] == selected_year]
    else:
        selected_year = available_years[0]
        df_filtered = df
        metrics_filtered = metrics
    
    # Convert NOK values to MNOK
    mnok_metrics = metrics_filtered.copy()
    mnok_columns = ['Revenue', 'Cost', 'Profit', 'Revenue/Employee (NOK)', 
                    'Profit/Employee (NOK)', 'Cost/Employee (NOK)']
    
    for col in mnok_columns:
        mnok_metrics[col] = mnok_metrics[col] / 1_000_000
    
    metric_options = {
        'Revenue': ['Revenue', 'Revenue/Employee (NOK)'],
        'Cost': ['Cost', 'Cost/Employee (NOK)'],
        'Profit': ['Profit', 'Profit/Employee (NOK)', 'Profit Margin (%)']
    }

    metric_type = st.radio('Select Analysis Type:', list(metric_options.keys()), key="treemap_metric_type")
    metric = st.selectbox('Select Metric:', metric_options[metric_type], key="treemap_metric")
    
    # Prepare data for treemap
    treemap_data = mnok_metrics.copy()
    treemap_data['Company'] = df_filtered['Company']
    
    # Handle negative values for treemap visualization
    if metric in ['Profit', 'Profit/Employee (NOK)']:
        negative_count = (treemap_data[metric] < 0).sum()
        if negative_count > 0:
            st.warning(f"⚠️ {negative_count} companies have negative {metric}. These are excluded from the treemap.")
            # Filter out negative values instead of using absolute values
            treemap_data = treemap_data[treemap_data[metric] >= 0]
            display_metric = metric
        else:
            display_metric = metric
    else:
        display_metric = metric
    
    # Calculate percentage of total
    total_value = treemap_data[display_metric].sum()
    treemap_data['percentage'] = (treemap_data[display_metric] / total_value * 100).round(1)
    
    # Single year treemap (simplified)
    path = ['Company']
    title = f'{metric} Distribution by Company ({selected_year})'
    
    fig = px.treemap(
        treemap_data,
        values=display_metric,
        path=path,
        title=title,
        custom_data=['percentage'] + mnok_metrics.columns.tolist()
    )
    
    # Custom hover template with MNOK format
    hover_template = """
    <b>%{label}</b><br>
    Share of Total: %{customdata[0]:.1f}%<br>
    <br>
    Revenue: %{customdata[1]:.1f} MNOK<br>
    Cost: %{customdata[2]:.1f} MNOK<br>
    Profit: %{customdata[3]:.1f} MNOK<br>
    Employees: %{customdata[4]:.0f}<br>
    Profit Margin: %{customdata[5]:.1f}%<br>
    Revenue/Employee: %{customdata[6]:.1f} MNOK<br>
    Profit/Employee: %{customdata[7]:.1f} MNOK<br>
    Cost/Employee: %{customdata[8]:.1f} MNOK
    """
        
    # Adjust text template based on metric type
    text_template = '%{label}<br>%{value:.1f}%' if metric == 'Profit Margin (%)' else '%{label}<br>%{value:.1f} MNOK'
    
    # Configure text display (single year only)
    fig.update_traces(
        hovertemplate=hover_template,
        texttemplate=text_template,
        textposition='middle center',
        marker=dict(
            cornerradius=5,
            pad=dict(t=5, l=5, r=5, b=5)
        )
    )
    
    fig.update_layout(
        height=600,
        margin=dict(l=20, r=20, t=40, b=20)
    )
    
    st.markdown(
        """
        <style>
        .stPlotlyChart {
            width: 100%;
            margin: 0 auto;
        }
        </style>
        """, 
        unsafe_allow_html=True
    )
    st.plotly_chart(fig, use_container_width=True)
    
    if len(treemap_data) > 0:
        col1, col2, col3 = st.columns(3)
        
        # Format value based on metric type
        if metric == 'Profit Margin (%)':
            unit = '%'
            format_value = lambda x: f"{x:.1f}%"
        else:
            unit = 'MNOK'
            format_value = lambda x: f"{x:.1f} MNOK"
        
        with col1:
            st.metric(
                f"Highest {metric}",
                format_value(treemap_data[metric].max()),
                f"{treemap_data.loc[treemap_data[metric].idxmax(), 'Company']}"
            )
        
        with col2:
            st.metric(
                f"Average {metric}",
                format_value(treemap_data[metric].mean()),
                f"Total Companies: {len(treemap_data)}"
            )
        
        with col3:
            st.metric(
                "Best Profit Margin",
                f"{treemap_data['Profit Margin (%)'].max():.1f}%",
                f"{treemap_data.loc[treemap_data['Profit Margin (%)'].idxmax(), 'Company']}"
            )
    else:
        st.warning("No data available for the selected filters")