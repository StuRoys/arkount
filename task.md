# ARKOUNT Dashboard Improvements - Task List

## Current Status
- All trend analysis improvements have been successfully merged into main branch
- All UI/UX improvements have been completed and merged into main branch
- Application is functional with comprehensive filtering, navigation, and visualization capabilities
- Both Trend Analysis and UI improvements are working together seamlessly

## Pending Tasks 🚧

### 1. Treemap Negative Value Handling
- [ ] **Fix treemap absolute value handling** - Currently uses absolute values which is incorrect for negative profits
- [ ] Investigate proper handling of negative values in treemap visualizations
- [ ] Ensure negative profits are displayed correctly without using absolute values

### 2. Data Accuracy Issues
- [ ] **Debug profit margin metrics changes** - Investigate why profit margin calculations changed after branch merging
- [ ] **Fix filter summary calculations** - Filter summary is showing wrong values
- [ ] **Fix treemap double counting** - Treemap df is double counting entries, not using nunique properly
- [ ] Compare current vs expected calculations and fix discrepancies

### 3. Chart Styling Issues
- [ ] **Fix px.bar chart labels** - Labels are currently too small (tiny)
- [ ] **Fix px.bar color and styling** - Chart colors and overall styling need improvement
- [ ] **Fix treemap and KPIs in grouped metrics** - Grouped analysis treemaps and KPIs have display issues
- [ ] Ensure consistent styling across all visualizations

### 4. Sidebar UI Refinements
- [ ] **Adjust sidebar element sizes** - Current elements are too large (huge)
- [ ] Make sidebar filters more compact and appropriately sized
- [ ] Improve overall sidebar layout and spacing

### 5. Overview Page Enhancement
- [ ] **Add treemap option to Overview page** - Add radio button toggle between bar charts and treemap view
- [ ] **Handle negative profit values** - Discard negative profit entries with user warning message
- [ ] Implement smooth toggle between visualization types on Overview page

### 6. App Info Repositioning
- [ ] **Move "About this app" button to bottom of sidebar**
- [ ] **Rename button text to "About Arkount"**
- [ ] Ensure proper positioning and styling

## Technical Notes
- Current data structure: CSV with Company, Location, Region, Revenue, Result, Cost, Revenue year, Employees
- Key files: `main.py`, `utils/visualizations.py`, `utils/filters.py`, `utils/treemap.py`, `utils/treemap_grouped.py`
- Streamlit version: >=1.30.0 (supports st.navigation)

## Completed Tasks ✅

### UI/UX Improvements (Completed)
- [x] **Adjust app native view/resolution** - Added comprehensive CSS styling to make elements more compact
- [x] **Fix summary showing 598 companies** - Fixed bug by using `nunique()` instead of `len()` for unique company count
- [x] **Remove "Show data preview" from sidebar** - Removed debug functionality for cleaner sidebar
- [x] **Convert employee range to slider** - Replaced selectbox with range slider (dynamic min/max based on data)
- [x] **Convert revenue range to slider** - Replaced selectbox with range slider in MNOK units
- [x] **Implement st.navigation** - Successfully implemented Streamlit's native navigation system
- [x] **Move treemap views to separate tabs** - Created dedicated navigation pages (Overview, Individual Treemap, Grouped Analysis)
- [x] **Make px.bar charts prettier** - Enhanced Plotly bar chart aesthetics with modern color scheme and styling

### Technical Achievements (Completed)
- [x] Clean merge strategy preserving all features
- [x] Dynamic filter sliders based on actual data ranges
- [x] Professional chart styling and enhanced UX
- [x] Proper navigation structure with dedicated page functions