
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Nassau Candy Logistics | Analytics",
    page_icon="🚚",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "processed"

# ==========================================
# 2. PROFESSIONAL UI DESIGN
# ==========================================

st.markdown("""
<style>
.main {
    background-color: #f5f8fc;
}
.block-container {
    padding-top: 1.5rem;
}
h1, h2, h3 {
    color: #12345a;
}
[data-testid="stMetric"] {
    background: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #dce6f1;
}
[data-testid="stSidebar"] {
    background-color: #eaf1fa;
}
</style>
""", unsafe_allow_html=True)

# ==========================================
# 3. DATA LOADING
# ==========================================

@st.cache_data
def load_data(filename):
    path = DATA_DIR / filename

    if path.exists():
        try:
            return pd.read_csv(path)
        except Exception as error:
            st.error(f"Could not read {filename}: {error}")

    return None


route = load_data("route_analysis.csv")
factory = load_data("factory_performance_analysis.csv")
bottleneck = load_data("route_bottleneck_analysis.csv")
shipping = load_data("shipping_mode_analysis.csv")
validation = load_data("lead_time_validation.csv")


def has_data(df):
    return df is not None and not df.empty


def number(df, column):
    if has_data(df) and column in df.columns:
        return pd.to_numeric(df[column], errors="coerce")
    return None


def download_csv(df, filename, label):
    if has_data(df):
        st.download_button(
            label=label,
            data=df.to_csv(index=False).encode("utf-8"),
            file_name=filename,
            mime="text/csv",
            key=filename
        )


# ==========================================
# 4. SIDEBAR
# ==========================================

st.sidebar.title("🚚 Nassau Candy")
st.sidebar.caption("Logistics Analytics Platform")
st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    [
        "Executive Dashboard",
        "Route Analysis",
        "Factory Performance",
        "Route Bottlenecks",
        "Shipping Mode Analysis",
        "Lead Time Validation"
    ]
)

st.sidebar.divider()
st.sidebar.info(
    "Factory-to-Customer Shipping "
    "Route Efficiency Analysis"
)

# ==========================================
# 5. HEADER
# ==========================================

st.title("🚚 Nassau Candy Logistics")
st.subheader("Shipping Route Efficiency Analysis")

st.caption(
    "Factory-to-Customer Logistics Performance "
    "| Interactive Business Intelligence Dashboard"
)

st.divider()

# ==========================================
# 6. EXECUTIVE DASHBOARD
# ==========================================

if page == "Executive Dashboard":

    st.header("📊 Executive Overview")

    if has_data(route):

        total_routes = len(route)

        shipments = number(route, "Total_Shipments")
        total_shipments = (
            shipments.sum() if shipments is not None else 0
        )

        delayed = number(route, "Delayed_Shipments")
        delayed_shipments = (
            delayed.sum() if delayed is not None else 0
        )

        lead = number(route, "Average_Lead_Time")
        average_lead = (
            lead.mean() if lead is not None else 0
        )

        efficiency = number(route, "Efficiency_Score")
        average_efficiency = (
            efficiency.mean() if efficiency is not None else 0
        )

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Routes Analysed", f"{total_routes:,}")
        c2.metric("Total Shipments", f"{total_shipments:,.0f}")
        c3.metric("Delayed Shipments", f"{delayed_shipments:,.0f}")
        c4.metric("Avg. Efficiency", f"{average_efficiency:.2f}")

        st.divider()

        c5, c6 = st.columns(2)

        c5.metric(
            "Average Lead Time",
            f"{average_lead:.2f} days"
        )

        c6.metric(
            "Factories Analysed",
            factory["Factory"].nunique()
            if has_data(factory) and "Factory" in factory.columns
            else "N/A"
        )

        st.divider()

        st.subheader("📈 Shipment Performance")

        if "Factory" in route.columns:
            factory_chart = route.groupby(
                "Factory", as_index=False
            )["Total_Shipments"].sum()

            fig = px.bar(
                factory_chart,
                x="Factory",
                y="Total_Shipments",
                color="Total_Shipments",
                title="Shipments by Factory",
                text_auto=True,
                template="plotly_white"
            )

            st.plotly_chart(fig, use_container_width=True)

        if "State/Province" in route.columns:
            state_chart = route.nlargest(
                10, "Total_Shipments"
            )

            fig = px.bar(
                state_chart,
                x="Total_Shipments",
                y="State/Province",
                orientation="h",
                color="Total_Shipments",
                title="Top 10 Shipping Destinations",
                template="plotly_white"
            )

            st.plotly_chart(fig, use_container_width=True)

    else:
        st.warning("Route analysis dataset is unavailable.")

# ==========================================
# 7. ROUTE ANALYSIS
# ==========================================

elif page == "Route Analysis":

    st.header("📍 Route Analysis")

    if has_data(route):

        filtered = route.copy()

        col1, col2 = st.columns(2)

        if "Factory" in filtered.columns:
            factories = ["All"] + sorted(
                filtered["Factory"].dropna().unique().tolist()
            )

            selected_factory = col1.selectbox(
                "Select Factory", factories
            )

            if selected_factory != "All":
                filtered = filtered[
                    filtered["Factory"] == selected_factory
                ]

        if "State/Province" in filtered.columns:
            states = ["All"] + sorted(
                filtered["State/Province"].dropna().unique().tolist()
            )

            selected_state = col2.selectbox(
                "Select State/Province", states
            )

            if selected_state != "All":
                filtered = filtered[
                    filtered["State/Province"] == selected_state
                ]

        st.subheader("Filtered Route Data")

        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True
        )

        if not filtered.empty:

            st.subheader("Route Lead Time Comparison")

            if "Route" in filtered.columns:
                chart = filtered.nlargest(
                    15, "Average_Lead_Time"
                )

                fig = px.bar(
                    chart,
                    x="Average_Lead_Time",
                    y="Route",
                    orientation="h",
                    color="Average_Lead_Time",
                    title="15 Routes with Highest Average Lead Time",
                    template="plotly_white"
                )

                st.plotly_chart(fig, use_container_width=True)

            st.subheader("Route Efficiency")

            if "Efficiency_Score" in filtered.columns:
                fig = px.scatter(
                    filtered,
                    x="Average_Lead_Time",
                    y="Efficiency_Score",
                    size="Total_Shipments",
                    color="Factory",
                    hover_name="Route",
                    title="Lead Time vs Route Efficiency"
                )

                st.plotly_chart(fig, use_container_width=True)

        download_csv(
            filtered,
            "route_analysis_report.csv",
            "⬇ Download Route Analysis CSV"
        )

    else:
        st.warning("Route analysis data not found.")

# ==========================================
# 8. FACTORY PERFORMANCE
# ==========================================

elif page == "Factory Performance":

    st.header("🏭 Factory Performance Analytics")

    if has_data(factory):

        st.subheader("Factory Performance Table")

        st.dataframe(
            factory,
            use_container_width=True,
            hide_index=True
        )

        shipment = number(factory, "Total_Shipments")
        delayed = number(factory, "Delayed_Shipments")
        efficiency = number(factory, "Average_Efficiency")
        delay_pct = number(factory, "Delay_Percentage")

        c1, c2, c3 = st.columns(3)

        if shipment is not None:
            c1.metric(
                "Total Shipments",
                f"{shipment.sum():,.0f}"
            )

        if delayed is not None:
            c2.metric(
                "Delayed Shipments",
                f"{delayed.sum():,.0f}"
            )

        if efficiency is not None:
            c3.metric(
                "Average Efficiency",
                f"{efficiency.mean():.2f}"
            )

        st.divider()

        if "Factory" in factory.columns:

            st.subheader("Factory Efficiency Comparison")

            if efficiency is not None:

                fig = px.bar(
                    factory,
                    x="Factory",
                    y="Average_Efficiency",
                    color="Average_Efficiency",
                    text_auto=".2f",
                    title="Average Factory Efficiency",
                    template="plotly_white"
                )

                st.plotly_chart(fig, use_container_width=True)

                best = factory.loc[
                    factory["Average_Efficiency"].idxmax()
                ]

                worst = factory.loc[
                    factory["Average_Efficiency"].idxmin()
                ]

                c1, c2 = st.columns(2)

                c1.success(
                    f"Best Efficiency: {best['Factory']} "
                    f"({best['Average_Efficiency']:.2f})"
                )

                c2.warning(
                    f"Lowest Efficiency: {worst['Factory']} "
                    f"({worst['Average_Efficiency']:.2f})"
                )

            if shipment is not None and delayed is not None:

                st.subheader("Shipment Comparison")

                comparison = factory[
                    ["Factory", "Total_Shipments", "Delayed_Shipments"]
                ].melt(
                    id_vars="Factory",
                    var_name="Shipment Type",
                    value_name="Shipments"
                )

                fig = px.bar(
                    comparison,
                    x="Factory",
                    y="Shipments",
                    color="Shipment Type",
                    barmode="group",
                    title="Total vs Delayed Shipments",
                    template="plotly_white"
                )

                st.plotly_chart(fig, use_container_width=True)

            if delay_pct is not None:

                st.subheader("Factory Delay Percentage")

                fig = px.bar(
                    factory,
                    x="Factory",
                    y="Delay_Percentage",
                    color="Delay_Percentage",
                    text_auto=".2f",
                    title="Reported Factory Delay Percentage",
                    template="plotly_white"
                )

                st.plotly_chart(fig, use_container_width=True)

        download_csv(
            factory,
            "factory_performance_report.csv",
            "⬇ Download Factory Performance CSV"
        )

    else:
        st.warning("Factory performance data not found.")

# ==========================================
# 9. ROUTE BOTTLENECK ANALYSIS
# ==========================================

elif page == "Route Bottlenecks":

    st.header("⚠️ Route Bottleneck Analysis")

    if has_data(bottleneck):

        st.dataframe(
            bottleneck,
            use_container_width=True,
            hide_index=True
        )

        if "Delay_Percentage" in bottleneck.columns:

            st.subheader("Highest Delay Routes")

            worst_routes = bottleneck.nlargest(
                15, "Delay_Percentage"
            )

            fig = px.bar(
                worst_routes,
                x="Delay_Percentage",
                y="Route",
                orientation="h",
                color="Delay_Percentage",
                title="Top 15 Routes by Reported Delay Percentage",
                template="plotly_white"
            )

            st.plotly_chart(fig, use_container_width=True)

        if "Average_Lead_Time" in bottleneck.columns:

            st.subheader("Average vs Maximum Lead Time")

            chart = bottleneck.nlargest(
                15, "Average_Lead_Time"
            )

            fig = px.bar(
                chart,
                x="Route",
                y=[
                    "Average_Lead_Time",
                    "Maximum_Lead_Time"
                ],
                barmode="group",
                title="Route Lead Time Comparison",
                template="plotly_white"
            )

            st.plotly_chart(fig, use_container_width=True)

        if "Average_Efficiency" in bottleneck.columns:

            st.subheader("Route Efficiency Ranking")

            chart = bottleneck.nsmallest(
                15, "Average_Efficiency"
            )

            fig = px.bar(
                chart,
                x="Average_Efficiency",
                y="Route",
                orientation="h",
                title="15 Routes with Lowest Efficiency",
                template="plotly_white"
            )

            st.plotly_chart(fig, use_container_width=True)

        download_csv(
            bottleneck,
            "route_bottleneck_report.csv",
            "⬇ Download Bottleneck Report"
        )

    else:
        st.warning("Route bottleneck data not found.")

# ==========================================
# 10. SHIPPING MODE ANALYSIS
# ==========================================

elif page == "Shipping Mode Analysis":

    st.header("🚢 Shipping Mode Performance")

    if has_data(shipping):

        st.dataframe(
            shipping,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Shipments by Shipping Mode")

        if "Ship Mode" in shipping.columns:

            fig = px.pie(
                shipping,
                names="Ship Mode",
                values="Total_Shipments",
                hole=0.45,
                title="Shipping Mode Distribution"
            )

            st.plotly_chart(fig, use_container_width=True)

        st.subheader("Shipping Mode Lead Time")

        fig = px.bar(
            shipping,
            x="Ship Mode",
            y="Average_Lead_Time",
            color="Average_Lead_Time",
            text_auto=".2f",
            title="Average Lead Time by Shipping Mode",
            template="plotly_white"
        )

        st.plotly_chart(fig, use_container_width=True)

        if "Delay_Percentage" in shipping.columns:

            st.subheader("Shipping Mode Delay Percentage")

            fig = px.bar(
                shipping,
                x="Ship Mode",
                y="Delay_Percentage",
                color="Delay_Percentage",
                title="Reported Delay Percentage by Shipping Mode"
            )

            st.plotly_chart(fig, use_container_width=True)

        download_csv(
            shipping,
            "shipping_mode_report.csv",
            "⬇ Download Shipping Mode CSV"
        )

    else:
        st.warning("Shipping mode data not found.")

# ==========================================
# 11. LEAD TIME VALIDATION
# ==========================================

elif page == "Lead Time Validation":

    st.header("🧪 Lead Time Validation")

    if has_data(validation):

        st.metric(
            "Total Validated Records",
            f"{len(validation):,}"
        )

        if "Lead_Time_Difference" in validation.columns:

            difference = pd.to_numeric(
                validation["Lead_Time_Difference"],
                errors="coerce"
            )

            matched = (difference == 0).sum()
            mismatched = difference.notna().sum() - matched

            c1, c2 = st.columns(2)

            c1.metric("Matching Records", f"{matched:,}")
            c2.metric("Mismatched Records", f"{mismatched:,}")

            st.subheader("Validation Results")

            st.write(
                "Records where calculated and recorded lead times differ."
            )

            issues = validation[
                validation["Lead_Time_Difference"] != 0
            ]

            if issues.empty:
                st.success("No lead time mismatches found.")
            else:
                st.warning(
                    f"{len(issues):,} records require review."
                )

                st.dataframe(
                    issues.head(100),
                    use_container_width=True,
                    hide_index=True
                )

                download_csv(
                    issues,
                    "lead_time_errors.csv",
                    "⬇ Download Mismatched Records"
                )

        st.subheader("Complete Validation Data")

        st.dataframe(
            validation.head(100),
            use_container_width=True,
            hide_index=True
        )

        download_csv(
            validation,
            "lead_time_validation_report.csv",
            "⬇ Download Validation CSV"
        )

    else:
        st.warning("Lead time validation data not found.")

# ==========================================
# 12. DATA QUALITY NOTICE
# ==========================================

st.divider()

if has_data(route):

    delayed = number(route, "Delayed_Shipments")
    shipments = number(route, "Total_Shipments")

    if delayed is not None and shipments is not None:

        if (delayed > shipments).any():

            st.warning(
                "Data quality notice: Some routes report more "
                "delayed shipments than total shipments. "
                "Verify the source dataset's shipment and record "
                "definitions before interpreting delay percentages."
            )

# ==========================================
# 13. FOOTER
# ==========================================

st.divider()

st.markdown(
    """
    <div style="text-align:center;color:#64748b;">
        <h4>Nassau Candy Logistics Analytics</h4>
        Factory-to-Customer Shipping Route Efficiency Analysis
        <br>
        Developed by Lucky | Python | Pandas | Streamlit | Plotly
        <br><br>
        Data-Driven Logistics Performance Dashboard
    </div>
    """,
    unsafe_allow_html=True
)
