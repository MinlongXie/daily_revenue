import pandas as pd

def create_guangfa_restaurant_name_mapping():
    """
    Create mapping dictionary from guangfa restaurant names to actual restaurant names.
    
    Returns:
        dict: Mapping from guangfa names to actual restaurant names
    """
    mapping = {
        "客家班（南沙万达广场店）":"南沙万达店",
        "客家班（南沙悠方天地店）":"南沙悠方店",
        "客家班(万民城MOCITY店)":"大石万民店",
        "客家班（南沙环宇城店）":"南沙环宇城店",
        "客家班（海珠新都荟城光荟店）":"东晓南店",
        "客家班（江燕路万科里店）":"江燕万科里店",
        "客家班(芳村荔胜广百广场店)":"芳村荔胜店",
        "客家班（万国奥特莱斯店）":"海珠万国店",
        "客家班（越秀流花中心店）":"越秀流花中心店",
        "客家班（恒宝广场店）":"荔湾恒宝广场店",
        "客家班（扬滔广场店）":"陈家祠扬韬店",
        "客家班(同和金铂天地店)":"同和金铂店",
        "客家班·客家菜（万达广场店）":"清远万达店",
        "客家班（广州融创茂店）":"花都融创店",
        "客家班（嘉禾金铂天地店）":"嘉禾金铂店",
        "客家班·客家菜(顺盈时代广场店)":"清远顺盈店",
        "客家班（番禺华丰汇购物中心店）":"番禺华丰汇店",
        "客家班（天河新天地店）":"天河新天地店",
        "客家班（天河欢乐颂）": "天河欢乐颂店",

    }
    return mapping

def process_guangfa_data(file_paths):
    """Process guangfa data"""
    print("Processing guangfa data...")

    # Handle both single file and multiple files
    if isinstance(file_paths, str):
        file_paths = [file_paths]
    
    all_dfs = []
    
    # Read all Excel files
    for file_path in file_paths:
        print(f"Reading file: {file_path}")
        df = pd.read_excel(file_path)
        df = df.iloc[:-11]
        df = df.dropna(thresh=15)
        print(f"File {file_path} data shape: {df.shape}")
        all_dfs.append(df)
    
    # Combine all dataframes
    combined_df = pd.concat(all_dfs, ignore_index=True)
    print(f"Combined data shape: {combined_df.shape}")
    
    mapping = create_guangfa_restaurant_name_mapping()
    combined_df['mapped_restaurant'] = combined_df['门店名称'].map(mapping)
    
    # Filter out unmapped restaurants
    unmapped = combined_df[combined_df['mapped_restaurant'].isna()]
    if len(unmapped) > 0:
        print(f"Warning: {len(unmapped)} unmapped guangfa merchants:")
        print(unmapped['门店名称'].unique())    
    
    combined_df = combined_df.dropna(subset=['mapped_restaurant'])
      
    combined_df['交易时间'] = pd.to_datetime(combined_df['交易时间'])
    combined_df['date'] = combined_df['交易时间'].dt.date 
    
    grouped = {}
    for restaurant in combined_df['mapped_restaurant'].unique():
        restaurant_data = combined_df[combined_df['mapped_restaurant'] == restaurant]
        daily_summary = restaurant_data.groupby('date')['清算金额'].sum().reset_index()
        daily_summary.columns = ['date', 'amount']
        grouped[restaurant] = daily_summary
        print(f"guangfa {restaurant}: {daily_summary['amount'].sum():.2f}")
    
    return grouped