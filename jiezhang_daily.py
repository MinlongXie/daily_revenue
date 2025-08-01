import pandas as pd

def create_wechat_alipay_restaurant_name_mapping():
    """
    Create mapping dictionary from WeChat/Alipay restaurant names to actual restaurant names.
    
    Returns:
        dict: Mapping from WeChat/Alipay names to actual restaurant names
    """
    mapping = {
        "客家班·客家菜（大朗里悦里店）": "大朗里悦里店",
        "客家班·客家菜（虎门万达店）": "虎门万达店", 
        "客家班（南沙大涌星河店）": "南沙大涌星河店",
        "客家班·客家菜（海珠万国店）": "海珠万国店",
        "客家班·客家菜（清远清城万达店）": "清远万达店",
        "客家班·客家菜（松山湖店）": "松山湖店",
    }
    return mapping

def process_wechat_data(file_path):
    """Process WeChat payment data"""
    print("Processing WeChat payment data...")
    
    df = pd.read_csv(file_path, encoding='gbk')
    
    # Filter for WeChat payments (微信 & 美团钱包)
    wechat_df = df[df['支付方式'].isin(['微信', '美团钱包'])].copy()
    
    mapping = create_wechat_alipay_restaurant_name_mapping()
    wechat_df['mapped_restaurant'] = wechat_df['门店名称'].map(mapping)
    
    # Filter out unmapped restaurants
    unmapped = wechat_df[wechat_df['mapped_restaurant'].isna()]
    if len(unmapped) > 0:
        print(f"Warning: {len(unmapped)} unmapped Wechat_Jiezhang merchants:")
        print(unmapped['门店名称'].unique())    
    
    wechat_df = wechat_df.dropna(subset=['mapped_restaurant'])
    
    wechat_df['交易时间'] = pd.to_datetime(wechat_df['交易时间'])
    wechat_df['date'] = wechat_df['交易时间'].dt.date
    
    grouped = {}
    for restaurant in wechat_df['mapped_restaurant'].unique():
        restaurant_data = wechat_df[wechat_df['mapped_restaurant'] == restaurant]
        daily_summary = restaurant_data.groupby('date')['交易金额'].sum().reset_index()
        daily_summary.columns = ['date', 'amount']
        grouped[restaurant] = daily_summary
        print(f"WeChat {restaurant}: {daily_summary['amount'].sum():.2f}")
    
    return grouped

def process_alipay_data(file_path):
    """Process Alipay payment data"""
    print("Processing Alipay payment data...")
    
    df = pd.read_csv(file_path, encoding='gbk')
    
    # Filter for Alipay payments (支付宝)
    zfb_df = df[df['支付方式'] == '支付宝'].copy()
    
    mapping = create_wechat_alipay_restaurant_name_mapping()
    zfb_df['mapped_restaurant'] = zfb_df['门店名称'].map(mapping)
    
    # Filter out unmapped restaurants
    unmapped = zfb_df[zfb_df['mapped_restaurant'].isna()]
    if len(unmapped) > 0:
        print(f"Warning: {len(unmapped)} unmapped Ailipay_Jiezhang merchants:")
        print(unmapped['门店名称'].unique())   

    zfb_df = zfb_df.dropna(subset=['mapped_restaurant'])
    
    zfb_df['交易时间'] = pd.to_datetime(zfb_df['交易时间'])
    zfb_df['date'] = zfb_df['交易时间'].dt.date
    
    grouped = {}
    for restaurant in zfb_df['mapped_restaurant'].unique():
        restaurant_data = zfb_df[zfb_df['mapped_restaurant'] == restaurant]
        daily_summary = restaurant_data.groupby('date')['交易金额'].sum().reset_index()
        daily_summary.columns = ['date', 'amount']
        grouped[restaurant] = daily_summary
        print(f"Alipay {restaurant}: {daily_summary['amount'].sum():.2f}")
    
    return grouped

def process_wechat_alipay_data(file_path):
    """Process both WeChat and Alipay payment data"""
    print("Processing WeChat and Alipay payment data...")
    
    df = pd.read_csv(file_path, encoding='gbk')
    mapping = create_wechat_alipay_restaurant_name_mapping()
    
    # Filter for different payment methods
    wechat_df = df[df['支付方式'].isin(['微信', '美团钱包'])].copy()
    zfb_df = df[df['支付方式'] == '支付宝'].copy()
    
    results = {}
    
    # Process WeChat data
    if not wechat_df.empty:
        wechat_df['mapped_restaurant'] = wechat_df['门店名称'].map(mapping)
        wechat_df = wechat_df.dropna(subset=['mapped_restaurant'])
        wechat_df['交易时间'] = pd.to_datetime(wechat_df['交易时间'])
        wechat_df['date'] = wechat_df['交易时间'].dt.date
        
        wechat_grouped = {}
        for restaurant in wechat_df['mapped_restaurant'].unique():
            restaurant_data = wechat_df[wechat_df['mapped_restaurant'] == restaurant]
            daily_summary = restaurant_data.groupby('date')['交易金额'].sum().reset_index()
            daily_summary.columns = ['date', 'amount']
            wechat_grouped[restaurant] = daily_summary
            print(f"WeChat {restaurant}: {daily_summary['amount'].sum():.2f}")
        
        results['wechat'] = wechat_grouped
    
    # Process Alipay data
    if not zfb_df.empty:
        zfb_df['mapped_restaurant'] = zfb_df['门店名称'].map(mapping)
        zfb_df = zfb_df.dropna(subset=['mapped_restaurant'])
        zfb_df['交易时间'] = pd.to_datetime(zfb_df['交易时间'])
        zfb_df['date'] = zfb_df['交易时间'].dt.date
        
        alipay_grouped = {}
        for restaurant in zfb_df['mapped_restaurant'].unique():
            restaurant_data = zfb_df[zfb_df['mapped_restaurant'] == restaurant]
            daily_summary = restaurant_data.groupby('date')['交易金额'].sum().reset_index()
            daily_summary.columns = ['date', 'amount']
            alipay_grouped[restaurant] = daily_summary
            print(f"Alipay {restaurant}: {daily_summary['amount'].sum():.2f}")
        
        results['alipay'] = alipay_grouped
    
    return results