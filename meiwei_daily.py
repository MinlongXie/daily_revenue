import pandas as pd
import chardet

def create_meiwei_restaurant_name_mapping():
    """
    Create mapping dictionary from meiwei merchant names to actual restaurant names.
    
    Returns:
        dict: Mapping from meiwei merchant names to actual restaurant names
    """
    mapping = {
        "客家班(寮步万润广场店)	":"寮步万润店",
        "客家班(碧桂园里悦里店)	":"大朗里悦里店",
        "客家班(东莞松山湖店)	":"松山湖店",
        "客家班(南沙大涌店)	":"南沙大涌星河店",
        "客家班(南沙悠方店)	":"南沙悠方店",
        "客家班(天河新天地店)	":"天河新天地店",
        "客家班(大石万民店)	":"大石万民店",
        "客家班·客家菜(南沙环宇城店)	":"南沙环宇城店",
        "客家班(番禺华丰汇店)	":"番禺华丰汇店",

        "客家班(花都来又来店)	":"花都来又来店",
        "客家班(清远万达店)	":"清远万达店",
        "客家班(花都融创茂店)	":"花都融创店",
        "客家班·客家菜(清远顺盈店)	" : "清远顺盈店",
        "客家班(天河欢乐颂店)	" : "天河欢乐颂店",
        "客家班(同和金铂天地店)	" : "同和金铂店",
        "客家班(嘉禾金珀店)	" : "嘉禾金铂店",
        "客家班(悦方城店)	" : "南沙悦方城店",
        "客家班(陈家祠扬韬店)	" : "陈家祠扬韬店",
        "客家班(荔胜广百店)	" : "芳村荔胜店",
        "客家班(江燕万科里店)	" : "江燕万科里店",
        "客家班(南沙万达店)	" : "南沙万达店",
        "客家班(万国广场店)	" : "海珠万国店",
        "客家班(东晓南店)	" : "东晓南店",
        "客家班·客家菜(流花店)	" : "越秀流花中心店",
        "客家班(北滘店)	" : "北滘美的店",
        "客家班·客家菜(南沙环宇城店)	" : "南沙环宇城店",
        "客家班·客家菜(恒宝广场店)	" : "荔湾恒宝广场店", 
        "客家班(番禺永旺店)	" : "番禺永旺店",
        "客家班·客家菜(东城万达店)	" : "东城万达店",
        "客家班(长安万科广场店)	" : "长安万科店",
        "客家班(桂城金铂中心店)	" : "佛山桂城金铂店",
        "客家班(禅城新·DNA店)	" : "佛山禅城新DNA店",
        "客家班(虎门万达店)	" : "虎门万达店",
        "客家班·客家菜(长安万达店)	" : "长安万达店",
    }
    return mapping

def process_meiwei_data(file_path):
    """Process meiwei payment data"""
    print("Processing meiwei payment data...")
    
    # Read the csv file
    # Detect encoding
    with open(file_path, 'rb') as f:
        result = chardet.detect(f.read())
        encoding = result['encoding']
        
    print(f"Detected encoding: {encoding}")

    # Read with detected encoding
    df = pd.read_csv(file_path, encoding=encoding)
    
    print(f"Verification records data shape: {df.shape}")
    
    # Create restaurant name mapping
    mapping = create_meiwei_restaurant_name_mapping()
    df['mapped_restaurant'] = df['核销门店'].map(mapping)
    
    # Filter out unmapped restaurants
    unmapped = df[df['mapped_restaurant'].isna()]
    if len(unmapped) > 0:
        print(f"Warning: {len(unmapped)} unmapped meiwei merchants:")
        print(unmapped['核销门店'].unique())
    
    df = df.dropna(subset=['mapped_restaurant'])
    
    # Convert transaction time to date
    df['时间'] = pd.to_datetime(df['时间'])
    df['date'] = df['时间'].dt.date
    
    grouped = {}
    for restaurant in df['mapped_restaurant'].unique():
        restaurant_data = df[df['mapped_restaurant'] == restaurant]
        daily_summary = restaurant_data.groupby('date')['核销商家应收'].sum().reset_index()
        daily_summary.columns = ['date', 'amount']
        grouped[restaurant] = daily_summary
        print(f"meiwei {restaurant}: {daily_summary['amount'].sum():.2f}")
    
    return grouped
