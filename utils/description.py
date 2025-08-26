# description.py
"""
This file contains the descriptive text content for the app.
"""

def get_info_expander_content():
    """Returns the HTML content for the info expander in the main app."""
    
    return """
    <div style='
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        border: 1px solid #e0e2e6;
        margin: 10px 0;
    '>
        <p style='
            margin: 0;
            color: #31333F;
            font-size: 15px;
            line-height: 1.6;
        '>
            <b>What:</b> This tool is built to analyse top-level accounting data from Norwegian architecture firms using a treemap structure for easy visualisation.<br>
            </br> 
            <b>Why:</b> Its purpose is to make it easier to find and assess the financial performance of individual firms and the industry as a whole, rather than having to manually sift through spreadsheets or webpages. In particular, I've built this tool for CEO's and CFO's in architecture firms that want to benchmark their own performance against industry colleagues / competitors.<br>
            </br>
            <b>Who:</b> This tool was built by <a href="https://www.linkedin.com/in/sturla-roysland/" target="_blank" style="color: #0077B5; text-decoration: underline;">Sturla Røysland</a> using Claude.ai, Visual Studio, Streamlit, Github, and various Python libraries.<br>
            </br>        
            <b>Industry:</b> Architecture<br>
            <b>Employee range:</b> 5-250<br>
            <b>Fiscal years:</b> 2023 + 2024<br>
            <b>Last update:</b> Aug 2025<br>
            </br>
            <b>How to use:</b> In the left-hand filter section, you can limit data based on information like company, location, employees, revenue, or profit margin. In the chart below, you can select the analysis type using the radio buttons, and analysis metric using the drop-down. You can even compare specific companies by selecting them in the "Companies" drop-down. Below the treemap, there's a table with searchable data that can be downloaded to .csv. The "Filter summary" shows the current selection relative to the total.<br>
            </br>
            <b>Comments:</b> Some of the companies featured in the list may or may not be classical "architecture companies", but are included based on their self-reported industry in public registries. Equally, some of the orgs are parent companies for one or more actual firms. Importantly, while the financial numbers are from 2023, the employee numbers are whatever was reported as of Feb 18, 2025. Some companies may get a very low or high revenue/cost/profit per employee based on this, but on average the numbers should make sense. When looking at "Profit", companies with negative yearly results will not be displayed in the treemap, but you can see stats in the table below.<br>
            </br>
            <b>Suggestions:</b> If you like this tool and have suggestions for how it can be improved, then please reach out to me on <a href="https://www.linkedin.com/in/sturla-roysland/" target="_blank" style="color: #0077B5; text-decoration: underline;">LinkedIn</a><br> 
            </br>                
            <b>Disclaimer:</b> All data featured here is publicly open and available online, so this is simply a representation of said data. If you don't want your company to be featured in the dataset, then simply reach out to me on <a href="https://www.linkedin.com/in/sturla-roysland/" target="_blank" style="color: #0077B5; text-decoration: underline;">LinkedIn</a>, and I will remove it without discussion.<br>
        </p>
    </div>
    """