import pandas as pd
def readcsv(dataset,path):
    if dataset=='Campaign':
        df=pd.read_csv(path,sep='|',header=None)
        column_path='/Users/gloria/2024/2024-11/dataset-raw/campaign/indiv_header_file.csv'
        columns_df = pd.read_csv(column_path, sep=',',header=None) 
        columns = columns_df.iloc[0,:].tolist()
        print(columns)
        df.columns = columns
    else:
        df = pd.read_csv(path)
        if(dataset=='DMV'):
            df['Reg Valid Date'] = pd.to_datetime(df['Reg Valid Date'], format='%m/%d/%Y')
            df['Reg Expiration Date'] = pd.to_datetime(df['Reg Expiration Date'], format='%m/%d/%Y')
    return df
  

import numpy as np

def fillna_with_unique_values(df):
    for column in df.columns:
        dtype = df[column].dtype
        
        if pd.api.types.is_numeric_dtype(dtype):
            fill_value = df[column].max() + 1 if pd.notna(df[column].max()) else 0
        elif pd.api.types.is_datetime64_any_dtype(dtype):
            fill_value = df[column].max() + pd.Timedelta(days=1) if pd.notna(df[column].max()) else pd.Timestamp('2100-01-01')
        elif pd.api.types.is_categorical_dtype(dtype):
            new_category = 'UNIQUE_FILL_VALUE'
            if new_category not in df[column].cat.categories:
                df[column] = df[column].cat.add_categories(new_category)
            fill_value = new_category
        else:
            fill_value = 'UNIQUE_FILL_VALUE'

        df[column] = df[column].fillna(fill_value)

    return df

