import pandas as pd
import numpy as np
from scipy import stats


def check_completeness(df):
    total_rows = len(df)
    results = []

    for col in df.columns:
        null_count = df[col].isnull().sum()
        if df[col].dtype == object:
            null_count += (df[col].str.strip() == '').sum()

        pct_complete = round((1-null_count / total_rows) * 100, 2)
        results.append({
            'Column': col,
            'Null Count': null_count,
            'Completeness (%)': pct_complete,
            'Status': 'OKAY!' if pct_complete >= 95 else ('Warning' if pct_complete >= 80 else 'Critical Alert!')
        })

    return pd.DataFrame(results)

def check_duplicates(df):
    total_rows = len(df)
    duplicate_rows = df.duplicated().sum()
    pct_duplicates = round((duplicate_rows / total_rows)*100, 2)

    return {
        'Total Rows': total_rows,
        'Duplicate Rows': duplicate_rows,
        'Duplicate Rate (%)': pct_duplicates,
        'Status': 'No duplicates!' if duplicate_rows==0 else f' {duplicate_rows} duplicates found'
    }


def check_outliers(df):
    results = []
    numeric_cols = df.select_dtypes(include=[np.number]).columns

    for col in numeric_cols:
        col_data = df[col].dropna()
        if len(col_data) == 0:
            continue
        
        z_scores = np.abs(stats.zscore(col_data))
        outlier_count = (z_scores > 3).sum()
        pct_outliers = round((outlier_count/len(col_data)) * 100, 2)

        results.append({
            'Column': col,
            'Outlier Count: (Z > 3)': outlier_count,
            'Outlier Rate (%)': pct_outliers,
            'Min': round(col_data.min(), 2),
            'Max': round(col_data.max(), 2),
            'Mean': round(col_data.mean(), 2),
            'Status': 'Okay!' if outlier_count == 0 else 'Review'
        })
    return pd.DataFrame(results)

def check_type_issues(df):
    results = []


    for col in df.columns:
        dtype = str(df[col].dtype)
        issue = None

        if df[col].dtype == object:
            converted = pd.to_numeric(df[col].str.strip(), errors='coerce')
            non_null_original = df[col].dropna()
            successfully_converted = converted.notna().sum()

            if len(non_null_original) > 0:
                pct_numeric  = successfully_converted/len(non_null_original)
                if pct_numeric > 0.8:
                    issue = f'Stored as string but {round(pct_numeric*100)}% of values are numeric'
        
        results.append({
            'Column': col,
            'Stored type': dtype,
            'Issue': issue if issue else ' OK'
        })

    return pd.DataFrame(results)


def calculate_quality_score(completeness_df, duplicate_info, outlier_df, type_df):
    scores = []
    avg_completeness = completeness_df['Completeness (%)'].mean()
    scores.append(avg_completeness)

    dup_score = max(0,100 - duplicate_info['Duplicate Rate (%)'])
    scores.append(dup_score)

    if not outlier_df.empty:
        avg_outlier_score = 100 - outlier_df['Outlier Rate (%)'].mean()
        scores.append(avg_outlier_score)
    
    ok_types = (type_df['Issue'] == ' OK').sum()
    type_score = (ok_types / len(type_df))*100
    scores.append(type_score)

    return round(np.mean(scores),1)




