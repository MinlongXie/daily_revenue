import pandas as pd

def create_douyin_restaurant_name_mapping():
    """
    Create mapping dictionary from Douyin restaurant names to actual restaurant names.
    
    Returns:
        dict: Mapping from Douyin names to actual restaurant names
    """
    mapping = {
        "客家班·客家菜(东莞寮步万润店)": "寮步万润店",
        "四哥柠檬酸菜鱼(万润广场店)": "寮步万润店",
        "客家班·客家菜(东莞大朗里悦里店)": "大朗里悦里店",
        "客家班·客家菜(东莞长安万科店)": "长安万科店",
        "客家班·客家菜(虎门万达店)": "虎门万达店",
        "客家班·客家菜(东莞松山湖店)": "松山湖店",
        "客家班·客家菜(长安万达店)": "长安万达店",
        "客家班·客家菜(南沙万达店)": "南沙万达店",
        "客家班·客家菜(南沙大涌店)": "南沙大涌星河店",
        "客家班·客家菜(南沙区悠方店)": "南沙悠方店",
        "客家班·客家菜(天河新天地店)": "天河新天地店",
        "客家班·客家菜(大石万民店)": "大石万民店",
        "客家班·客家菜(番禺永旺店)": "番禺永旺店",
        "客家班·客家菜(南沙环宇城店)": "南沙环宇城店",
        "客家班·客家菜(悦方城店)": "南沙悦方城店",
        "客家班·客家菜(华丰汇店)": "番禺华丰汇店",
        "德润素食(中山八路店)": "德润素食中山八店",
        "客家班·客家菜(新都荟店)": "东晓南店",
        "客家班·客家菜(海珠区万科里店)": "江燕万科里店",
        "客家班·客家菜(荔湾区荔胜广百店)": "芳村荔胜店",
        "客家班·客家菜(海珠万国奥莱店)": "海珠万国店",
        "客家班·客家菜(荔湾恒宝广场店)": "荔湾恒宝广场店",
        "客家班客家菜(扬韬广场店)": "陈家祠扬韬店",
        "客家班·客家菜(同和金铂广场店)": "同和金铂店",
        "客家班·客家菜(花都区来又来店)": "花都来又来店",
        "客家班·客家菜(清远万达店)": "清远万达店",
        "客家班·客家菜(花都融创茂店)": "花都融创店",
        "客家班·客家菜(嘉禾金铂店)": "嘉禾金铂店",
        "客家班·客家菜(清远顺盈广场店)": "清远顺盈店",
        "客家班·客家菜(天河欢乐颂店)": "天河欢乐颂店",
        "客家班·客家菜(桂城金铂中心店)": "佛山桂城金铂店",
        "客家班·客家菜(禅城新DNA店)": "佛山禅城新DNA店",
        "客家班·客家菜(大良悦然广场店)": "大良悦然店",
        "客家班·客家菜(顺德美的店)": "北滘美的店",
        "客家班·臻选客家菜(流花中心店)": "越秀流花中心店",
        "客家班客家菜(东城万达店)" : "东城万达店"
    }
    return mapping

def process_douyin_data(file_paths):
    """Process Douyin data"""
    print("Processing Douyin data...")

    # Handle both single file and multiple files
    if isinstance(file_paths, str):
        file_paths = [file_paths]
    
    all_dfs = []
    
    # Read all Excel files
    for file_path in file_paths:
        print(f"Reading file: {file_path}")
        df = pd.read_excel(file_path, sheet_name='核销明细')
        print(f"File {file_path} data shape: {df.shape}")
        all_dfs.append(df)
    
    # Combine all dataframes
    combined_df = pd.concat(all_dfs, ignore_index=True)
    print(f"Combined data shape: {combined_df.shape}")
    
    mapping = create_douyin_restaurant_name_mapping()
    combined_df['mapped_restaurant'] = combined_df['核销门店'].map(mapping)
    
    # Filter out unmapped restaurants
    unmapped = combined_df[combined_df['mapped_restaurant'].isna()]
    if len(unmapped) > 0:
        print(f"Warning: {len(unmapped)} unmapped Douyin merchants:")
        print(unmapped['核销门店'].unique())    
    
    combined_df = combined_df.dropna(subset=['mapped_restaurant'])
      
    combined_df['核销时间'] = pd.to_datetime(combined_df['核销时间'])
    combined_df['date'] = combined_df['核销时间'].dt.date
    
    # Filter for different 核销状态 (已核销 or 已撤销核销)
    succ_df = combined_df[combined_df['核销状态'] == '已核销'].copy()   
    
    grouped = {}
    for restaurant in succ_df['mapped_restaurant'].unique():
        restaurant_data = succ_df[succ_df['mapped_restaurant'] == restaurant]
        daily_summary = restaurant_data.groupby('date')['订单实收'].sum().reset_index()
        daily_summary.columns = ['date', 'amount']
        grouped[restaurant] = daily_summary
        print(f"Douyin Quan {restaurant}: {daily_summary['amount'].sum():.2f}")
    
    return grouped

def process_douyin_maidan_data(file_paths):
    """Process Douyin Maidan data"""
    print("Processing Douyin Maidan data...")

    # Handle both single file and multiple files
    if isinstance(file_paths, str):
        file_paths = [file_paths]
    
    all_dfs = []
    
    # Read all Excel files
    for file_path in file_paths:
        print(f"Reading file: {file_path}")
        df = pd.read_excel(file_path, sheet_name='买单订单')
        print(f"File {file_path} data shape: {df.shape}")
        all_dfs.append(df)
    
    # Combine all dataframes
    combined_df = pd.concat(all_dfs, ignore_index=True)
    print(f"Combined data shape: {combined_df.shape}")
    
    mapping = create_douyin_restaurant_name_mapping()
    combined_df['mapped_restaurant'] = combined_df['买单门店名称'].map(mapping)
    
    # Filter out unmapped restaurants
    unmapped = combined_df[combined_df['mapped_restaurant'].isna()]
    if len(unmapped) > 0:
        print(f"Warning: {len(unmapped)} unmapped Douyin merchants:")
        print(unmapped['买单门店名称'].unique())    
    
    combined_df = combined_df.dropna(subset=['mapped_restaurant'])
      
    combined_df['买单时间'] = pd.to_datetime(combined_df['买单时间'])
    combined_df['date'] = combined_df['买单时间'].dt.date 

    # Filter for different 订单状态 (已完成 or 已完成(有退款))
    succ_df = combined_df[combined_df['订单状态'] == '已完成'].copy()  
    
    grouped = {}
    for restaurant in succ_df['mapped_restaurant'].unique():
        restaurant_data = succ_df[succ_df['mapped_restaurant'] == restaurant]
        daily_summary = restaurant_data.groupby('date')['尾款实收'].sum().reset_index()
        daily_summary.columns = ['date', 'amount']
        grouped[restaurant] = daily_summary
        print(f"Douyin Maidan {restaurant}: {daily_summary['amount'].sum():.2f}")
    
    return grouped