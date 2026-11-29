############################################
# -------------11/29/2026----------------- #
# Thi Thuy Tien Ho # thithuytienho@usf.edu #
#------------------------------------------#
# For research and educational use         #
# only, not for clinical decisions.        #
############################################

import pandas as pd
import os


def clean_places_data(input_path: str, output_path: str) -> None:
    print("Extracting Hillsborough County obesity data...")
    df: pd.DataFrame = pd.read_excel(input_path)
    hillsborough_df: pd.DataFrame = df[(df['StateAbbr'] == 'FL') & (df['CountyName'] == 'Hillsborough')]
    columns_to_keep: list[str] = ['StateAbbr', 'CountyName', 'TractFIPS', 'TotalPopulation', 'OBESITY_CrudePrev']
    obesity_df: pd.DataFrame = hillsborough_df[columns_to_keep]
    
    obesity_df.to_csv(output_path, index=False)
    print(f"Success! Cleaned data saved to {output_path}")

if __name__ == "__main__":
    INPUT_FILE = "../data/PLACES__Census_Tract_Data.xlsx"
    OUTPUT_FILE = "../data/hillsborough_obesity_clean.csv"
    
    clean_places_data(INPUT_FILE, OUTPUT_FILE)
