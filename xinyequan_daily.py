import pandas as pd

def create_xinyequan_restaurant_name_mapping():
    """
    Create mapping dictionary from xinyequan restaurant names to actual restaurant names.
    
    Returns:
        dict: Mapping from xinyequan names to actual restaurant names
    """
    mapping = {
        "客家班·客家菜(寮步万润店)":"寮步万润店",
        "客家班·客家菜(大朗里悦里店)":"大朗里悦里店",
        "客家班·客家菜(长安万科店)":"长安万科店",
        "客家班·客家菜(长安万达店)":"长安万达店",
        "客家班·客家菜(南沙万达店)":"南沙万达店",
        "客家班·客家菜(南沙大涌店)":"南沙大涌星河店",
        "客家班·客家菜(南沙悠方店)":"南沙悠方店",
        "客家班·客家菜·(天河新天地店)":"天河新天地店",
        "客家班·客家菜(大石万民店)":"大石万民店",
        "客家班·客家菜·(番禺永旺店)":"番禺永旺店",
        "客家班·客家菜（南沙环宇城店）":"南沙环宇城店",
        "客家班·客家菜（南沙悦方城店）":"南沙悦方城店",
        "客家班·客家菜（番禺华丰汇店）":"番禺华丰汇店",
        "客家班·客家菜(东晓南店)":"东晓南店",
        "客家班·客家菜(江燕万科里店)":"江燕万科里店",
        "客家班·客家菜(芳村荔胜店)":"芳村荔胜店",
        "客家班·客家菜(万国奥特莱斯店)":"海珠万国店",
        "客家班·客家菜（越秀流花中心店）":"越秀流花中心店",
        "客家班·客家菜（荔湾恒宝广场店）":"荔湾恒宝广场店",
        "客家班·客家菜（陈家祠扬韬店）":"陈家祠扬韬店",
        "客家班·客家菜(同和金铂广场店)":"同和金铂店",
        "客家班·客家菜(来又来店)":"花都来又来店",
        "客家班·客家菜(花都融创茂店)":"花都融创店",
        "客家班·客家菜(嘉禾金铂店)":"嘉禾金铂店",
        "客家班·客家菜（天河欢乐颂店）":"天河欢乐颂店",
        "客家班·客家菜（佛山桂城金铂店）":"佛山桂城金铂店",
        "客家班·客家菜（佛山禅城新DNA店）":"佛山禅城新DNA店",
        "客家班·客家菜(美的悦然广场店)":"北滘美的店",
        "客家班·客家菜(松山湖店)" : "松山湖店",
        "客家班·客家菜（大良悦然店）" : "大良悦然店",

    }
    return mapping

def process_xinyequan_pay_data(file_path):
    """Process xinyequan pay data"""
    print("Processing xinyequan pay data...")
    
    df = pd.read_excel(file_path, sheet_name='核销记录导出列')
    mapping = create_xinyequan_restaurant_name_mapping()
    df['mapped_restaurant'] = df['核销门店'].map(mapping)
    
    # Filter out unmapped restaurants
    unmapped = df[df['mapped_restaurant'].isna()]
    if len(unmapped) > 0:
        print(f"Warning: {len(unmapped)} unmapped Meitaun_pay merchants:")
        print(unmapped['核销门店'].unique())   

    df = df.dropna(subset=['mapped_restaurant'])
    
    df['核销时间'] = pd.to_datetime(df['核销时间'])
    df['date'] = df['核销时间'].dt.date
    
    grouped = {}
    for restaurant in df['mapped_restaurant'].unique():
        restaurant_data = df[df['mapped_restaurant'] == restaurant]
        daily_summary = restaurant_data.groupby('date')['票券面额'].sum().reset_index()
        daily_summary.columns = ['date', 'amount']
        grouped[restaurant] = daily_summary
        print(f"xinyequan pay {restaurant}: {daily_summary['amount'].sum():.2f}")
    
    return grouped

