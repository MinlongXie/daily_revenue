import pandas as pd

def create_meituan_restaurant_name_mapping():
    """
    Create mapping dictionary from Meituan restaurant names to actual restaurant names.
    
    Returns:
        dict: Mapping from Meituan names to actual restaurant names
    """
    mapping = {
        "东莞市_客家班·客家菜（寮步万润店）": "寮步万润店",
        "东莞市_四哥柠檬酸菜鱼（万润广场店）": "寮步万润店",
        "东莞市_客家班·客家菜（大朗里悦里店）": "大朗里悦里店",
        "东莞市_客家班·客家菜（长安万科店）": "长安万科店",
        "东莞市_客家班·客家菜（虎门万达店）": "虎门万达店",
        "东莞市_客家班·客家菜（松山湖店）": "松山湖店",
        "东莞市_客家班·客家菜（长安万达店）": "长安万达店",
        "广州市_客家班·客家菜（南沙万达店）": "南沙万达店",
        "广州市_客家班·客家菜（南沙大涌店）": "南沙大涌星河店",
        "广州市_客家班·客家菜（南沙悠方店）": "南沙悠方店",
        "广州市_客家班·客家菜（天河新天地店）": "天河新天地店",
        "广州市_客家班·客家菜（大石万民城店）": "大石万民店",
        "广州市_客家班·客家菜（番禺永旺店）": "番禺永旺店",
        "广州市_客家班·客家菜（南沙环宇城店）": "南沙环宇城店",
        "广州市_客家班·客家菜（悦方城店）": "南沙悦方城店",
        "广州市_客家班·客家菜（番禺华丰汇店）": "番禺华丰汇店",
        "广州市_客家班·客家菜（东晓南店）": "东晓南店",
        "广州市_客家班·客家菜（江燕路万科里店）": "江燕万科里店",
        "广州市_客家班·客家菜（芳村荔胜店）": "芳村荔胜店",
        "广州市_客家班·客家菜（海珠万国店）": "海珠万国店",
        "广州市_客家班·臻选客家菜（流花店）": "越秀流花中心店",
        "广州市_客家班·客家菜（恒宝广场店）": "荔湾恒宝广场店",
        "广州市_客家班·客家菜（陈家祠扬韬广场店）": "陈家祠扬韬店",
        "广州市_客家班·客家菜（同和金铂店）": "同和金铂店",
        "广州市_好客之家（均禾店）": "均禾店",
        "广州市_客家班·客家菜（花都来又来店）": "花都来又来店",
        "清远市_客家班·客家菜（清远清城万达店）": "清远万达店",
        "广州市_客家班·客家菜（花都融创店）": "花都融创店",
        "广州市_客家班·客家菜（嘉禾金铂店）": "嘉禾金铂店",
        "清远市_客家班·客家菜（清远顺盈店）": "清远顺盈店",
        "广州市_客家班·客家菜（天河欢乐颂店）": "天河欢乐颂店",
        "佛山市_客家班·客家菜（桂城金铂中心店）": "佛山桂城金铂店",
        "佛山市_客家班·客家菜（禅城新DNA店）": "佛山禅城新DNA店",
        "佛山市_客家班·客家菜（大良悦然广场店）": "大良悦然店",
        "佛山市_客家班·客家菜（北滘美的店）": "北滘美的店",
        "广州市_德润素食·素食自助（中山八路店）" : "德润素食中山八店",
        "东莞市_客家班·客家菜（东城万达店）" : "东城万达店",
        "广州市_客家班·客家菜（嘉禾金铂中心店）" : "嘉禾金铂店",
    }
    return mapping

def process_meituan_pay_data(file_path):
    """Process Meituan pay data"""
    print("Processing Meituan pay data...")
    
    df = pd.read_excel(file_path, sheet_name='收益明细', skiprows=3)
    mapping = create_meituan_restaurant_name_mapping()
    df['mapped_restaurant'] = df['美团门店名称'].map(mapping)
    
    # Filter out unmapped restaurants
    unmapped = df[df['mapped_restaurant'].isna()]
    if len(unmapped) > 0:
        print(f"Warning: {len(unmapped)} unmapped Meitaun_pay merchants:")
        print(unmapped['美团门店名称'].unique())   

    df = df.dropna(subset=['mapped_restaurant'])
    
    df['消费时间'] = pd.to_datetime(df['消费时间'])
    df['date'] = df['消费时间'].dt.date
    
    df['net_amount'] = (
        pd.to_numeric(df['消费金额'], errors='coerce').fillna(0) - 
        pd.to_numeric(df['优惠抵扣金额（=代金券抵扣+买单折扣/满减+券包抵扣+预定定金抵扣+菜品优惠）'], errors='coerce').fillna(0) - 
        pd.to_numeric(df['商家承担退款'], errors='coerce').fillna(0)
    )
    
    grouped = {}
    for restaurant in df['mapped_restaurant'].unique():
        restaurant_data = df[df['mapped_restaurant'] == restaurant]
        daily_summary = restaurant_data.groupby('date')['net_amount'].sum().reset_index()
        daily_summary.columns = ['date', 'amount']
        grouped[restaurant] = daily_summary
        print(f"Meituan pay {restaurant}: {daily_summary['amount'].sum():.2f}")
    
    return grouped

def process_meituan_groupbuy_data(file_paths):
    """Process Meituan group buying data"""
    print("Processing Meituan group buying data...")
    
    # Handle both single file and multiple files
    if isinstance(file_paths, str):
        file_paths = [file_paths]
    
    all_dfs = []
    
    # Read all Excel files
    for file_path in file_paths:
        print(f"Reading file: {file_path}")
        df = pd.read_excel(file_path, sheet_name='收益明细')
        print(f"File {file_path} data shape: {df.shape}")
        all_dfs.append(df)
    
    # Combine all dataframes
    combined_df = pd.concat(all_dfs, ignore_index=True)
    print(f"Combined data shape: {combined_df.shape}")
    
    mapping = create_meituan_restaurant_name_mapping()
    combined_df['mapped_restaurant'] = combined_df['美团门店名称'].map(mapping)
    
    # Filter out unmapped restaurants
    unmapped = combined_df[combined_df['mapped_restaurant'].isna()]
    if len(unmapped) > 0:
        print(f"Warning: {len(unmapped)} unmapped Meitaun_groupbuy merchants:")
        print(unmapped['美团门店名称'].unique())   

    combined_df = combined_df.dropna(subset=['mapped_restaurant'])
    
    combined_df['收益时间'] = pd.to_datetime(combined_df['收益时间'])
    combined_df['date'] = combined_df['收益时间'].dt.date
    
    combined_df['net_amount'] = (
        pd.to_numeric(combined_df['售价（美团售价）'], errors='coerce').fillna(0) - 
        pd.to_numeric(combined_df['商家承担促销费-随单抵扣'], errors='coerce').fillna(0) -
        pd.to_numeric(combined_df['商家承担促销费-营销账户余额抵扣'], errors='coerce').fillna(0)
        
    )
    
    grouped = {}
    for restaurant in combined_df['mapped_restaurant'].unique():
        restaurant_data = combined_df[combined_df['mapped_restaurant'] == restaurant]
        daily_summary = restaurant_data.groupby('date')['net_amount'].sum().reset_index()
        daily_summary.columns = ['date', 'amount']
        grouped[restaurant] = daily_summary
        print(f"Meituan groupbuy {restaurant}: {daily_summary['amount'].sum():.2f}")
    
    return grouped