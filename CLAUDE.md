# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

ARKOUNT is a Streamlit-based data visualization dashboard for analyzing Norwegian architecture industry financial data. It displays company financial metrics through interactive treemaps, bar charts, and tabular views with comprehensive filtering capabilities.

## Running the Application

```bash
# Install dependencies using pip3
pip3 install -r requirements.txt

# Run the Streamlit app
streamlit run main.py
```

The application will be available at `http://localhost:8501`.

## Current Architecture

### Core Structure
- `main.py`: Main Streamlit application entry point with single overview page
- `charts/`: Visualization modules separated by chart type
  - `barchart_firms.py`: Bar chart visualizations with year comparisons and metrics selection
  - `treemap_firms.py`: Individual company treemap visualizations
  - `treemap_region.py`: Regional/grouped treemap analysis
- `utils/`: Core utility modules
  - `filters.py`: Sidebar filtering functionality with summary statistics
  - `chartstyles.py`: Centralized color schemes and styling functions
  - `description.py`: Static content for the info dialog

### Data Architecture
- Data source: `data/dataset_combined.csv` (combined multi-year dataset)
- Expected CSV format: Company, Location, Region, Revenue, Cost, Revenue year, Employees
- Data processing handles Norwegian number formatting (spaces as thousands separators, commas as decimal separators)
- Company-year combinations preserved throughout the analysis pipeline

### Color System Architecture
The application uses a sophisticated profit-based color coding system:
- **Profit Margin Colors**: `get_profit_margin_color()` - percentage-based breakpoints
- **Profit Total Colors**: `get_profit_total_color()` - absolute NOK amount breakpoints  
- **Profit per Employee Colors**: `get_profit_employee_color()` - per-employee NOK breakpoints
- **Year Colors**: Consistent color mapping for multi-year comparisons
- Color scheme: Red (losses) → Yellow (marginal) → Green (profitable)

### Data Processing Pipeline
1. `load_data()` handles CSV parsing with Norwegian number format conversion
2. Revenue/Cost cleaned and converted to float, NaN values replaced with 0
3. Profit calculated as Revenue - Cost
4. Company-year identifiers created for display
5. Filtering applied via `apply_filters()` with real-time summary statistics
6. Metrics calculated preserving company-year combinations

## Key Technical Implementation

### Multi-Year Data Handling
- Each company can have multiple years of data (2023, 2024, etc.)
- Company-year combinations treated as separate entities for analysis
- Year-over-year comparisons available in bar charts
- "Combined" and "Average" views aggregate across years

### Visualization Architecture
- **Bar Charts**: Metric selection, year filtering, top N companies display
- **Individual Treemaps**: Company-level hierarchical visualization
- **Regional Treemaps**: Grouped analysis by region/location/company size
- All charts use consistent profit-based color coding from `chartstyles.py`

### Performance Considerations
- Data filtering optimized to preserve company-year granularity
- Metrics calculations performed on filtered datasets
- Chart rendering uses Plotly for interactive performance

## Current Data Structure
- Primary dataset: `data/dataset_combined.csv`
- Multi-year architecture with company-year as the primary key
- Norwegian financial data formatting with automatic conversion
- Revenue/Cost displayed in actual NOK values (not MNOK as previously documented)

## Dependencies
- streamlit>=1.30.0: Web application framework
- pandas>=2.0.0: Data manipulation and analysis
- numpy>=1.24.0: Numerical computations
- plotly>=5.15.0: Interactive visualizations
- openpyxl>=3.1.2: Excel file support

## Development Notes
- Color functions in `chartstyles.py` must maintain consistent red→yellow→green profit scheme
- When adding new metrics, consider adding corresponding color function if profit-related
- Multi-year data requires careful handling of company-year combinations
- Custom CSS in `main.py` provides compact UI layout optimized for dashboard use