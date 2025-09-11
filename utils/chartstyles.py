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