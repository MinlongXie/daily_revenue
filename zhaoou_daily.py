import pandas as pd
import chardet

def create_zhaoou_restaurant_name_mapping():
    """
    Create mapping dictionary from zhaoou restaurant names to actual restaurant names.
    
    Returns:
        dict: Mapping from zhaoou names to actual restaurant names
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
        "客家班（新DNA店）":"佛山禅城新DNA店",
        "客家班（大良悦然店）":"大良悦然店",
        "客家班（北滘悦然广场店）":"北滘美的店",
        "德润素食中山八店":"德润素食中山八店",
        "客家班·客家菜(长安万科店)" : "长安万科店",
        "客家班·客家菜(虎门万达店)" : "虎门万达店",
        "客家班·客家菜(长安万达店)" : "长安万达店",
        
    }
    return mapping

def process_zhaoou_data(file_paths):
    """Process zhaoou payment data"""
    print("Processing zhaoou payment data...")
    
    # Handle both single file and multiple files
    if isinstance(file_paths, str):
        file_paths = [file_paths]
    
    all_dfs = []
    
    # Read all Excel files
    for i, file_path in enumerate(file_paths):
        print(f"Reading file: {file_path}")
        df = pd.read_excel(file_path, sheet_name='验码明细记录', skiprows=1, header=0)
        if i == 0:
            print("处理“德润素食门店数据统计”表格格式...")
            
            # Add two column in the front
            df.insert(0, '门店号', '001')
            df.insert(1, '门店名称', '德润素食中山八店')
            # Remove one useless column
            df = df.drop(columns=['客户购买金额'], errors = 'ignore')
        print(f"File {file_path} data shape: {df.shape}")
        all_dfs.append(df)
    
    # Combine all dataframes
    combined_df = pd.concat(all_dfs, ignore_index=True)
    zhaoou_df = combined_df[combined_df['验证方式'] != '一招过'].copy() 
    print(f"Combined data shape: {zhaoou_df.shape}")
    
    # # reading excel file
    # file_path = file_paths[0]
    # file_path_gz = file_paths[1]
    # file_path_dg = file_paths[2]
    # df = pd.read_excel(file_path, sheet_name='验码明细记录', skiprows=1, header=0)
    # df_gz = pd.read_excel(file_path_gz, sheet_name='验码明细记录', skiprows=1, header=0)
    # df_dg = pd.read_excel(file_path_dg, sheet_name='验码明细记录', skiprows=1, header=0)
    
    # # Detect encoding for GZ(csv)
    # with open(file_path, 'rb') as f:
    #     result = chardet.detect(f.read())
    #     encoding = result['encoding']
        
    # print(f"Detected encoding: {encoding}")

    # # Read with detected encoding for GZ
    # df_gz = pd.read_csv(file_path_gz, encoding=encoding)
    
    # print(f"File {file_path} data shape: {df.shape}")
    # print(f"File {file_path_gz} data shape: {df_gz.shape}")
    # print(f"File {file_path_dg} data shape: {df_dg.shape}")
    # Filter for different 商品名称 (客家班·筒骨洪湖莲藕煲一份(单品))
    # LO_df_gz = df_gz[df_gz['商品名称'] == '客家班·筒骨洪湖莲藕煲一份(单品)'].copy()
    # nmc_df_gz = df_gz[df_gz['商品名称'] == '客家班冷萃鸭屎香柠檬茶一杯(单品)'].copy()        
    # df_gz_cl = df_gz[df_gz['验证方式'] != '一招过'].copy() 

    # df['门店名称'] = '德润素食中山八店'
    
    # all_dfs = [df, df_gz_cl, df_dg]
    # # Combine all dataframes
    # zhaoou_df = pd.concat(all_dfs, ignore_index=True)
    # print(f"Combined data shape: {zhaoou_df.shape}")
    
    mapping = create_zhaoou_restaurant_name_mapping()
    zhaoou_df['mapped_restaurant'] = zhaoou_df['门店名称'].map(mapping)
    
    # Filter out unmapped restaurants
    unmapped = zhaoou_df[zhaoou_df['mapped_restaurant'].isna()]
    if len(unmapped) > 0:
        print(f"Warning: {len(unmapped)} unmapped zhaoou merchants:")
        print(unmapped['门店名称'].unique())    
    
    zhaoou_df = zhaoou_df.dropna(subset=['mapped_restaurant'])
    
    zhaoou_df['验证时间'] = pd.to_datetime(zhaoou_df['验证时间'])
    zhaoou_df['date'] = zhaoou_df['验证时间'].dt.date
    
    grouped = {}
    for restaurant in zhaoou_df['mapped_restaurant'].unique():
        restaurant_data = zhaoou_df[zhaoou_df['mapped_restaurant'] == restaurant]
        daily_summary = restaurant_data.groupby('date')['商户结算金额'].sum().reset_index()
        daily_summary.columns = ['date', 'amount']
        grouped[restaurant] = daily_summary
        print(f"zhaoou {restaurant}: {daily_summary['amount'].sum():.2f}")
    
    return grouped