import pandas as pd
import chardet

def create_gaode_restaurant_name_mapping():
    """
    Create mapping dictionary from gaode merchant names to actual restaurant names.
    
    Returns:
        dict: Mapping from gaode merchant names to actual restaurant names
    """
    mapping = {
        "客家班(大朗店)": "大朗里悦里店",
        "客家班(松山湖店)": "松山湖店",
        "客家班·客家菜(天河新天地店)": "天河新天地店",
        "客家班(番禺万民城店)": "大石万民店",
        "客家班·客家菜(南沙环宇城店)": "南沙环宇城店",
        "客家班·客家菜(番禺华丰汇店)": "番禺华丰汇店",
        "客家班(同和金铂天地A座店)": "同和金铂店",
        "客家班(花都来又来店)": "花都来又来店",
        "客家班·客家菜(清远顺盈店)": "清远顺盈店",
        "客家班·客家菜(佛山新DNA店)": "佛山禅城新DNA店",
        "客家班臻选客家菜(广州流花展贸中心店)": "越秀流花中心店",
        "客家班(万达虎门店)": "虎门万达店",
        "客家班(南沙大涌店)": "南沙大涌星河店",
        "客家班(广百广场店)": "芳村荔胜店",
        "客家班(万国奥特莱斯店)": "海珠万国店",
        "客家班(南沙悦方城店)": "南沙悦方城店",
        "客家班·客家菜(欢乐颂店)": "天河欢乐颂店",
        "客家班*客家菜(大良悦然广场店)": "大良悦然店",
        "客家班(东晓南店)": "东晓南店",
        "客家班·客家菜(万科里店)": "江燕万科里店",
        "客家班(南沙万达店)": "南沙万达店",
        "客家班(融创茂店)": "花都融创店",
        "客家班·客家菜(番禺永旺店)": "番禺永旺店",
        "客家班原汁原味客家菜(恒宝广场店)": "荔湾恒宝广场店",
        "客家班臻选客家菜（广州流花展贸中心店）": "越秀流花中心店",
        "客家班(顺德北滘悦然广场店)": "北滘美的店",
        "客家班原汁原味客家菜（恒宝广场店）": "荔湾恒宝广场店",
        "客家班(南沙大涌店)": "南沙大涌星河店",
        "客家班（南沙大涌店）": "南沙大涌星河店",

    }
    return mapping
 
def process_gaode_data(file_path):
    """Process gaode payment data"""
    print("Processing gaode payment data...")
    
    # Read the csv file
    # Detect encoding
    # with open(file_path, 'rb') as f:
    #     result = chardet.detect(f.read())
    #     encoding = result['encoding']
        
    # print(f"Detected encoding: {encoding}")

    # Read with detected encoding
    df = pd.read_excel(file_path)
    
    print(f"Verification records data shape: {df.shape}")
    
    # Create restaurant name mapping
    mapping = create_gaode_restaurant_name_mapping()
    df['mapped_restaurant'] = df['核销门店'].map(mapping)
    
    # Filter out unmapped restaurants
    unmapped = df[df['mapped_restaurant'].isna()]
    if len(unmapped) > 0:
        print(f"Warning: {len(unmapped)} unmapped gaode merchants:")
        print(unmapped['核销门店'].unique())
    
    df = df.dropna(subset=['mapped_restaurant'])
    
    # Convert transaction time to date
    df['结算时间'] = pd.to_datetime(df['结算时间'])
    df['date'] = df['结算时间'].dt.date
    
    grouped = {}
    for restaurant in df['mapped_restaurant'].unique():
        restaurant_data = df[df['mapped_restaurant'] == restaurant]
        daily_summary = restaurant_data.groupby('date')['商家实收(元)'].sum().reset_index()
        daily_summary.columns = ['date', 'amount']
        grouped[restaurant] = daily_summary
        print(f"gaode {restaurant}: {daily_summary['amount'].sum():.2f}")
    
    return grouped
