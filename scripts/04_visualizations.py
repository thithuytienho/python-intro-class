############################################
# -------------11/29/2026----------------- #
# Thi Thuy Tien Ho # thithuytienho@usf.edu #
#------------------------------------------#
# For research and educational use         #
# only, not for clinical decisions.        #
############################################

import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
import seaborn as sns

def generate_cyber_corporate_maps(master_df: gpd.GeoDataFrame, food_outlets: gpd.GeoDataFrame) -> None:
    print("Generating Choropleth Map...")
    plt.style.use('dark_background')
    fig, ax = plt.subplots(1, 1, figsize=(16, 9))
    
    # Plot Choropleth Map
    master_df.plot(
        column='OBESITY_CrudePrev', 
        cmap='GnBu_r', 
        linewidth=0.5, 
        ax=ax, 
        edgecolor='#1a1a1a',
        legend=True,
        legend_kwds={'label': "Adult Obesity Prevalence (%)", 'orientation': "vertical"}
    )
    
    # Overlay Food Outlets
    food_outlets.plot(ax=ax, color='#00ffcc', markersize=8, alpha=0.7, label='Food Outlets')
    
    ax.set_title("Adult Obesity Prevalence and Food Outlet Distribution in Hillsborough County", 
                 fontsize=18, fontweight='bold', color='#ffffff', pad=20)
    ax.axis('off')
    
    plt.tight_layout()
    plt.savefig('../maps/hillsborough_obesity_map.png', dpi=300, bbox_inches='tight', facecolor='#000000')

def generate_scatterplots(master_df: gpd.GeoDataFrame) -> None:
   print("Generating Scatterplots...")
   fig, axes = plt.subplots(1, 3, figsize=(16, 9))
   fig.suptitle("Predictors of Obesity Prevalence (Census Tract Level)", fontsize=18, fontweight='bold', color='#ffffff')
    
   # 1. Income vs Obesity
   sns.regplot(data=master_df, x='Median_Income', y='OBESITY_CrudePrev', ax=axes[0],
                scatter_kws={'color': '#00b3ff', 'alpha': 0.6}, line_kws={'color': '#ff0055'})
   axes[0].set_title('Median Income vs Obesity')
    
   # 2. Uninsured vs Obesity
   sns.regplot(data=master_df, x='Pct_Uninsured', y='OBESITY_CrudePrev', ax=axes[1],
                scatter_kws={'color': '#00b3ff', 'alpha': 0.6}, line_kws={'color': '#ff0055'})
   axes[1].set_title('Uninsured % vs Obesity')
    
   # 3. Food Outlets vs Obesity
   sns.regplot(data=master_df, x='Food_Outlets_1_Mile', y='OBESITY_CrudePrev', ax=axes[2],
                scatter_kws={'color': '#00b3ff', 'alpha': 0.6}, line_kws={'color': '#ff0055'})
   axes[2].set_title('Food Outlets (1-Mile) vs Obesity')
    
   for ax in axes:
        ax.grid(True, color='#333333', linestyle='--')
        
   plt.tight_layout()
   plt.savefig('../maps/obesity_scatterplots.png', dpi=300, facecolor='#000000')

if __name__ == "__main__":
    # Load Master Data and standardizing types
    master_df: gpd.GeoDataFrame = gpd.read_file("../data/master_dataset.geojson")
    if master_df['Median_Income'].dtype == object:
        master_df['Median_Income'] = master_df['Median_Income'].astype(str).str.replace(',', '').str.replace('+', '')
    master_df['Median_Income'] = pd.to_numeric(master_df['Median_Income'], errors='coerce')
    master_df['Pct_Uninsured'] = pd.to_numeric(master_df['Pct_Uninsured'], errors='coerce')
    master_df['OBESITY_CrudePrev'] = pd.to_numeric(master_df['OBESITY_CrudePrev'], errors='coerce')
    
    # Load original food outlets for mapping overlay
    food_outlets: gpd.GeoDataFrame = gpd.read_file("../data/export.geojson")
    food_outlets = food_outlets.to_crs(epsg=32617)
    
    generate_cyber_corporate_maps(master_df, food_outlets)
    generate_scatterplots(master_df)
    print("Visualizations successfully saved to the maps/ directory!")
