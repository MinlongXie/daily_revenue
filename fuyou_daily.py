import pandas as pd

def create_FuyouPay_restaurant_name_mapping():
    """
    Create mapping dictionary from FuyouPay merchant names to actual restaurant names.
    
    Returns:
        dict: Mapping from FuyouPay merchant names to actual restaurant names
    """
    mapping = {
        "东莞市寮步隅成餐饮有限公司": "寮步万润店",
        "东莞市贵客之家餐饮有限公司": "大朗里悦里店",
        "东莞市谢家班餐饮有限公司": "长安万科店",
        "东莞市虎门有料够班餐厅": "虎门万达店",
        "东莞市够班餐饮有限公司": "松山湖店",
        "东莞市长安宾客盈门餐饮服务有限公司": "长安万达店",
        "广州市南沙区南沙谢家班餐厅": "南沙万达店",
        "广州客家厨餐饮有限公司": "南沙大涌星河店",
        "广州市南沙区好客之家餐饮有限公司": "南沙悠方店",
        "广州市天河区获客餐饮有限公司": "天河新天地店",
        "广州市番禺区仙客餐饮有限公司": "大石万民店",
        "广州市番禺区爱客餐饮有限公司": "番禺永旺店",
        "广州南沙区客祥餐饮有限公司": "南沙环宇城店",
        "广州南沙区好客人家餐饮有限公司": "南沙悦方城店",
        "广州香源客府餐饮服务有限公司": "番禺华丰汇店",
        "广州德润生餐饮有限公司": "德润素食中山八店",
        "广州海珠区常客餐饮有限公司": "东晓南店",
        "广州市海珠区客韵餐饮有限公司": "江燕万科里店",
        "广州市荔湾区迎客餐饮有限公司": "芳村荔胜店",
        "广州市海珠区客情家味餐饮有限公司": "海珠万国店",
        "广州越秀区客酿餐饮有限公司": "越秀流花中心店",
        "广州荔湾区瑧爱客餐饮有限公司": "荔湾恒宝广场店",
        "广州市缤客餐饮有限公司": "陈家祠扬韬店",
        "广州市白云区客醇餐饮有限公司": "同和金铂店",
        "广州市白云区龙归好客之家酒家": "均禾店",
        "广州市花都区谢家班餐饮有限公司": "花都来又来店",
        "清远市清城区客家班餐厅": "清远万达店",
        "广州市花都区宾客餐饮有限公司": "花都融创店",
        "广州市白云区客韵家品餐饮有限公司": "嘉禾金铂店",
        "清远市客家班餐饮有限公司": "清远顺盈店",
        "广州客苑餐饮有限公司": "天河欢乐颂店",
        "佛山乡源客府餐饮服务有限公司": "佛山桂城金铂店",
        "佛山嘉客餐饮有限公司": "佛山禅城新DNA店",
        "佛山市顺德区客创餐饮有限公司": "大良悦然店",
        "佛山市顺德区客家班餐饮有限公司": "北滘美的店",
        "东莞市客临轩餐饮有限公司": "东城万达店",
        "东莞市客临轩餐饮有限公司0": "东城万达店",
        "佛山市顺德区客创餐饮有限公司0": "大良悦然店",
    }
    return mapping

def process_FuyouPay_data(file_path):
    """Process FuyouPay payment data"""
    print("Processing FuyouPay payment data...")
    
    df = pd.read_csv(file_path, encoding='gbk', skiprows=3)
    
    # Create restaurant name mapping
    mapping = create_FuyouPay_restaurant_name_mapping()
    df['mapped_restaurant'] = df['商户名称'].map(mapping)
    
    # Filter out unmapped restaurants
    unmapped = df[df['mapped_restaurant'].isna()]
    if len(unmapped) > 0:
        print(f"Warning: {len(unmapped)} unmapped FuyouPay merchants:")
        print(unmapped['商户名称'].unique())
    
    df = df.dropna(subset=['mapped_restaurant'])
    
    # Convert transaction time to date
    df['交易时间'] = pd.to_datetime(df['交易时间'])
    df['date'] = df['交易时间'].dt.date
    
    grouped = {}
    for restaurant in df['mapped_restaurant'].unique():
        restaurant_data = df[df['mapped_restaurant'] == restaurant]
        daily_summary = restaurant_data.groupby('date')['交易金额'].sum().reset_index()
        daily_summary.columns = ['date', 'amount']
        grouped[restaurant] = daily_summary
        print(f"FuyouPay {restaurant}: {daily_summary['amount'].sum():.2f}")
    
    return grouped
