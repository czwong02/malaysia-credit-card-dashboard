import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Credit Card Comparison Dashboard",
    layout="wide"
)


@st.cache_data(ttl=3600)
def load_data_from_web():
    st.info("⏳ **Fetching credit card data from RinggitPlus...**")
    st.warning("⚠️ This may take 2-5 minutes depending on your internet connection and the number of cards. Please wait and do not refresh the page.")
    
    with st.spinner("Currently scraping credit card details from RinggitPlus website..."):
        data = scrape_credit_cards()
        return pd.DataFrame(data)

@st.cache_data
def load_data_from_excel():
    with st.spinner("Loading credit card data from Excel file..."):
        try:
            return pd.read_excel("ringgitplus_credit_cards_full.xlsx", engine='openpyxl')
        except FileNotFoundError:
            st.error("Excel file 'ringgitplus_credit_cards_full.xlsx' not found!")
            return pd.DataFrame()

# -----------------------------
# Load data from Excel (default)
# -----------------------------
st.title("💳 Credit Card Comparison Dashboard")
st.markdown("Compare multiple credit cards across different aspects.")
st.info("📊 Data is loaded from Excel file (last updated: daily at 12 AM Malaysia time)")

df = load_data_from_excel()

if df.empty:
    st.error("No data available. Please check that 'ringgitplus_credit_cards_full.xlsx' exists.")
    st.stop()

st.divider()

# Make a copy for filtering
filtered_df = df.copy()

# -----------------------------
# View all cards
# -----------------------------
st.subheader("📋 All Available Credit Cards")

with st.expander("View All Credit Cards"):
    display_df = df[["Name", "Min Income", "Annual Fee", "Cashback Summary"]].copy()
    st.dataframe(display_df, use_container_width=True, height=300)

# -----------------------------
# Sidebar filters
# -----------------------------
st.sidebar.header("🔍 Filters")

min_income_filter = st.sidebar.multiselect(
    "Minimum Income",
    sorted(df["Min Income"].dropna().unique())
)

annual_fee_filter = st.sidebar.multiselect(
    "Annual Fee",
    sorted(df["Annual Fee"].dropna().unique())
)

cashback_filter = st.sidebar.text_input(
    "Filter by Cashback Keywords",
    placeholder="e.g., shopping, petrol, dining"
)

if min_income_filter:
    filtered_df = filtered_df[filtered_df["Min Income"].isin(min_income_filter)]

if annual_fee_filter:
    filtered_df = filtered_df[filtered_df["Annual Fee"].isin(annual_fee_filter)]

if cashback_filter:
    filtered_df = filtered_df[
        filtered_df["Cashback Summary"].str.contains(cashback_filter, case=False, na=False)
    ]

st.sidebar.markdown(f"**Showing {len(filtered_df)} of {len(df)} cards**")

# Reset filters button
if st.sidebar.button("Reset Filters"):
    st.rerun()

# -----------------------------
# Card selection
# -----------------------------
st.subheader("Select Credit Cards to Compare")

selected_cards = st.multiselect(
    "Choose up to 4 cards to compare",
    options=filtered_df["Name"].unique(),
    max_selections=4
)

if not selected_cards:
    st.info("👈 Select at least one credit card to begin comparison")
    st.stop()

compare_df = filtered_df[filtered_df["Name"].isin(selected_cards)]

# -----------------------------
# Aspect selection
# -----------------------------
st.subheader("Select Aspects to Compare")

aspect_map = {
    "Basic Info": ["Min Income", "Annual Fee", "Cashback Summary"],
    "Cashback Details": ["cashback"],
    "Fees": ["fees"],
    "Requirements": ["requirements"],
    "Features": ["features"],
    "Premium / Privileges": ["premium"],
    "Balance Transfer": ["balance-transfer"],
    "Easy Payment Plan": ["easy_payment_plan"],
    "Review": ["review"]
}

selected_aspects = st.multiselect(
    "Comparison Aspects",
    options=list(aspect_map.keys()),
    default=["Basic Info", "Cashback Details", "Fees"]
)

# -----------------------------
# Comparison display
# -----------------------------
for aspect in selected_aspects:
    st.markdown(f"## {aspect}")

    fields = aspect_map[aspect]
    cols = st.columns(len(selected_cards))

    for col, (_, row) in zip(cols, compare_df.iterrows()):
        with col:
            st.markdown(f"### {row['Name']}")
            st.image(row["Image URL"], width=180)

            for field in fields:
                if field in row and pd.notna(row[field]):
                    st.markdown(f"**{field.replace('_', ' ').title()}**")
                    st.write(row[field])
                else:
                    st.write("—")

    st.divider()

# -----------------------------
# Export functionality
# -----------------------------
st.subheader("📥 Export Data")

export_format = st.radio(
    "Select export format",
    ["CSV", "Excel"],
    horizontal=True
)

if st.button("Export Selected Cards"):
    export_df = compare_df.copy()
    timestamp = pd.Timestamp.now().strftime("%Y%m%d_%H%M%S")

    if export_format == "CSV":
        csv = export_df.to_csv(index=False)
        st.download_button(
            label="Download CSV",
            data=csv,
            file_name=f"credit_cards_compare_{timestamp}.csv",
            mime="text/csv"
        )
    else:
        buffer = pd.ExcelWriter("temp_export.xlsx", engine='openpyxl')
        export_df.to_excel(buffer, index=False, sheet_name='Credit Cards')
        excel_data = buffer.book
        buffer.close()

        with open("temp_export.xlsx", "rb") as f:
            st.download_button(
                label="Download Excel",
                data=f.read(),
                file_name=f"credit_cards_compare_{timestamp}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

# -----------------------------
# Raw data table
# -----------------------------
with st.expander("📄 View Selected Cards Raw Data"):
    st.dataframe(compare_df, use_container_width=True)
