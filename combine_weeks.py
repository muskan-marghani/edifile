import pandas as pd
import os

# Define the file mapping
files = {
    'Week 1': 'Test5_QS_sdq.csv',
    'Week 2': 'Test2_QS_sdq.csv',
    'Week 3': 'Test4_QS_sdq.csv',
    'Week 4': 'Test3_QS_sdq.csv'
}

base_path = r'c:\Users\User\Desktop\EDI Analysis'

# Initialize an empty dataframe to hold the merged data
merged_df = None

# Columns to use for merging
merge_cols = ['product_id', 'store_id']

# Dictionary to hold frames for debugging or verification
dfs = {}

print("Starting data consolidation...")

for week_name, file_name in files.items():
    file_path = os.path.join(base_path, file_name)
    if not os.path.exists(file_path):
        print(f"Error: {file_path} not found.")
        continue
    
    print(f"Reading {week_name} from {file_name}...")
    try:
        df = pd.read_csv(file_path)
    except Exception as e:
        print(f"Error reading {file_name}: {e}")
        continue

    # Filter for 'QS' only
    if 'activity_code' in df.columns:
        df = df[df['activity_code'] == 'QS'].copy()
    else:
        print(f"Warning: 'activity_code' column missing in {file_name}. Skipping filter.")

    # Select necessary columns
    # Assuming 'quantity' and 'Price' are the names based on previous view_file
    required_cols = ['product_id', 'store_id', 'quantity', 'Price']
    
    # Check if columns exist
    missing_cols = [c for c in required_cols if c not in df.columns]
    if missing_cols:
         print(f"Error: Missing columns {missing_cols} in {file_name}. Skipping.")
         continue
         
    df_subset = df[required_cols].copy()
    
    # Rename quantity to the week name and Price to Price_<Week>
    df_subset = df_subset.rename(columns={'quantity': week_name, 'Price': f'Price_{week_name}'})
    
    dfs[week_name] = df_subset

    if merged_df is None:
        merged_df = df_subset
    else:
        # Merge with existing data
        # We use outer join to keep all product-store combinations
        merged_df = pd.merge(merged_df, df_subset, on=merge_cols, how='outer')

if merged_df is not None:
    # Handle NaN values for Sales (fill with 0)
    sales_cols = list(files.keys())
    for col in sales_cols:
        if col in merged_df.columns:
            merged_df[col] = merged_df[col].fillna(0).astype(int)
        else:
             # If a week file was missing entirely, create the column with 0s
             merged_df[col] = 0

    # Consolidate Price
    # We want a single 'Price' column. We can take the latest available price.
    # Logic: Coalesce Price_Week 4 -> Price_Week 3 -> Price_Week 2 -> Price_Week 1
    
    price_cols = [f'Price_{w}' for w in reversed(list(files.keys()))] # ['Price_Week 4', 'Price_Week 3', ...]
    
    def get_latest_price(row):
        for col in price_cols:
            if col in row and pd.notna(row[col]):
                return row[col]
        return 0 # Or None

    merged_df['Price'] = merged_df.apply(get_latest_price, axis=1)

    # Clean up intermediate price columns from the dataframe
    cols_to_drop = [c for c in merged_df.columns if c.startswith('Price_')]
    merged_df = merged_df.drop(columns=cols_to_drop)

    # Reorder columns
    final_cols = ['product_id', 'store_id'] + sales_cols + ['Price']
    merged_df = merged_df[final_cols]

    output_path = os.path.join(base_path, 'Combined_Sales_Report.csv')
    merged_df.to_csv(output_path, index=False)
    print(f"Successfully created consolidated report at: {output_path}")
    print(merged_df.head(10))
else:
    print("No data could be merged.")
