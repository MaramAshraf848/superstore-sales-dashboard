
from pathlib import Path

import pandas as pd
import streamlit as st


@st.cache_data
def load_data():
    """Load the Superstore sales data from the project data folder."""
    data_path = Path(__file__).resolve().parent / "data" / "superstore_sales.csv"
    return pd.read_csv(data_path)


st.title("Superstore Sales Dashboard")

try:
    df = load_data()
except FileNotFoundError:
    st.error("Could not find data/superstore_sales.csv. Make sure the dataset is in the project's data folder.")
except Exception as error:
    st.error(f"Could not load the sales dataset: {error}")
else:
    st.write(f"Rows: {df.shape[0]:,} | Columns: {df.shape[1]:,}")

    regions = sorted(df["Region"].dropna().unique().tolist())
    categories = sorted(df["Category"].dropna().unique().tolist())
    segments = sorted(df["Segment"].dropna().unique().tolist())

    selected_regions = st.sidebar.multiselect("Region", regions, default=regions)
    selected_categories = st.sidebar.multiselect("Category", categories, default=categories)
    selected_segments = st.sidebar.multiselect("Segment", segments, default=segments)

    has_empty_selection = any(
        not selection
        for selection in (selected_regions, selected_categories, selected_segments)
    )

    if has_empty_selection:
        filtered_df = df.iloc[0:0]
    else:
        filtered_df = df[
            df["Region"].isin(selected_regions)
            & df["Category"].isin(selected_categories)
            & df["Segment"].isin(selected_segments)
        ]

    if filtered_df.empty:
        message = (
            "Select at least one option in each filter to display the data preview."
            if has_empty_selection
            else "No rows match the selected filters. Adjust your selections to see the data preview."
        )
        st.info(message)
    else:
        total_sales = filtered_df["Sales"].sum()
        total_orders = filtered_df["Order ID"].nunique()
        total_customers = filtered_df["Customer ID"].nunique()
        average_sales_per_order = total_sales / total_orders
    filtered_df["Order Date"] = pd.to_datetime(
        filtered_df["Order Date"], format="mixed", dayfirst=True
    )
    current_year = filtered_df["Order Date"].dt.year.max()
    current_sales = filtered_df.loc[
        filtered_df["Order Date"].dt.year == current_year, "Sales"
    ].sum()
    previous_sales = filtered_df.loc[
        filtered_df["Order Date"].dt.year == current_year - 1, "Sales"
    ].sum()

    sales_delta = (
        ((current_sales - previous_sales) / previous_sales) * 100
        if previous_sales else None
    )

    metric_columns = st.columns(4)
    metric_columns[0].metric(
    "Total Sales",
    f"${total_sales:,.2f}",
    f"{sales_delta:+.1f}%" if sales_delta is not None else "No comparison"
)
    metric_columns[1].metric("Total Orders", f"{total_orders:,}")
    metric_columns[2].metric("Total Customers", f"{total_customers:,}")
    metric_columns[3].metric("Average Sales per Order", f"${average_sales_per_order:,.2f}")

    st.dataframe(filtered_df.head(10))
    st.subheader("Sales Trend")

    filtered_df["Order Date"] = pd.to_datetime(filtered_df["Order Date"], format="mixed", dayfirst=True)
    sales_trend = (
        filtered_df.groupby(filtered_df["Order Date"].dt.to_period("M"))["Sales"]
        .sum()
        .reset_index()
    )
    sales_trend["Order Date"] = sales_trend["Order Date"].astype(str)

    st.line_chart(sales_trend.set_index("Order Date")["Sales"])
    st.subheader("Sales by Category")

    category_sales = (
        filtered_df.groupby("Category")["Sales"]
        .sum()
        .reset_index()
    )

    st.bar_chart(category_sales, x="Category", y="Sales")
    
    st.subheader("Sales by Region")

    region_sales = (
        filtered_df.groupby("Region")["Sales"]
        .sum()
        .reset_index()
    )

    st.bar_chart(region_sales, x="Region", y="Sales")
    st.subheader("Sales Insight")

    best_category = category_sales.loc[
        category_sales["Sales"].idxmax(), "Category"
    ]

    st.info(f"The highest sales category is {best_category}.")

    st.subheader("Download Filtered Data")

    csv = filtered_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download CSV",
        data=csv,
        file_name="filtered_sales.csv",
        mime="text/csv",
        )