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
            <b>What:</b> ARKOUNT is a simple financial dashboard for analysing top-level accounting numbers from Norwegian architecture firms. Data comes from publicly available sources.<br>
            </br>
            <b>Why:</b> Built to make basic financial benchmarking for anyone interested. Instead of browsing tables and spreadsheets, you can instantly compare performance across company sizes, regions, years, and metrics.<br>
            </br>
            <b>Who:</b> This tool was built by <a href="https://www.linkedin.com/in/sturla-roysland/" target="_blank" style="color: #0077B5; text-decoration: underline;">Sturla Røysland</a> using Claude Code, VS Code, Streamlit, Plotly, and Github.<br>
            </br>
            <b>Market:</b> Norway<br>
            <b>Industry:</b> Architecture<br>
            <b>Employee range:</b> 5-250<br>
            <b>Fiscal years:</b> 2023 + 2024<br>
            <b>Last update:</b> Sep 2025<br>
            </br>
            <b>How to use:</b> Use the sidebar filters to narrow down companies by name, region, location, employee size, revenue ranges, or profit margins. The main dashboard has three analysis tabs:<br>
            </br>
            <b>Companies / Bar chart:</b> Familiar visual representation of performance across various metrics. Focus on comparing segments.<br>
            </br>
            <b>Companies / Treemap:</b> Tiled representation of positive values for individual companies, where the largest tile = largest value for each metric. PS: Cannot show negative values, eg. negative profits.<br>
            </br>
            <b>Region / Treemap:</b> Tiled representation of positive values for regions and locations (counties and cities), where the largest tile = largest value for each metric. PS: Cannot show negative values, eg. negative profits.<br>
            </br>
            <b>Summary:</b> Below the company diagrams is a summary showing the overall average and median for the active filter + metric, and the active filter + metric + diagram count. You can use these to see full average and median stats for a specific selection like <i>"Region: Oslo, Metric: Profit margin %, Period: 2024"</i>, or the same but further limited by the number of companies displayed in the diagram above (eg. if you wanted to see Top 10 or Top 100).<br>
            </br>
            <b>Disclaimer:</b> The featured companies all share the same industry code. Landscape and Interior architects have been removed as we want to compare "apples to apples". Parent companies are also removed. Accounting data is from 2023-2024. Employee counts reflect August 2025 reporting. Some companies invoice tremendous amounts of sub-contractors through their own firm, which will heavily skew revenue and cost. Any metric "per employee" is also affected by both data limitations, so take those with a grain of salt.<br>
            </br>
            <b>Best metric:</b> All in all, the most important and precise metric is "Profit margin %" <i>(Profit divided by Revenue)</i>. This gives the simplest indicator of a company's overall financial health. However, it doesn't reveal the true long-term financial health of any given company. To assess that, we need both wider and deeper data. These are top-level numbers only, not a comprehensive breakdown.<br>
            </br>
            <b>Full breakdown:</b> If you're interested in delving deeper into your own firm's data, I suggest checking out my other app/service ARKEMY: <a href="http://www.arkemy.app" target="_blank" style="color: #0077B5; text-decoration: underline;">www.arkemy.app</a><br>
            </br>
            <b>Suggestions:</b> If you like this tool, find any bugs, or have improvement suggestions: please reach out to me on <a href="https://www.linkedin.com/in/sturla-roysland/" target="_blank" style="color: #0077B5; text-decoration: underline;">LinkedIn</a><br>
        </p>
    </div>
    """