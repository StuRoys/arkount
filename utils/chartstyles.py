# chartstyles.py
"""
Central location for all color definitions and styling functions
"""

def get_profit_margin_color(value):
    """Map a profit margin value to a color using defined breakpoints with direct color assignment"""
    # Direct color assignment - NO YELLOW/ORANGE FOR NEGATIVES!
    
    if value <= -30:
        return '#8B0000'  # Dark red - severe losses
    elif -30 < value <= -20:
        return '#B22222'  # Fire brick red
    elif -20 < value <= -10:
        return '#DC143C'  # Crimson red
    elif -10 < value <= -5:
        return '#FF6B6B'  # Light red
    elif -5 < value <= 0:
        return '#FF9999'  # Very light red - STILL LOSSES!
    elif 0 < value <= 5:
        return '#FFFF99'  # Light yellow - marginal/breakeven
    elif 5 < value <= 10:
        return '#90EE90'  # Light green
    elif 10 < value <= 20:
        return '#32CD32'  # Lime green
    elif 20 < value <= 30:
        return '#228B22'  # Forest green
    else:  # value > 30
        return '#006400'  # Dark green - EXCEPTIONAL!

def get_profit_total_color(value):
    """Map a profit total value to a color using NOK breakpoints"""
    # Breakpoints in NOK (not millions)
    if value <= -50_000_000:  # -50M NOK
        return '#8B0000'  # Dark red - severe losses
    elif -50_000_000 < value <= -20_000_000:  # -20M NOK
        return '#B22222'  # Fire brick red
    elif -20_000_000 < value <= -10_000_000:  # -10M NOK
        return '#DC143C'  # Crimson red
    elif -10_000_000 < value <= -5_000_000:  # -5M NOK
        return '#FF6B6B'  # Light red
    elif -5_000_000 < value <= 0:
        return '#FF9999'  # Very light red - STILL LOSSES!
    elif 0 < value <= 5_000_000:  # 5M NOK
        return '#FFFF99'  # Light yellow - marginal/breakeven
    elif 5_000_000 < value <= 10_000_000:  # 10M NOK
        return '#90EE90'  # Light green
    elif 10_000_000 < value <= 25_000_000:  # 25M NOK
        return '#32CD32'  # Lime green
    elif 25_000_000 < value <= 50_000_000:  # 50M NOK
        return '#228B22'  # Forest green
    else:  # value > 50M NOK
        return '#006400'  # Dark green - EXCEPTIONAL!

def get_profit_employee_color(value):
    """Map a profit per employee value to a color using per-employee NOK breakpoints"""
    # Breakpoints in NOK per employee
    if value <= -500_000:  # -500K NOK per employee
        return '#8B0000'  # Dark red - severe losses
    elif -500_000 < value <= -200_000:  # -200K NOK per employee
        return '#B22222'  # Fire brick red
    elif -200_000 < value <= -100_000:  # -100K NOK per employee
        return '#DC143C'  # Crimson red
    elif -100_000 < value <= -50_000:  # -50K NOK per employee
        return '#FF6B6B'  # Light red
    elif -50_000 < value <= 0:
        return '#FF9999'  # Very light red - STILL LOSSES!
    elif 0 < value <= 50_000:  # 50K NOK per employee
        return '#FFFF99'  # Light yellow - marginal/breakeven
    elif 50_000 < value <= 100_000:  # 100K NOK per employee
        return '#90EE90'  # Light green
    elif 100_000 < value <= 250_000:  # 250K NOK per employee
        return '#32CD32'  # Lime green
    elif 250_000 < value <= 500_000:  # 500K NOK per employee
        return '#228B22'  # Forest green
    else:  # value > 500K NOK per employee
        return '#006400'  # Dark green - EXCEPTIONAL!

# Color breakpoint definitions and constants
PROFIT_MARGIN_BREAKPOINTS = [-30, -20, -10, -5, 0, 5, 10, 20, 30]
PROFIT_TOTAL_BREAKPOINTS = [-50_000_000, -20_000_000, -10_000_000, -5_000_000, 0, 5_000_000, 10_000_000, 25_000_000, 50_000_000]
PROFIT_EMPLOYEE_BREAKPOINTS = [-500_000, -200_000, -100_000, -50_000, 0, 50_000, 100_000, 250_000, 500_000]

# Chart styling constants
YEAR_COLORS = {'2023': '#e74c3c', '2024': '#3498db', 'Average': '#9b59b6'}  # Modern red, blue, purple

def get_year_color(year):
    """Get color for a specific year"""
    return YEAR_COLORS.get(str(year), '#95a5a6')  # Default grey for unknown years