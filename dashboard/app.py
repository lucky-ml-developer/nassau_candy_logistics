
import streamlit as st
import pandas as pd
from pathlib import Path

st.set_page_config(
    page_title="Nassau Candy Logistics Analysis",
    page_icon="🚚",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "processed"

st.title("🚚 Shipping Route Efficiency Analysis")
st.subheader("Nassau Candy Distributor")
st.write("Factory-to-Customer Shipping Route Performance Dashboard")

def load_data(filename):
    file_path = DATA_DIR / filename
    if file_path.exists():
        return pd.read_csv(file_path)
    return None

route = load_data("route_analysis.csv")
factory = load_data("factory_performance_analysis.csv")
bottleneck = load_data("route_bottleneck_analysis.csv")
shipping = load_data("shipping_mode_analysis.csv")
validation = load_data("lead_time_validation.csv")

st.divider()

st.header("📊 Project Overview")

if route is not None:
    col1, col2, col3 = st.columns(3)

    col1.metric("Routes Analysed", len(route))

    if "Total_Shipments" in route.columns:
        col2.metric(
            "Total Shipments",
            f"{route['Total_Shipments'].sum():,.0f}"
        )

    if "Average_Lead_Time" in route.columns:
        col3.metric(
            "Average Lead Time",
            f"{route['Average_Lead_Time'].mean():.2f} days"
        )
else:
    st.warning("Route analysis file not found.")

st.divider()

st.header("📍 Route Analysis")
if route is not None:
    st.dataframe(route, use_container_width=True)

st.header("🏭 Factory Performance")
if factory is not None:
    st.dataframe(factory, use_container_width=True)

st.header("⚠️ Route Bottleneck Analysis")
if bottleneck is not None:
    st.dataframe(bottleneck, use_container_width=True)

st.header("🚢 Shipping Mode Analysis")
if shipping is not None:
    st.dataframe(shipping, use_container_width=True)

st.header("🧪 Lead Time Validation")
if validation is not None:
    st.dataframe(validation.head(100), use_container_width=True)

st.divider()

st.header("📈 Performance Charts")

charts = [
    "factory_efficiency.png",
    "slowest_routes_chart.png",
    "route_delay_chart.png",
    "shipping_mode_performance.png"
]

for chart in charts:
    chart_path = DATA_DIR / chart
    if chart_path.exists():
        st.subheader(chart.replace("_", " ").replace(".png", "").title())
        st.image(str(chart_path), use_container_width=True)

st.success("Dashboard loaded successfully!")