# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

ARKOUNT is a Streamlit-based data visualization dashboard for analyzing Norwegian architecture industry financial data. It displays company financial metrics through interactive treemaps and provides comprehensive filtering capabilities.

## Running the Application

```bash
# Install dependencies
pip install -r requirements.txt

# Run the Streamlit app
streamlit run main.py
```

The application will be available at `http://localhost:8501`.

## Project Architecture

### Core Structure
- `main.py`: Main Streamlit application entry point
- `utils/`: Utility modules for different visualization and data processing functions
  - `filters.py`: Sidebar filtering functionality (company, region, location, employee size, revenue ranges, profit margin)
  - `treemap.py`: Individual company treemap visualizations
  - `treemap_grouped.py`: Grouped data analysis (by region, location, company size)
  - `visualizations.py`: Bar chart visualizations with trend analysis
  - `description.py`: Static content for the info expander

### Data Structure
- `data/`: Contains CSV datasets
  - Expected CSV format: Company, Location, Region, Revenue, Result, Cost, Revenue year, Employees
  - Main application looks for `data/dataset.csv` but sample data is in `dataset_2023.csv`
  - Revenue/Cost values are in Norwegian format (spaces as thousands separators, commas as decimal separators)

### Data Processing Flow
1. `load_data()` in main.py handles CSV parsing with Norwegian number formatting
2. Numeric columns (Employees, Revenue, Cost) are cleaned and converted to float
3. Profit is calculated as Revenue - Cost
4. Data is filtered through `apply_filters()` from filters.py
5. Metrics are calculated and displayed through various visualization modules

## Key Technical Details

### Data Handling
- Norwegian number formatting is handled with space/comma cleanup
- Revenue and cost values are displayed in MNOK (millions of NOK)
- Missing/invalid numeric values are converted to 0
- Profit margins are calculated as (Profit/Revenue) * 100

### Visualization Types
- **Individual treemaps**: Company-level analysis with revenue, cost, profit metrics
- **Grouped treemaps**: Analysis by region, location, or company size categories
- **Bar charts**: Traditional bar chart analysis with trend metrics
- **Tabular data**: Formatted financial metrics table with CSV download capability

### Filter System
- Multi-select company filtering
- Region and location hierarchical filtering (location options change based on region)
- Employee size ranges: 5-10, 11-25, 26-50, 51-100, 101+
- Revenue ranges: 1-5M, 10-25M, 25-50M, 50-100M, 100M+
- Profit margin slider: -100% to 100%

### UI Components
- Two-tab layout: "Individual Data" and "Grouped Data"
- Info expander with app description and usage instructions
- Sidebar with comprehensive filtering options and summary statistics
- Interactive Plotly treemaps with custom hover templates

## Dependencies
- streamlit>=1.30.0: Web app framework
- pandas>=2.0.0: Data manipulation
- numpy>=1.24.0: Numerical computations
- plotly>=5.15.0: Interactive visualizations
- openpyxl>=3.1.2: Excel file support

## Development Notes
- The application expects a single CSV file at `data/dataset.csv`
- All monetary values should be in Norwegian format in the source data
- Company size categorization is hardcoded in `treemap_grouped.py:315-332`
- Custom CSS styling is applied inline for the info expander
- Error handling is implemented for data loading failures