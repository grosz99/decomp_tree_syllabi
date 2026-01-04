"""
Decomposition Tree - Superstore Sales Analysis
Power BI Style visualization for retail analytics
Pure JavaScript/SVG implementation (no external dependencies)
Fully compatible with Streamlit in Snowflake CSP restrictions
"""

import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import numpy as np
import json
from typing import Dict, List

# Page config
st.set_page_config(
    page_title="Superstore Sales Tree",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================
# CUSTOM CSS - SURGE/BEACON DESIGN SYSTEM
# ============================================

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    .stApp { font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif; }
    h1 { color: #1B5E3F !important; font-weight: 700 !important; font-size: 1.75rem !important; margin-bottom: 0.25rem !important; }
    .subtitle { color: #6B7280; font-size: 0.95rem; margin-bottom: 1.5rem; }
    [data-testid="stSidebar"] { background-color: #F9FAFB; border-right: 1px solid #E5E7EB; }
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 { color: #1B5E3F !important; }
    [data-testid="stMetric"] { background-color: white; border: 1px solid #E5E7EB; border-radius: 12px; padding: 1rem; box-shadow: 0 1px 3px rgba(0,0,0,0.05); }
    [data-testid="stMetricLabel"] { color: #6B7280 !important; font-size: 0.85rem !important; }
    [data-testid="stMetricValue"] { color: #1B5E3F !important; font-weight: 600 !important; }
    .stButton > button { background-color: #1B5E3F; color: white; border: none; border-radius: 8px; padding: 0.5rem 1rem; font-weight: 500; transition: background-color 0.2s; }
    .stButton > button:hover { background-color: #154a32; color: white; }
    .stSelectbox > div > div, .stMultiSelect > div > div { border-radius: 8px; border-color: #E5E7EB; }
    hr { border-color: #E5E7EB; margin: 1.5rem 0; }
    .category-badge { display: inline-block; padding: 0.25rem 0.75rem; background-color: #E8F5EE; color: #1B5E3F; border-radius: 4px; font-size: 0.75rem; font-weight: 500; margin-bottom: 0.5rem; }
    .info-box { background-color: #F9FAFB; border: 1px solid #E5E7EB; border-radius: 12px; padding: 1rem; margin: 1rem 0; }
    .info-box h4 { color: #1B5E3F; font-size: 0.9rem; font-weight: 600; margin-bottom: 0.5rem; }
    .info-box p, .info-box li { color: #6B7280; font-size: 0.85rem; margin: 0.25rem 0; }
    .legend-item { display: flex; align-items: center; gap: 0.5rem; margin: 0.25rem 0; font-size: 0.85rem; color: #4B5563; }
    .legend-dot { width: 12px; height: 12px; border-radius: 50%; }
    #MainMenu {visibility: hidden;} footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


# ============================================
# DATA CONFIGURATION
# ============================================

DATA_CONFIG = {
    "metrics": {
        "Sales": {"label": "Total Sales ($)", "format": "currency"},
        "Profit": {"label": "Total Profit ($)", "format": "currency"},
        "Quantity": {"label": "Units Sold", "format": "number"},
        "Profit_Margin": {"label": "Profit Margin (%)", "format": "percent"},
        "Avg_Order_Value": {"label": "Average Order Value ($)", "format": "currency"}
    },
    "dimensions": ["Region", "Category", "Sub_Category", "Segment", "Ship_Mode"],
    "dimension_labels": {
        "Region": "Region",
        "Category": "Product Category",
        "Sub_Category": "Sub-Category",
        "Segment": "Customer Segment",
        "Ship_Mode": "Shipping Mode"
    }
}


# ============================================
# MOCK DATA GENERATION - SUPERSTORE
# ============================================

@st.cache_data
def generate_superstore_data() -> pd.DataFrame:
    """Generate realistic Superstore-style sales data"""
    np.random.seed(42)

    regions = ['West', 'East', 'Central', 'South']

    categories = {
        'Technology': ['Phones', 'Computers', 'Accessories', 'Copiers', 'Machines'],
        'Furniture': ['Chairs', 'Tables', 'Bookcases', 'Furnishings', 'Storage'],
        'Office Supplies': ['Paper', 'Binders', 'Labels', 'Envelopes', 'Fasteners', 'Art', 'Storage', 'Supplies']
    }

    segments = ['Consumer', 'Corporate', 'Home Office']
    ship_modes = ['Standard Class', 'Second Class', 'First Class', 'Same Day']

    # Sales patterns by category
    category_sales_base = {
        'Technology': (200, 2500),
        'Furniture': (100, 1500),
        'Office Supplies': (5, 200)
    }

    # Profit margins by category
    category_margins = {
        'Technology': (0.15, 0.35),
        'Furniture': (-0.10, 0.25),
        'Office Supplies': (0.20, 0.45)
    }

    # Regional multipliers
    region_mult = {
        'West': 1.3,
        'East': 1.2,
        'Central': 0.9,
        'South': 0.8
    }

    data = []
    order_id = 1000

    for _ in range(5000):
        region = np.random.choice(regions, p=[0.32, 0.30, 0.22, 0.16])
        category = np.random.choice(list(categories.keys()), p=[0.35, 0.30, 0.35])
        sub_category = np.random.choice(categories[category])
        segment = np.random.choice(segments, p=[0.52, 0.30, 0.18])
        ship_mode = np.random.choice(ship_modes, p=[0.60, 0.20, 0.15, 0.05])

        # Generate sales
        sales_range = category_sales_base[category]
        base_sales = np.random.uniform(sales_range[0], sales_range[1])
        sales = base_sales * region_mult[region]

        # Add some variation
        if sub_category in ['Phones', 'Copiers', 'Machines']:
            sales *= np.random.uniform(1.2, 2.0)
        elif sub_category in ['Labels', 'Fasteners', 'Envelopes']:
            sales *= np.random.uniform(0.3, 0.7)

        # Generate profit with realistic margins
        margin_range = category_margins[category]
        margin = np.random.uniform(margin_range[0], margin_range[1])

        # Sub-category specific adjustments
        if sub_category == 'Tables':
            margin -= 0.15  # Tables often have lower margins
        elif sub_category in ['Copiers', 'Accessories']:
            margin += 0.10  # Higher margin items

        profit = sales * margin

        # Quantity
        if category == 'Office Supplies':
            quantity = np.random.randint(2, 15)
        else:
            quantity = np.random.randint(1, 6)

        # Discount (higher discounts sometimes lead to negative profit)
        discount = np.random.choice([0, 0.1, 0.2, 0.3, 0.4], p=[0.40, 0.25, 0.20, 0.10, 0.05])
        if discount > 0.2:
            profit *= (1 - discount * 1.5)  # Heavy discounts hurt margins

        order_id += 1

        data.append({
            'Order_ID': f'US-2024-{order_id}',
            'Region': region,
            'Category': category,
            'Sub_Category': sub_category,
            'Segment': segment,
            'Ship_Mode': ship_mode,
            'Sales': round(sales, 2),
            'Profit': round(profit, 2),
            'Quantity': quantity,
            'Discount': discount
        })

    return pd.DataFrame(data)


# ============================================
# METRIC CALCULATIONS
# ============================================

def calculate_metric(df: pd.DataFrame, metric: str) -> float:
    """Calculate the specified metric for a dataframe"""
    if len(df) == 0:
        return 0.0

    if metric == "Sales":
        return round(df['Sales'].sum(), 2)
    elif metric == "Profit":
        return round(df['Profit'].sum(), 2)
    elif metric == "Quantity":
        return int(df['Quantity'].sum())
    elif metric == "Profit_Margin":
        total_sales = df['Sales'].sum()
        total_profit = df['Profit'].sum()
        return round((total_profit / total_sales) * 100, 1) if total_sales > 0 else 0.0
    elif metric == "Avg_Order_Value":
        return round(df['Sales'].mean(), 2)
    return 0.0


def get_color(value: float, min_val: float, max_val: float, metric: str) -> str:
    """Determine node color based on value and metric type"""
    if max_val == min_val:
        normalized = 0.5
    else:
        normalized = (value - min_val) / (max_val - min_val)

    # Special handling for profit margin - can be negative
    if metric == "Profit_Margin" or metric == "Profit":
        if value < 0:
            return "#DC2626"  # Red for negative
        elif metric == "Profit_Margin":
            if value >= 20:
                return "#1B5E3F"  # High margin
            elif value >= 10:
                return "#2D8B5E"  # Good margin
            elif value >= 0:
                return "#F59E0B"  # Low margin

    # Standard color mapping
    if normalized >= 0.7:
        return "#1B5E3F"  # Primary green (high)
    elif normalized >= 0.5:
        return "#2D8B5E"  # Medium green
    elif normalized >= 0.3:
        return "#F59E0B"  # Amber (warning)
    else:
        return "#DC2626"  # Red (low)


# ============================================
# HIERARCHY BUILDING
# ============================================

def build_hierarchy(df: pd.DataFrame, dimensions: List[str], metric: str) -> Dict:
    """Build a nested hierarchical structure for the tree"""

    def build_level(data: pd.DataFrame, dims_remaining: List[str]) -> List[Dict]:
        if not dims_remaining or len(data) == 0:
            return []

        current_dim = dims_remaining[0]
        next_dims = dims_remaining[1:]

        groups = list(data.groupby(current_dim))
        children = []

        values = [calculate_metric(group, metric) for _, group in groups]
        min_val = min(values) if values else 0
        max_val = max(values) if values else 1

        for (name, group), value in zip(groups, values):
            node = {
                "name": str(name),
                "dimension": DATA_CONFIG["dimension_labels"].get(current_dim, current_dim),
                "value": value,
                "color": get_color(value, min_val, max_val, metric),
                "count": len(group)
            }

            if next_dims:
                node["children"] = build_level(group, next_dims)

            children.append(node)

        children.sort(key=lambda x: x["value"], reverse=True)
        return children

    root_value = calculate_metric(df, metric)
    root = {
        "name": "All Sales",
        "dimension": "Total",
        "value": root_value,
        "color": "#1B5E3F",
        "count": len(df),
        "children": build_level(df, dimensions)
    }

    return root


# ============================================
# VISUALIZATION
# ============================================

def create_tree_visualization(tree_data: Dict, metric: str) -> str:
    """Create pure JavaScript/SVG collapsible tree"""

    tree_json = json.dumps(tree_data)

    # Determine format type
    metric_config = DATA_CONFIG["metrics"].get(metric, {})
    format_type = metric_config.get("format", "number")

    html = f'''
<!DOCTYPE html>
<html>
<head>
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap');

* {{ margin: 0; padding: 0; box-sizing: border-box; }}

body {{
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    background: #FFFFFF;
    color: #1F2937;
}}

.tree-container {{
    padding: 24px;
    background: #FFFFFF;
    border-radius: 12px;
    border: 1px solid #E5E7EB;
    margin: 8px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05);
}}

svg {{ overflow: visible; }}

.node {{ cursor: pointer; }}

.node-rect {{
    fill: #FFFFFF;
    stroke: #E5E7EB;
    stroke-width: 1px;
    rx: 10px;
    transition: all 0.2s;
}}

.node:hover .node-rect {{
    stroke: #1B5E3F;
    stroke-width: 2px;
    filter: drop-shadow(0 2px 4px rgba(27, 94, 63, 0.1));
}}

.node-text {{
    font-family: 'Inter', sans-serif;
    font-size: 14px;
    font-weight: 600;
    fill: #1F2937;
    pointer-events: none;
}}

.node-value {{
    font-family: 'Inter', sans-serif;
    font-size: 13px;
    font-weight: 700;
    fill: #1B5E3F;
    pointer-events: none;
}}

.node-dimension {{
    font-family: 'Inter', sans-serif;
    font-size: 10px;
    font-weight: 500;
    fill: #9CA3AF;
    pointer-events: none;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}}

.node-bar-bg {{
    fill: #F3F4F6;
    rx: 4px;
}}

.node-bar {{
    rx: 4px;
    transition: width 0.3s;
}}

.link {{
    fill: none;
    stroke: #D1D5DB;
    stroke-width: 2px;
}}

.tooltip {{
    position: fixed;
    background: #1F2937;
    color: #FFFFFF;
    padding: 14px 18px;
    border-radius: 10px;
    font-size: 14px;
    font-family: 'Inter', sans-serif;
    pointer-events: none;
    z-index: 1000;
    display: none;
    max-width: 280px;
    box-shadow: 0 10px 25px rgba(0,0,0,0.2);
    line-height: 1.5;
}}

.tooltip strong {{
    color: #FFFFFF;
    font-weight: 600;
}}

.tooltip .label {{
    color: #9CA3AF;
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-top: 10px;
    display: block;
}}

.tooltip .value {{
    color: #10B981;
    font-weight: 600;
    font-size: 15px;
}}

.expand-icon {{
    font-family: 'Inter', sans-serif;
    font-size: 16px;
    font-weight: 700;
    pointer-events: none;
}}
</style>
</head>
<body>
<div class="tree-container">
    <svg id="tree-svg"></svg>
</div>
<div id="tooltip" class="tooltip"></div>

<script>
(function() {{
    "use strict";

    const data = {tree_json};
    const formatType = "{format_type}";

    const config = {{
        nodeWidth: 200,
        nodeHeight: 80,
        levelGap: 260,
        siblingGap: 14,
        barWidth: 100,
        barHeight: 6,
        margin: {{ top: 50, right: 180, bottom: 50, left: 70 }}
    }};

    let nodeId = 0;
    let root = null;

    function formatValue(val) {{
        if (formatType === "percent") {{
            return val.toFixed(1) + "%";
        }} else if (formatType === "currency") {{
            if (Math.abs(val) >= 1e6) return "$" + (val/1e6).toFixed(1) + "M";
            if (Math.abs(val) >= 1e3) return "$" + (val/1e3).toFixed(1) + "K";
            return "$" + val.toLocaleString(undefined, {{minimumFractionDigits: 0, maximumFractionDigits: 0}});
        }} else {{
            return val.toLocaleString();
        }}
    }}

    function processNode(node, depth) {{
        node.id = ++nodeId;
        node.depth = depth;
        node.expanded = depth < 1;

        if (node.children && node.children.length > 0) {{
            node.children.forEach(child => {{
                child.parent = node;
                processNode(child, depth + 1);
            }});
        }}
        return node;
    }}

    function calculateLayout(node) {{
        let yOffset = 0;

        function layoutNode(n, x) {{
            n.x = x;

            if (n.expanded && n.children && n.children.length > 0) {{
                n.children.forEach(child => {{
                    layoutNode(child, x + config.levelGap);
                }});
                const firstChild = n.children[0];
                const lastChild = n.children[n.children.length - 1];
                n.y = (firstChild.y + lastChild.y) / 2;
            }} else {{
                n.y = yOffset;
                yOffset += config.nodeHeight + config.siblingGap;
            }}
        }}

        layoutNode(node, config.margin.left);
        return yOffset;
    }}

    function getVisibleNodes(node, nodes) {{
        nodes = nodes || [];
        nodes.push(node);
        if (node.expanded && node.children) {{
            node.children.forEach(child => getVisibleNodes(child, nodes));
        }}
        return nodes;
    }}

    function getVisibleLinks(node, links) {{
        links = links || [];
        if (node.expanded && node.children) {{
            node.children.forEach(child => {{
                links.push({{ source: node, target: child }});
                getVisibleLinks(child, links);
            }});
        }}
        return links;
    }}

    function linkPath(source, target) {{
        const midX = (source.x + config.nodeWidth/2 + target.x) / 2;
        const sy = source.y + config.nodeHeight/2;
        const ty = target.y + config.nodeHeight/2;
        const sx = source.x + config.nodeWidth;
        const tx = target.x;

        return `M${{sx}},${{sy}} C${{midX}},${{sy}} ${{midX}},${{ty}} ${{tx}},${{ty}}`;
    }}

    function render() {{
        const height = calculateLayout(root);
        const svg = document.getElementById("tree-svg");
        const totalHeight = Math.max(500, height + config.margin.top + config.margin.bottom);
        const totalWidth = Math.max(1200, config.margin.left + config.margin.right + (4 * config.levelGap));

        svg.setAttribute("width", totalWidth);
        svg.setAttribute("height", totalHeight);
        svg.innerHTML = "";

        const g = document.createElementNS("http://www.w3.org/2000/svg", "g");
        g.setAttribute("transform", `translate(0,${{config.margin.top}})`);
        svg.appendChild(g);

        const nodes = getVisibleNodes(root);
        const links = getVisibleLinks(root);

        // Draw links
        links.forEach(link => {{
            const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
            path.setAttribute("class", "link");
            path.setAttribute("d", linkPath(link.source, link.target));
            g.appendChild(path);
        }});

        // Draw nodes
        nodes.forEach(node => {{
            const nodeGroup = document.createElementNS("http://www.w3.org/2000/svg", "g");
            nodeGroup.setAttribute("class", "node");
            nodeGroup.setAttribute("transform", `translate(${{node.x}},${{node.y}})`);

            const hasChildren = node.children && node.children.length > 0;

            if (hasChildren) {{
                nodeGroup.onclick = function(e) {{
                    e.stopPropagation();
                    node.expanded = !node.expanded;
                    render();
                }};
                nodeGroup.style.cursor = "pointer";
            }} else {{
                nodeGroup.style.cursor = "default";
            }}

            // Tooltip
            nodeGroup.onmouseenter = function(e) {{
                const tooltip = document.getElementById("tooltip");
                tooltip.innerHTML = `
                    <strong style="font-size: 15px;">${{node.name}}</strong>
                    <span class="label">${{node.dimension}}</span>
                    <span class="label">Value</span>
                    <span class="value">${{formatValue(node.value)}}</span>
                    <span class="label">Orders</span>
                    ${{node.count ? node.count.toLocaleString() : 'N/A'}}
                    ${{hasChildren ? '<span class="label">Segments</span>' + node.children.length + ' sub-categories' : ''}}
                `;
                tooltip.style.display = "block";
                tooltip.style.left = (e.clientX + 15) + "px";
                tooltip.style.top = (e.clientY - 10) + "px";
            }};
            nodeGroup.onmouseleave = function() {{
                document.getElementById("tooltip").style.display = "none";
            }};
            nodeGroup.onmousemove = function(e) {{
                const tooltip = document.getElementById("tooltip");
                tooltip.style.left = (e.clientX + 15) + "px";
                tooltip.style.top = (e.clientY - 10) + "px";
            }};

            // Card background
            const rect = document.createElementNS("http://www.w3.org/2000/svg", "rect");
            rect.setAttribute("class", "node-rect");
            rect.setAttribute("width", config.nodeWidth);
            rect.setAttribute("height", config.nodeHeight);
            rect.setAttribute("rx", 10);
            nodeGroup.appendChild(rect);

            // Color indicator (left edge)
            const indicator = document.createElementNS("http://www.w3.org/2000/svg", "rect");
            indicator.setAttribute("x", 0);
            indicator.setAttribute("y", 0);
            indicator.setAttribute("width", 5);
            indicator.setAttribute("height", config.nodeHeight);
            indicator.setAttribute("rx", "10 0 0 10");
            indicator.setAttribute("fill", node.color);
            nodeGroup.appendChild(indicator);

            // Dimension label
            const dimText = document.createElementNS("http://www.w3.org/2000/svg", "text");
            dimText.setAttribute("class", "node-dimension");
            dimText.setAttribute("x", 16);
            dimText.setAttribute("y", 18);
            dimText.textContent = node.dimension;
            nodeGroup.appendChild(dimText);

            // Name
            const nameText = document.createElementNS("http://www.w3.org/2000/svg", "text");
            nameText.setAttribute("class", "node-text");
            nameText.setAttribute("x", 16);
            nameText.setAttribute("y", 38);
            nameText.textContent = node.name.length > 18 ? node.name.substring(0, 16) + "..." : node.name;
            nodeGroup.appendChild(nameText);

            // Value
            const valueText = document.createElementNS("http://www.w3.org/2000/svg", "text");
            valueText.setAttribute("class", "node-value");
            valueText.setAttribute("x", 16);
            valueText.setAttribute("y", 56);
            valueText.textContent = formatValue(node.value);
            nodeGroup.appendChild(valueText);

            // Bar background
            const barBg = document.createElementNS("http://www.w3.org/2000/svg", "rect");
            barBg.setAttribute("class", "node-bar-bg");
            barBg.setAttribute("x", 16);
            barBg.setAttribute("y", 66);
            barBg.setAttribute("width", config.barWidth);
            barBg.setAttribute("height", config.barHeight);
            nodeGroup.appendChild(barBg);

            // Bar fill
            const siblings = node.parent ? node.parent.children : [node];
            const values = siblings.map(s => Math.abs(s.value));
            const maxVal = Math.max(...values);
            const minVal = Math.min(...values);
            const range = maxVal - minVal || 1;
            const barFillWidth = Math.max(4, ((Math.abs(node.value) - minVal) / range) * config.barWidth);

            const barFill = document.createElementNS("http://www.w3.org/2000/svg", "rect");
            barFill.setAttribute("class", "node-bar");
            barFill.setAttribute("x", 16);
            barFill.setAttribute("y", 66);
            barFill.setAttribute("width", barFillWidth);
            barFill.setAttribute("height", config.barHeight);
            barFill.setAttribute("fill", node.color);
            nodeGroup.appendChild(barFill);

            // Expand/collapse button
            if (hasChildren) {{
                const btnGroup = document.createElementNS("http://www.w3.org/2000/svg", "g");
                btnGroup.setAttribute("transform", `translate(${{config.nodeWidth - 30}}, ${{config.nodeHeight/2 - 12}})`);

                const btnBg = document.createElementNS("http://www.w3.org/2000/svg", "rect");
                btnBg.setAttribute("width", 24);
                btnBg.setAttribute("height", 24);
                btnBg.setAttribute("rx", 6);
                btnBg.setAttribute("fill", node.expanded ? "#F3F4F6" : "#1B5E3F");
                btnGroup.appendChild(btnBg);

                const btnText = document.createElementNS("http://www.w3.org/2000/svg", "text");
                btnText.setAttribute("class", "expand-icon");
                btnText.setAttribute("x", 12);
                btnText.setAttribute("y", 17);
                btnText.setAttribute("text-anchor", "middle");
                btnText.setAttribute("fill", node.expanded ? "#6B7280" : "#FFFFFF");
                btnText.textContent = node.expanded ? "−" : "+";
                btnGroup.appendChild(btnText);

                nodeGroup.appendChild(btnGroup);
            }}

            g.appendChild(nodeGroup);
        }});
    }}

    root = processNode(data, 0);
    render();
}})();
</script>
</body>
</html>
'''
    return html


# ============================================
# SESSION STATE
# ============================================

if 'selected_metric' not in st.session_state:
    st.session_state.selected_metric = 'Sales'
if 'selected_dimensions' not in st.session_state:
    st.session_state.selected_dimensions = ['Region', 'Category', 'Sub_Category']


# ============================================
# MAIN APP
# ============================================

def main():
    df = generate_superstore_data()

    # Sidebar
    with st.sidebar:
        st.markdown("### Settings")

        selected_metric = st.selectbox(
            "Metric",
            options=list(DATA_CONFIG["metrics"].keys()),
            format_func=lambda x: DATA_CONFIG["metrics"][x]["label"],
            index=list(DATA_CONFIG["metrics"].keys()).index(st.session_state.selected_metric)
        )
        st.session_state.selected_metric = selected_metric

        st.markdown("---")

        st.markdown("### Dimensions")
        selected_dims = st.multiselect(
            "Select hierarchy levels",
            options=DATA_CONFIG["dimensions"],
            default=st.session_state.selected_dimensions,
            format_func=lambda x: DATA_CONFIG["dimension_labels"].get(x, x),
            help="Order determines drill-down hierarchy"
        )

        if selected_dims:
            st.session_state.selected_dimensions = selected_dims

        st.markdown("---")

        # Filters
        st.markdown("### Filters")

        regions = ['All'] + sorted(df['Region'].unique().tolist())
        selected_region = st.selectbox("Region", regions)

        categories = ['All'] + sorted(df['Category'].unique().tolist())
        selected_category = st.selectbox("Category", categories)

        segments = ['All'] + sorted(df['Segment'].unique().tolist())
        selected_segment = st.selectbox("Segment", segments)

        st.markdown("---")

        # Info box
        st.markdown("""
        <div class="info-box">
            <h4>How to Use</h4>
            <p>• Click <strong>+</strong> to expand a node</p>
            <p>• Click <strong>−</strong> to collapse</p>
            <p>• Hover for detailed tooltips</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")

        # Legend
        st.markdown("""
        <div class="info-box">
            <h4>Performance Legend</h4>
            <div class="legend-item">
                <div class="legend-dot" style="background: #1B5E3F;"></div>
                <span>High Performance</span>
            </div>
            <div class="legend-item">
                <div class="legend-dot" style="background: #2D8B5E;"></div>
                <span>Good Performance</span>
            </div>
            <div class="legend-item">
                <div class="legend-dot" style="background: #F59E0B;"></div>
                <span>Needs Attention</span>
            </div>
            <div class="legend-item">
                <div class="legend-dot" style="background: #DC2626;"></div>
                <span>Low / Negative</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # Apply filters
    filtered_df = df.copy()
    if selected_region != 'All':
        filtered_df = filtered_df[filtered_df['Region'] == selected_region]
    if selected_category != 'All':
        filtered_df = filtered_df[filtered_df['Category'] == selected_category]
    if selected_segment != 'All':
        filtered_df = filtered_df[filtered_df['Segment'] == selected_segment]

    # Main content
    st.title("Superstore Sales Tree")
    st.markdown('<p class="subtitle">Interactive decomposition tree for retail sales analysis. Drill down through regions, categories, and segments.</p>', unsafe_allow_html=True)

    # Category badge
    st.markdown('<span class="category-badge">Retail Analytics</span>', unsafe_allow_html=True)

    # Tree visualization
    if st.session_state.selected_dimensions:
        tree_data = build_hierarchy(
            filtered_df,
            st.session_state.selected_dimensions,
            selected_metric
        )

        html_content = create_tree_visualization(tree_data, selected_metric)
        components.html(html_content, height=700, scrolling=True)

        # Summary metrics
        st.markdown("---")

        # Calculate summary values
        total_sales = calculate_metric(filtered_df, "Sales")
        total_profit = calculate_metric(filtered_df, "Profit")
        profit_margin = calculate_metric(filtered_df, "Profit_Margin")
        total_quantity = calculate_metric(filtered_df, "Quantity")
        avg_order = calculate_metric(filtered_df, "Avg_Order_Value")

        col1, col2, col3, col4, col5 = st.columns(5)

        with col1:
            st.metric("Total Sales", f"${total_sales:,.0f}")
        with col2:
            st.metric("Total Profit", f"${total_profit:,.0f}")
        with col3:
            st.metric("Profit Margin", f"{profit_margin:.1f}%")
        with col4:
            st.metric("Units Sold", f"{total_quantity:,}")
        with col5:
            st.metric("Avg Order Value", f"${avg_order:.0f}")

        # Data summary
        st.markdown("---")
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Data Summary**")
            st.write(f"• Total Orders: {len(filtered_df):,}")
            st.write(f"• Hierarchy Levels: {len(st.session_state.selected_dimensions)}")
            st.write(f"• Current Metric: {DATA_CONFIG['metrics'][selected_metric]['label']}")

        with col2:
            st.markdown("**Top Categories by Sales**")
            top_cats = filtered_df.groupby('Category')['Sales'].sum().sort_values(ascending=False)
            for cat, sales in top_cats.items():
                st.write(f"• {cat}: ${sales:,.0f}")
    else:
        st.warning("Please select at least one dimension in the sidebar.")


if __name__ == "__main__":
    main()
