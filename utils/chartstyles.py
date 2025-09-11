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

def interpolate_color(value, color_stops):
    """
    Interpolate between color stops based on value
    color_stops: list of (value, color) tuples
    """
    # Sort color stops by value
    color_stops = sorted(color_stops, key=lambda x: x[0])
    
    # Handle edge cases
    if value <= color_stops[0][0]:
        return color_stops[0][1]
    if value >= color_stops[-1][0]:
        return color_stops[-1][1]
    
    # Find the two color stops to interpolate between
    for i in range(len(color_stops) - 1):
        if color_stops[i][0] <= value <= color_stops[i + 1][0]:
            # Linear interpolation between colors
            v1, c1 = color_stops[i]
            v2, c2 = color_stops[i + 1]
            
            # Calculate interpolation factor (0 to 1)
            factor = (value - v1) / (v2 - v1)
            
            # Convert hex colors to RGB for interpolation
            def hex_to_rgb(hex_color):
                hex_color = hex_color.lstrip('#')
                return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            
            def rgb_to_hex(rgb):
                return '#{:02x}{:02x}{:02x}'.format(int(rgb[0]), int(rgb[1]), int(rgb[2]))
            
            rgb1 = hex_to_rgb(c1)
            rgb2 = hex_to_rgb(c2)
            
            # Interpolate each RGB channel
            interpolated_rgb = (
                rgb1[0] + (rgb2[0] - rgb1[0]) * factor,
                rgb1[1] + (rgb2[1] - rgb1[1]) * factor,
                rgb1[2] + (rgb2[2] - rgb1[2]) * factor
            )
            
            return rgb_to_hex(interpolated_rgb)
    
    return color_stops[0][1]  # Fallback

def get_smooth_profit_margin_color(value, fixed_range=True):
    """
    Get a smooth interpolated color for profit margin values
    If fixed_range=True, uses -30 to +30 range for consistent colors
    """
    if fixed_range:
        # Define color stops matching the existing breakpoint colors
        color_stops = [
            (-30, '#8B0000'),  # Dark red - severe losses
            (-20, '#B22222'),  # Fire brick red
            (-10, '#DC143C'),  # Crimson red
            (-5, '#FF6B6B'),   # Light red
            (0, '#FFFF99'),    # Light yellow - breakeven
            (5, '#90EE90'),    # Light green
            (10, '#32CD32'),   # Lime green
            (20, '#228B22'),   # Forest green
            (30, '#006400')    # Dark green - exceptional
        ]
        
        # Clamp value to the fixed range for consistent coloring
        clamped_value = max(-30, min(30, value))
        return interpolate_color(clamped_value, color_stops)
    else:
        # Use the original discrete function for comparison
        return get_profit_margin_color(value)

def get_smooth_revenue_employee_color(value):
    """
    Revenue per employee: use profit-style colors (green=good, red=bad)
    Range: 0 to 2M NOK per employee
    """
    color_stops = [
        (0, '#8B0000'),        # Dark red - very low revenue/employee
        (100000, '#DC143C'),   # Crimson red - 250K
        (500000, '#FF6B6B'),   # Light red - 500K
        (900000, '#FFFF99'),   # Yellow - 750K
        (1200000, "#9CF19C"),  # Light green - 1M
        (1500000, "#31BE31"),  # Lime green - 1.5M
        (2000000, "#004C00"),  # Forest green - 2M+
        (3000000, "#001F00")   # Dark green - 3M+
    ]
    
    clamped_value = max(0, min(2000000, value))
    return interpolate_color(clamped_value, color_stops)

def get_smooth_revenue_total_color(value):
    """
    Revenue total: green gradient (higher=better)
    Range: 0 to 200M NOK
    """
    color_stops = [
        (0, '#F0F8E8'),        # Very light green - no revenue
        (5000000, '#C8E6C9'),  # Light green - 5M
        (10000000, '#90EE90'), # Light green - 10M  
        (25000000, '#66BB6A'), # Medium green - 25M
        (50000000, '#32CD32'), # Lime green - 50M
        (100000000, '#228B22'),# Forest green - 100M
        (200000000, '#006400') # Dark green - 200M+
    ]
    
    clamped_value = max(0, min(200000000, value))
    return interpolate_color(clamped_value, color_stops)

def get_smooth_cost_employee_color(value):
    """
    Cost per employee: red gradient (higher=worse)
    Range: 0 to 2M NOK per employee
    """
    color_stops = [
        (0, '#F5F5F5'),        # Light gray - no costs
        (250000, '#FFCDD2'),   # Very light red - 250K
        (500000, '#FF9999'),   # Light red - 500K
        (100000, '#FF6B6B'),   # Medium red - 750K
        (1500000, '#DC143C'),  # Crimson red - 1M
        (2000000, '#B22222'),  # Fire brick red - 1.5M
        (2500000, '#8B0000')   # Dark red - 2M+
    ]
    
    clamped_value = max(0, min(2000000, value))
    return interpolate_color(clamped_value, color_stops)

def get_smooth_cost_total_color(value):
    """
    Cost total: red gradient (higher=worse)
    Range: 0 to 200M NOK
    """
    color_stops = [
        (0, '#F5F5F5'),         # Light gray - no costs
        (5000000, '#FFCDD2'),   # Very light red - 5M
        (10000000, '#FF9999'),  # Light red - 10M
        (25000000, '#FF6B6B'),  # Medium red - 25M
        (50000000, '#DC143C'),  # Crimson red - 50M
        (100000000, '#B22222'), # Fire brick red - 100M
        (200000000, '#8B0000')  # Dark red - 200M+
    ]
    
    clamped_value = max(0, min(200000000, value))
    return interpolate_color(clamped_value, color_stops)

def get_smooth_employees_color(value):
    """
    Employees: blue gradient (higher=more employees)
    Range: 0 to 1000 employees
    """
    color_stops = [
        (0, '#F3E5F5'),     # Very light purple - no employees
        (5, '#E1BEE7'),     # Light purple - 5 employees
        (10, '#CE93D8'),    # Medium purple - 10 employees
        (25, '#BA68C8'),    # Purple - 25 employees
        (50, '#9C27B0'),    # Deep purple - 50 employees
        (100, '#7B1FA2'),   # Dark purple - 100 employees
        (250, '#4A148C'),   # Very dark purple - 250 employees
        (500, '#2E7D32'),   # Dark green - 500 employees
        (1000, '#1B5E20')   # Very dark green - 1000+ employees
    ]
    
    clamped_value = max(0, min(1000, value))
    return interpolate_color(clamped_value, color_stops)