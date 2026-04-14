import pandas as pd

def create_unionpay_restaurant_name_mapping():
    """
    Create mapping dictionary from UnionPay merchant names to actual restaurant names.
    
    Returns:
        dict: Mapping from UnionPay merchant names to actual restaurant names
    """
    mapping = {
        "104448858124980": "番禺华丰汇店",

    }
    return mapping

def process_unionpay_data_hfh(file_paths):
    """Process UnionPay payment data"""
    print("Processing UnionPay payment data...")

    # Handle both single file and multiple files
    if isinstance(file_paths, str):
        file_paths = [file_paths]
    
    all_dfs = []
    
    # Read all Excel files
    for file_path in file_paths:
        print(f"Reading file: {file_path}")
        df = pd.read_excel(file_path, skiprows=1)
        print(f"File {file_path} data shape: {df.shape}")
        all_dfs.append(df)
    
    # Combine all dataframes
    combined_df = pd.concat(all_dfs, ignore_index=True)
    print(f"Combined data shape: {combined_df.shape}")

    # Filter for successful transactions (消费, excluding 消费撤消), don't need to filte (08/21/2025)
    succ_df = combined_df.copy()
    
    succ_df['商户号'] = succ_df['商户号'].astype('string')
    mapping = create_unionpay_restaurant_name_mapping()
    succ_df['mapped_restaurant'] = succ_df['商户号'].map(mapping)
    
    # Filter out unmapped restaurants
    unmapped = succ_df[succ_df['mapped_restaurant'].isna()]
    if len(unmapped) > 0:
        print(f"Warning: {len(unmapped)} unmapped UnionPay merchants:")
        print(unmapped['商户号'].unique())
    
    succ_df = succ_df.dropna(subset=['mapped_restaurant'])
    
    succ_df['交易日期'] = succ_df['交易日期'].astype('string')
    succ_df['交易日期'] = pd.to_datetime(succ_df['交易日期'])
    succ_df['date'] = succ_df['交易日期'].dt.date
    
    grouped = {}
    for restaurant in succ_df['mapped_restaurant'].unique():
        restaurant_data = succ_df[succ_df['mapped_restaurant'] == restaurant]
        daily_summary = restaurant_data.groupby('date')['交易金额'].sum().reset_index()
        daily_summary.columns = ['date', 'amount']
        grouped[restaurant] = daily_summary
        print(f"UnionPay {restaurant}: {daily_summary['amount'].sum():.2f}")
    
    return grouped