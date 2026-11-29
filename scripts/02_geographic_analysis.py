############################################
# -------------11/29/2026----------------- #
# Thi Thuy Tien Ho # thithuytienho@usf.edu #
#------------------------------------------#
# For research and educational use         #
# only, not for clinical decisions.        #
############################################

import pandas as pd
import geopandas as gpd
from typing import Tuple

def load_and_merge_data() -> Tuple[gpd.GeoDataFrame, gpd.GeoDataFrame]:
    print("Loading data...")
    # 1. Load Map & Calculate Centroids
    tracts: gpd.GeoDataFrame = gpd.read_file("../data/tl_2023_12_tract/tl_2023_12_tract.shp")
    hillsborough_map: gpd.GeoDataFrame = tracts[(tracts['STATEFP'] == '12') & (tracts['COUNTYFP'] == '057')].copy()
    hillsborough_map = hillsborough_map.to_crs(epsg=32617)
    hillsborough_map['centroid'] = hillsborough_map.geometry.centroid
    hillsborough_map['GEOID'] = hillsborough_map['GEOID'].astype(str)
    
    # 2. Load and Clean ACS Data
    acs_df: pd.DataFrame = pd.read_excel("../data/DP03.xlsx", header=1)
    acs_filtered = acs_df[[
        'Geography', 
        'Estimate!!INCOME AND BENEFITS (IN 2023 INFLATION-ADJUSTED DOLLARS)!!Total households!!Median household income (dollars)', 
        'Percent!!HEALTH INSURANCE COVERAGE!!Civilian noninstitutionalized population!!No health insurance coverage'
    ]].copy()
    
    acs_filtered = acs_filtered.rename(columns={
        'Estimate!!INCOME AND BENEFITS (IN 2023 INFLATION-ADJUSTED DOLLARS)!!Total households!!Median household income (dollars)': 'Median_Income',
        'Percent!!HEALTH INSURANCE COVERAGE!!Civilian noninstitutionalized population!!No health insurance coverage': 'Pct_Uninsured'
    })
    acs_filtered['TractFIPS'] = acs_filtered['Geography'].str.split('US').str[1]
    
    # 3. Load PLACES Data
    obesity_df: pd.DataFrame = pd.read_csv("../data/hillsborough_obesity_clean.csv")
    obesity_df['TractFIPS'] = obesity_df['TractFIPS'].astype(str).str.zfill(11)
    
    # 4. Load Food Outlets
    food_outlets: gpd.GeoDataFrame = gpd.read_file("../data/export.geojson")
    food_outlets = food_outlets.to_crs(epsg=32617)
    
    # Merge Datasets
    master_df = hillsborough_map.merge(obesity_df, left_on='GEOID', right_on='TractFIPS', how='inner')
    master_df = master_df.merge(acs_filtered, on='TractFIPS', how='inner')
    
    return master_df, food_outlets

def perform_spatial_buffers(master_df: gpd.GeoDataFrame, food_outlets: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    print("Calculating spatial buffers and counting food outlets...")
    buffer_1_mile = 1609.34
    
    # Generate spatial buffers around centroids
    buffers_1m = gpd.GeoDataFrame(master_df[['TractFIPS']], geometry=master_df['centroid'].buffer(buffer_1_mile), crs=master_df.crs)
    buffers_05m = gpd.GeoDataFrame(master_df[['TractFIPS']], geometry=master_df['centroid'].buffer(buffer_1_mile / 2), crs=master_df.crs)
    buffers_2m = gpd.GeoDataFrame(master_df[['TractFIPS']], geometry=master_df['centroid'].buffer(buffer_1_mile * 2), crs=master_df.crs)

    # Perform Spatial Joins
    count_1m = gpd.sjoin(food_outlets, buffers_1m, how='inner', predicate='intersects').groupby('TractFIPS').size().reset_index(name='Food_Outlets_1_Mile')
    count_05m = gpd.sjoin(food_outlets, buffers_05m, how='inner', predicate='intersects').groupby('TractFIPS').size().reset_index(name='Food_Outlets_05_Mile')
    count_2m = gpd.sjoin(food_outlets, buffers_2m, how='inner', predicate='intersects').groupby('TractFIPS').size().reset_index(name='Food_Outlets_2_Mile')
    
    # Attach counts back to the master dataset
    master_df = master_df.merge(count_1m, on='TractFIPS', how='left')
    master_df = master_df.merge(count_05m, on='TractFIPS', how='left')
    master_df = master_df.merge(count_2m, on='TractFIPS', how='left')
    
    # Fill NaN values with 0
    master_df.fillna({'Food_Outlets_1_Mile': 0, 'Food_Outlets_05_Mile': 0, 'Food_Outlets_2_Mile': 0}, inplace=True)
    
    return master_df

if __name__ == "__main__":
    merged_data, outlets = load_and_merge_data()
    final_master_df = perform_spatial_buffers(merged_data, outlets)
    final_master_df = final_master_df.drop(columns=['centroid'])
    
    output_path = "../data/master_dataset.geojson"
    final_master_df.to_file(output_path, driver="GeoJSON")
    print(f"Master dataset successfully compiled and saved to {output_path}!")
