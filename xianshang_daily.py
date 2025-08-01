import pandas as pd

def create_wechat_alipay_online_restaurant_name_mapping():
    """
    Create mapping dictionary from WeChat/Alipay online store names to actual restaurant names.
    
    Returns:
        dict: Mapping from online store names to actual restaurant names
    """
    mapping = {
        "客家班南沙万达店": "南沙万达店",
        "客家班东晓南店": "东晓南店", 
        "客家班番禺永旺店": "番禺永旺店",
        "客家班越秀流花中心店": "越秀流花中心店",
        "客家班同和金铂店": "同和金铂店",
        "客家班荔湾恒宝广场店": "荔湾恒宝广场店",
        "客家班南沙大涌星河店": "南沙大涌星河店",
        "客家班南沙悠方店": "南沙悠方店",
        "客家班天河新天地店": "天河新天地店",
        "客家班大石万民店": "大石万民店",
        "客家班南沙环宇城店": "南沙环宇城店",
        "客家班南沙悦方城店": "南沙悦方城店",
        "客家班番禺华丰汇店": "番禺华丰汇店",
        "客家班德润素食中山八店": "德润素食中山八店",
        "客家班江燕万科里店": "江燕万科里店",
        "客家班芳村荔胜店": "芳村荔胜店",
        "客家班海珠万国店": "海珠万国店",
        "客家班陈家祠扬韬店": "陈家祠扬韬店",
        "客家班均禾店": "均禾店",
        "客家班花都来又来店": "花都来又来店",
        "客家班清远万达店": "清远万达店",
        "客家班花都融创店": "花都融创店",
        "客家班嘉禾金铂店": "嘉禾金铂店",
        "客家班清远顺盈店": "清远顺盈店",
        "客家班天河欢乐颂店": "天河欢乐颂店",
        "客家班佛山桂城金铂店": "佛山桂城金铂店",
        "客家班佛山禅城新DNA店": "佛山禅城新DNA店",
        "客家班大良悦然店": "大良悦然店",
        "客家班北滘美的店": "北滘美的店",
        "客家班寮步万润店": "寮步万润店",
        "客家班大朗里悦里店": "大朗里悦里店",
        "客家班长安万科店": "长安万科店",
        "客家班虎门万达店": "虎门万达店",
        "客家班松山湖店": "松山湖店",
        "客家班长安万达店": "长安万达店",
        "四哥酸菜鱼": "四哥酸菜鱼",
        "德润素食中山八店": "德润素食中山八店"
    }
    return mapping

def process_wechat_online_data(file_path):
    """Process WeChat online payment data"""
    print("Processing WeChat online payment data...")
    
    df = pd.read_excel(file_path)
    
    # Filter for WeChat payments only
    wechat_df = df.copy()
    
    if wechat_df.empty:
        print("No WeChat online payment data found")
        return {}
    
    mapping = create_wechat_alipay_online_restaurant_name_mapping()
    wechat_df['mapped_restaurant'] = wechat_df['门店名称'].map(mapping)
    
    # Filter out unmapped restaurants
    unmapped = wechat_df[wechat_df['mapped_restaurant'].isna()]
    if len(unmapped) > 0:
        print(f"Warning: {len(unmapped)} unmapped WeChat online stores:")
        print(unmapped['门店名称'].unique())
    
    wechat_df = wechat_df.dropna(subset=['mapped_restaurant'])
    
    wechat_df['创建时间'] = pd.to_datetime(wechat_df['创建时间'])
    wechat_df['date'] = wechat_df['创建时间'].dt.date
    
    grouped = {}
    for restaurant in wechat_df['mapped_restaurant'].unique():
        restaurant_data = wechat_df[wechat_df['mapped_restaurant'] == restaurant]
        # Use the 微信支付 column for WeChat payments
        daily_summary = restaurant_data.groupby('date')['微信支付'].sum().reset_index()
        daily_summary.columns = ['date', 'amount']
        grouped[restaurant] = daily_summary
        print(f"WeChat online {restaurant}: {daily_summary['amount'].sum():.2f}")
    
    return grouped

def process_alipay_online_data(file_path):
    """Process Alipay online payment data"""
    print("Processing Alipay online payment data...")
    
    df = pd.read_excel(file_path)
    
    # Filter for Alipay payments only
    zfb_df = df.copy()
    
    if zfb_df.empty:
        print("No Alipay online payment data found")
        return {}
    
    mapping = create_wechat_alipay_online_restaurant_name_mapping()
    zfb_df['mapped_restaurant'] = zfb_df['门店名称'].map(mapping)
    
    # Filter out unmapped restaurants
    unmapped = zfb_df[zfb_df['mapped_restaurant'].isna()]
    if len(unmapped) > 0:
        print(f"Warning: {len(unmapped)} unmapped Alipay online stores:")
        print(unmapped['门店名称'].unique())
    
    zfb_df = zfb_df.dropna(subset=['mapped_restaurant'])
    
    zfb_df['创建时间'] = pd.to_datetime(zfb_df['创建时间'])
    zfb_df['date'] = zfb_df['创建时间'].dt.date
    
    grouped = {}
    for restaurant in zfb_df['mapped_restaurant'].unique():
        restaurant_data = zfb_df[zfb_df['mapped_restaurant'] == restaurant]
        # Use the 支付宝支付 column for Alipay payments
        daily_summary = restaurant_data.groupby('date')['支付宝支付'].sum().reset_index()
        daily_summary.columns = ['date', 'amount']
        grouped[restaurant] = daily_summary
        print(f"Alipay online {restaurant}: {daily_summary['amount'].sum():.2f}")
    
    return grouped

def process_wechat_alipay_online_data(file_path):
    """Process both WeChat and Alipay online payment data"""
    print("Processing WeChat and Alipay online payment data...")
    
    df = pd.read_excel(file_path)
    mapping = create_wechat_alipay_online_restaurant_name_mapping()
    
    # Filter for different payment methods
    wechat_df = df[df['支付方式'] == '微信支付'].copy()
    zfb_df = df[df['支付方式'] == '支付宝支付'].copy()
    
    results = {}
    
    # Process WeChat data
    if not wechat_df.empty:
        wechat_df['mapped_restaurant'] = wechat_df['门店名称'].map(mapping)
        wechat_df = wechat_df.dropna(subset=['mapped_restaurant'])
        wechat_df['创建时间'] = pd.to_datetime(wechat_df['创建时间'])
        wechat_df['date'] = wechat_df['创建时间'].dt.date
        
        wechat_grouped = {}
        for restaurant in wechat_df['mapped_restaurant'].unique():
            restaurant_data = wechat_df[wechat_df['mapped_restaurant'] == restaurant]
            # Use the 微信支付 column for WeChat payments
            daily_summary = restaurant_data.groupby('date')['微信支付'].sum().reset_index()
            daily_summary.columns = ['date', 'amount']
            wechat_grouped[restaurant] = daily_summary
            print(f"WeChat online {restaurant}: {daily_summary['amount'].sum():.2f}")
        
        results['wechat'] = wechat_grouped
    
    # Process Alipay data
    if not zfb_df.empty:
        zfb_df['mapped_restaurant'] = zfb_df['门店名称'].map(mapping)
        zfb_df = zfb_df.dropna(subset=['mapped_restaurant'])
        zfb_df['创建时间'] = pd.to_datetime(zfb_df['创建时间'])
        zfb_df['date'] = zfb_df['创建时间'].dt.date
        
        alipay_grouped = {}
        for restaurant in zfb_df['mapped_restaurant'].unique():
            restaurant_data = zfb_df[zfb_df['mapped_restaurant'] == restaurant]
            # Use the 支付宝支付 column for Alipay payments
            daily_summary = restaurant_data.groupby('date')['支付宝支付'].sum().reset_index()
            daily_summary.columns = ['date', 'amount']
            alipay_grouped[restaurant] = daily_summary
            print(f"Alipay online {restaurant}: {daily_summary['amount'].sum():.2f}")
        
        results['alipay'] = alipay_grouped
    
    return results

def get_wechat_alipay_online_payment_methods(file_path):
    """Get all unique payment methods in the WeChat/Alipay online data"""
    df = pd.read_excel(file_path)
    payment_methods = df['支付方式'].unique()
    print("Payment methods found:")
    for method in payment_methods:
        count = len(df[df['支付方式'] == method])
        # Use appropriate column based on payment method
        if method == '微信支付':
            amount = df[df['支付方式'] == method]['微信支付'].sum()
        elif method == '支付宝支付':
            amount = df[df['支付方式'] == method]['支付宝支付'].sum()
        else:
            amount = 0  # For other payment methods
        print(f"  {method}: {count} records, {amount:.2f} amount")
    return payment_methods

def get_wechat_alipay_online_stores(file_path):
    """Get all unique stores in the WeChat/Alipay online data"""
    df = pd.read_excel(file_path)
    stores = df['门店名称'].unique()
    print("Stores found:")
    for store in stores:
        store_data = df[df['门店名称'] == store]
        count = len(store_data)
        # Calculate total amount using appropriate columns
        wechat_amount = store_data[store_data['支付方式'] == '微信支付']['微信支付'].sum()
        alipay_amount = store_data[store_data['支付方式'] == '支付宝支付']['支付宝支付'].sum()
        total_amount = wechat_amount + alipay_amount
        print(f"  {store}: {count} records, {total_amount:.2f} amount (WeChat: {wechat_amount:.2f}, Alipay: {alipay_amount:.2f})")
    return stores

def analyze_wechat_alipay_online_data(file_path):
    """Analyze WeChat/Alipay online data structure"""
    print("=== WeChat/Alipay Online Data Analysis ===")
    
    df = pd.read_excel(file_path)
    print(f"Total records: {len(df)}")
    print(f"Date range: {df['创建时间'].min()} to {df['创建时间'].max()}")
    
    # Calculate total amounts using appropriate columns
    wechat_total = df[df['支付方式'] == '微信支付']['微信支付'].sum()
    alipay_total = df[df['支付方式'] == '支付宝支付']['支付宝支付'].sum()
    total_amount = wechat_total + alipay_total
    
    print(f"Total WeChat amount: {wechat_total:.2f}")
    print(f"Total Alipay amount: {alipay_total:.2f}")
    print(f"Total amount: {total_amount:.2f}")
    
    print("\n--- Payment Methods ---")
    get_wechat_alipay_online_payment_methods(file_path)
    
    print("\n--- Stores ---")
    get_wechat_alipay_online_stores(file_path)
    
    return df