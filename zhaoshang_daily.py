import pandas as pd

def create_zhaoshang_restaurant_name_mapping():
    """
    Create mapping dictionary from Zhaoshang restaurant names to actual restaurant names.
    
    Returns:
        dict: Mapping from Zhaoshang names to actual restaurant names
    """
    mapping = {
        "客家班(南沙万达店)":"南沙万达店",
        "客家班(南沙大涌店)":"南沙大涌星河店",
        "客家班(南沙悠方店)":"南沙悠方店",
        "客家班(天河新天地店)":"天河新天地店",
        "客家班(大石店)":"大石万民店",
        "客家班(番禺永旺店)":"番禺永旺店",
        "客家班(南沙环宇城店)":"南沙环宇城店",
        "客家班(南沙悦方城店)":"南沙悦方城店",
        "客家班(华丰汇店)":"番禺华丰汇店",
        "客家班(东晓南店)":"东晓南店",
        "客家班(万科里店)":"江燕万科里店",
        "客家班(荔胜店)":"芳村荔胜店",
        "客家班(海珠万国店)":"海珠万国店",
        "客家班(流花展贸店)":"越秀流花中心店",
        "客家班(恒宝广场店)":"荔湾恒宝广场店",
        "客家班(陈家祠扬韬店)":"陈家祠扬韬店",
        "客家班(同和金铂店)":"同和金铂店",
        "客家班(花都来又来店)":"花都来又来店",
        "客家班(花都融创茂店)":"花都融创店",
        "客家班(嘉禾金铂天地店)":"嘉禾金铂店",
        "客家班(天河欢乐颂店)":"天河欢乐颂店",
        "客家班（桂城金铂中心店）":"佛山桂城金铂店",
        "客家班（佛山金铂中心店）":"佛山桂城金铂店",
        "客家班（新DNA店）":"佛山禅城新DNA店",
        "客家班（新DNA购物中心店）":"佛山禅城新DNA店",
        "客家班（大良悦然店）":"大良悦然店",
        "客家班·客家菜(大朗里悦里店)":"大朗里悦里店",
        "客家班·客家菜(长安万达店)":"长安万达店",
        "客家班·客家菜(松山湖店)":"松山湖店",
        "客家班·客家菜(长安万科店)":"长安万科店",
        "客家班（北滘悦然广场店）":"北滘美的店",
        "客家班·客家菜(虎门万达店)":"虎门万达店",
        "客家班·客家菜(寮步万润店)":"寮步万润店",
        "客家班(东城万达店)":"东城万达店",
    }
    return mapping

def process_zhaoshang_data(file_paths):
    """Process zhaoshang payment data"""
    print("Processing zhaoshang payment data...")
    
    # Handle both single file and multiple files
    if isinstance(file_paths, str):
        file_paths = [file_paths]
    
    all_dfs = []
    
    # Read all Excel files
    for file_path in file_paths:
        print(f"Reading file: {file_path}")
        df = pd.read_excel(file_path, sheet_name='一招过订单明细')
        print(f"File {file_path} data shape: {df.shape}")
        all_dfs.append(df)
    
    # Combine all dataframes
    combined_df = pd.concat(all_dfs, ignore_index=True)
    print(f"Combined data shape: {combined_df.shape}")
    
    # Filter for different payment status (成功 / 整单退款)
    zhaoshang_df = combined_df[combined_df['订单状态'] == '成功'].copy()
    
    mapping = create_zhaoshang_restaurant_name_mapping()
    zhaoshang_df['mapped_restaurant'] = zhaoshang_df['门店名称'].map(mapping)
    
    # Filter out unmapped restaurants
    unmapped = zhaoshang_df[zhaoshang_df['mapped_restaurant'].isna()]
    if len(unmapped) > 0:
        print(f"Warning: {len(unmapped)} unmapped zhaoshang merchants:")
        print(unmapped['门店名称'].unique())    
    
    zhaoshang_df = zhaoshang_df.dropna(subset=['mapped_restaurant'])
    
    zhaoshang_df['买单时间'] = pd.to_datetime(zhaoshang_df['买单时间'])
    zhaoshang_df['date'] = zhaoshang_df['买单时间'].dt.date
    
    grouped = {}
    for restaurant in zhaoshang_df['mapped_restaurant'].unique():
        restaurant_data = zhaoshang_df[zhaoshang_df['mapped_restaurant'] == restaurant]
        daily_summary = restaurant_data.groupby('date')['商家实收'].sum().reset_index()
        daily_summary.columns = ['date', 'amount']
        grouped[restaurant] = daily_summary
        print(f"zhaoshang {restaurant}: {daily_summary['amount'].sum():.2f}")
    
    return grouped