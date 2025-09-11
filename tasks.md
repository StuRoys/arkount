# Arkount Refactoring Tasks

## Phase 1: Code Organization and Structure

### 1. Create utils/chartstyles.py
- [ ] Central location for all color definitions and styling functions
- [ ] `get_profit_margin_color(value)` function with red→yellow→green breakpoints
- [ ] `get_profit_total_color(value)` function with appropriate NOK breakpoints
- [ ] `get_profit_employee_color(value)` function with per-employee NOK breakpoints
- [ ] Color breakpoint definitions and constants
- [ ] Consistent styling functions for hover templates, fonts, etc.

### 2. Move and Rename Chart Files to /charts/ Directory
- [ ] Create `/charts/` directory if it doesn't exist
- [ ] Move `utils/visualizations.py` → `charts/barchart_firms.py`
- [ ] Move `utils/treemap_overview.py` → `charts/treemap_firms.py`
- [ ] Move `utils/treemap_overview_grouped.py` → `charts/treemap_region.py`

### 3. Update Import Statements
- [ ] Update `main.py`: Change `from utils.visualizations import create_visualization` to `from charts.barchart_firms import create_visualization`
- [ ] Update `main.py`: Change `from utils.treemap_overview import create_overview_treemap` to `from charts.treemap_firms import create_overview_treemap`
- [ ] Update `main.py`: Change `from utils.treemap_overview_grouped import create_overview_grouped_treemap` to `from charts.treemap_region import create_overview_grouped_treemap`
- [ ] Search for and update any other files that import these modules

### 4. Test Imports and Functionality
- [ ] Verify all imports work correctly after moving to charts directory
- [ ] Test that bar charts display correctly
- [ ] Test that treemap charts display correctly
- [ ] Ensure no broken functionality after file moves

## Phase 2: Implement Proper Color System

### 5. Integrate chartstyles into Chart Files
- [ ] Import chartstyles functions into `charts/barchart_firms.py`
- [ ] Import chartstyles functions into `charts/treemap_firms.py`
- [ ] Import chartstyles functions into `charts/treemap_region.py`
- [ ] Remove duplicate color functions from individual files

### 6. Extend Breakpoint Colors to All Profit Metrics (Carefully)
- [ ] Test profit margin % colors still work after chartstyles integration
- [ ] Extend bar charts to use profit total colors
- [ ] Test profit total colors work correctly
- [ ] Extend bar charts to use profit/employee colors
- [ ] Test profit/employee colors work correctly
- [ ] Apply colors to Combined view for all profit metrics
- [ ] Test Combined view colors work correctly

### 7. Implement Proper Treemap Colors
- [ ] Research correct way to apply custom colors to Plotly treemaps
- [ ] Implement profit margin % colors in treemaps without breaking functionality
- [ ] Test treemap profit margin colors
- [ ] Extend to profit total colors in treemaps
- [ ] Extend to profit/employee colors in treemaps
- [ ] Test all treemap color implementations

### 8. Final Testing and Validation
- [ ] Test all chart types with all profit metrics
- [ ] Verify red→yellow→green color scheme is consistent across all views
- [ ] Ensure non-profit metrics still use appropriate default colors
- [ ] Test edge cases (negative values, zero values, extreme values)
- [ ] Performance testing with large datasets

## Notes
- **Priority**: Maintain working profit margin % colors throughout all changes
- **Testing**: Test each metric individually before moving to the next
- **Safety**: Commit working states frequently to avoid losing progress
- **Consistency**: Ensure all profit metrics use the same red (losses) → yellow (marginal) → green (profits) color scheme