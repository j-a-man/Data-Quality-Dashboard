import streamlit as st
import pandas as pd
from checks import (
    check_completeness,
    check_duplicates,
    check_outliers,
    check_type_issues,
    calculate_quality_score
)

st.set_page_config(
    page_title="Data Quality Dashboard",
    page_icon="🔍", 
    layout = "wide"
)

st.title("Data Quality Dashboard")
st.markdown("Upload a CSV file to automatically audit its data quality across completeness, duplicates, outliers, and type consistency.")
st.divider()

uploaded_file = st.file_uploader("Upload a CSV file", type=["csv"])

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
    st.success(f"File loaded: **{uploaded_file.name} - {len(df):,} rows x {len(df.columns)} columns"  )


    completeness_df = check_completeness(df)
    duplicate_info = check_duplicates(df)
    outlier_df = check_outliers(df)
    print(outlier_df.columns.tolist())
    type_df = check_type_issues(df)
    quality_score = calculate_quality_score(completeness_df, duplicate_info, outlier_df, type_df)

    st.subheader("Overall Data Quality Score")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Quality Score", f"{quality_score}/100")
    with col2:
        avg_copmleteness = round(completeness_df['Completeness (%)'].mean(), 1)
        st.metric("Avg Completeness", f"{avg_copmleteness}%")
    with col3:
        st.metric("Duplicate Rows", duplicate_info['Duplicate Rows'])
    with col4:
        total_outliers = outlier_df['Outlier Count: (Z > 3)'].sum() if not outlier_df.empty else 0
        st.metric("Total Outliers Flagged", int(total_outliers))

    st.divider()

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Completeness", "Duplicates", "Outliers", "Tyle Issues", "Raw Data Preview"
    ])

    with tab1:
        st.subheader("Completeness by Column")
        st.markdown("Flags columns with high rates of missing or empty values.")

        def color_completeness(val):
            if isinstance(val, float):
                if val < 80:
                    return 'background-color: #ffcccc'
                elif val < 95:
                    return 'background-color: #fff3cc'
            return ''
        styled = completeness_df.style.map(color_completeness, subset=['Completeness (%)'])
        st.dataframe(styled, use_container_width=True)

    with tab2:
        st.subheader("Duplicate Row Analysis")
        st.markdown("Checks for fully identical rows across all columns.")

        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total Rows", duplicate_info['Total Rows'])
            st.metric("Duplicaet Rows", duplicate_info['Duplicate Rows'])
        with col2:
            st.metric("Duplicate Rate", f"{duplicate_info['Duplicate Rate (%)']}%")
            st.info(duplicate_info['Status'])
        
        if duplicate_info['Duplicate Rows'] > 0:
            st.markdown("**Duplicate Rows:**")
            st.dataframe(df[df.duplicated()], use_container_width=True)

    with tab3:
        st.subheader("Outlier Detection (Z-Score Method)")
        st.markdown("Flags numeric values more than 3 standard deviations from the column mean.")

        if outlier_df.empty:
            st.info("No numneric columns found for outlier analysis.")
        else:
            st.dataframe(outlier_df, use_container_width=True)
    with tab4:
        st.subheader("Data Type Consistency")
        st.markdown("Checeks if columns are stored in the correct data type.")
        st.dataframe(type_df, use_container_width=True)

    with tab5:
        st.subheader("Raw Data Preview")
        st.dataframe(df.head(100), use_container_width=True)