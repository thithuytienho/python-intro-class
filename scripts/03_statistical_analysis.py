############################################
# -------------11/29/2026----------------- #
# Thi Thuy Tien Ho # thithuytienho@usf.edu #
#------------------------------------------#
# For research and educational use         #
# only, not for clinical decisions.        #
############################################

import pandas as pd
import geopandas as gpd
import statsmodels.api as sm
from statsmodels.stats.outliers_influence import variance_inflation_factor
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Tuple

def clean_data_types(df: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    if df['Median_Income'].dtype == object:
        df['Median_Income'] = df['Median_Income'].astype(str).str.replace(',', '').str.replace('+', '')
    if df['Pct_Uninsured'].dtype == object:
        df['Pct_Uninsured'] = df['Pct_Uninsured'].astype(str).str.replace('%', '')
        
    df['Median_Income'] = pd.to_numeric(df['Median_Income'], errors='coerce')
    df['Pct_Uninsured'] = pd.to_numeric(df['Pct_Uninsured'], errors='coerce')
    df['OBESITY_CrudePrev'] = pd.to_numeric(df['OBESITY_CrudePrev'], errors='coerce')
    
    df_clean = df.dropna(subset=['Median_Income', 'Pct_Uninsured', 'OBESITY_CrudePrev'])
    return df_clean

def run_regression(df: gpd.GeoDataFrame, food_col: str, title: str) -> Tuple[sm.regression.linear_model.RegressionResultsWrapper, pd.DataFrame]:
    print(f"\n{'='*50}\n{title}\n{'='*50}")
    X = df[['Median_Income', 'Pct_Uninsured', food_col]]
    X = sm.add_constant(X)
    y = df['OBESITY_CrudePrev']
    
    model = sm.OLS(y, X).fit()
    print(model.summary().tables[0])
    print(model.summary().tables[1])
    return model, X

def check_diagnostics(model: sm.regression.linear_model.RegressionResultsWrapper, X: pd.DataFrame) -> None:
    print("\n--- Variance Inflation Factors ---")
    vif_data = pd.DataFrame()
    vif_data["Variable"] = X.columns
    vif_data["VIF"] = [variance_inflation_factor(X.values, i) for i in range(X.shape[1])]
    print(vif_data)
    
    # Generate Diagnostic Plots
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    sns.histplot(model.resid, kde=True, ax=axes[0], color='blue')
    axes[0].set_title('Residual Normality Check')
    axes[0].set_xlabel('Residuals')
    
    sns.scatterplot(x=model.fittedvalues, y=model.resid, ax=axes[1], color='red', alpha=0.6)
    axes[1].axhline(0, color='black', linestyle='--')
    axes[1].set_title('Homoscedasticity Check')
    axes[1].set_xlabel('Fitted Obesity Prevalence')
    axes[1].set_ylabel('Residuals')
    
    plt.tight_layout()
    plt.savefig('../maps/diagnostic_plots.png', dpi=300)
    print("\nDiagnostic plots saved to maps/diagnostic_plots.png")

if __name__ == "__main__":
    master_df: gpd.GeoDataFrame = gpd.read_file("../data/master_dataset.geojson")
    stats_df = clean_data_types(master_df)
    
    # 1. Descriptive Stats & Correlations
    variables = ['OBESITY_CrudePrev', 'Median_Income', 'Pct_Uninsured', 'Food_Outlets_1_Mile']
    print("\n--- DESCRIPTIVE STATISTICS ---")
    print(stats_df[variables].describe().round(2))
    print("\n--- CORRELATION MATRIX ---")
    print(stats_df[variables].corr(method='pearson').round(3))
    
    # 2. Regressions & Sensitivity Analysis
    model_1m, X_1m = run_regression(stats_df, 'Food_Outlets_1_Mile', "PRIMARY MODEL: 1-MILE BUFFER")
    run_regression(stats_df, 'Food_Outlets_05_Mile', "SENSITIVITY ANALYSIS: 0.5-MILE BUFFER")
    run_regression(stats_df, 'Food_Outlets_2_Mile', "SENSITIVITY ANALYSIS: 2.0-MILE BUFFER")
    
    # 3. Run Diagnostics on Primary Model
    check_diagnostics(model_1m, X_1m)
