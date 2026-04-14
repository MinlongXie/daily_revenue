import pandas as pd

def create_chongzhi_restaurant_name_mapping():
    """
    Create mapping dictionary from chongzhi store names to actual restaurant names.
    
    Returns:
        dict: Mapping from chongzhi store names to actual restaurant names
    """
    mapping = {
        "客家班寮步万润店":"寮步万润店",
        "四哥酸菜鱼":"四哥酸菜鱼",
        "客家班大朗里悦里店":"大朗里悦里店",
        "客家班长安万科店":"长安万科店",
        "客家班虎门万达店":"虎门万达店",
        "客家班松山湖店":"松山湖店",
        "客家班长安万达店":"长安万达店",
        "客家班南沙万达店":"南沙万达店",
        "客家班南沙大涌星河店":"南沙大涌星河店",
        "客家班南沙悠方店":"南沙悠方店",
        "客家班天河新天地店":"天河新天地店",
        "客家班大石万民店":"大石万民店",
        "客家班番禺永旺店":"番禺永旺店",
        "客家班南沙环宇城店":"南沙环宇城店",
        "客家班南沙悦方城店":"南沙悦方城店",
        "客家班番禺华丰汇店":"番禺华丰汇店",
        "德润素食中山八店":"德润素食中山八店",
        "客家班东晓南店":"东晓南店",
        "客家班江燕万科里店":"江燕万科里店",
        "客家班芳村荔胜店":"芳村荔胜店",
        "客家班海珠万国店":"海珠万国店",
        "客家班越秀流花中心店":"越秀流花中心店",
        "客家班荔湾恒宝广场店":"荔湾恒宝广场店",
        "客家班陈家祠扬韬店":"陈家祠扬韬店",
        "客家班同和金铂店":"同和金铂店",
        "好客之家均禾店":"均禾店",
        "客家班花都来又来店":"花都来又来店",
        "客家班清远万达店":"清远万达店",
        "客家班花都融创店":"花都融创店",
        "客家班嘉禾金铂店":"嘉禾金铂店",
        "客家班清远顺盈店":"清远顺盈店",
        "客家班天河欢乐颂店":"天河欢乐颂店",
        "客家班佛山桂城金铂店":"佛山桂城金铂店",
        "客家班佛山禅城新DNA店":"佛山禅城新DNA店",
        "客家班大良悦然店":"大良悦然店",
        "客家班北滘美的店":"北滘美的店",
        "客家班东城万达店":"东城万达店"
    }
    return mapping

def process_chongzhi_cash_data(file_path):
    """Process cash payment data"""
    print("Processing cash data...")
    
    df = pd.read_excel(file_path)
    
    # Filter for cash payments only
    cash_df = df[df['支付方式'] == '现金'].copy()
    
    if cash_df.empty:
        print("No cash  payment data found")
        return {}
    
    mapping = create_chongzhi_restaurant_name_mapping()
    cash_df['mapped_restaurant'] = cash_df['交易门店'].map(mapping)
    
    # Filter out unmapped restaurants
    unmapped = cash_df[cash_df['mapped_restaurant'].isna()]
    if len(unmapped) > 0:
        print(f"Warning: {len(unmapped)} unmapped cash chongzhi stores:")
        print(unmapped['交易门店'].unique())
    
    cash_df = cash_df.dropna(subset=['mapped_restaurant'])
    
    cash_df['操作时间'] = pd.to_datetime(cash_df['操作时间'])
    cash_df['date'] = cash_df['操作时间'].dt.date
    
    grouped = {}
    for restaurant in cash_df['mapped_restaurant'].unique():
        restaurant_data = cash_df[cash_df['mapped_restaurant'] == restaurant]
        # Use the 储值本金 column for cash payments
        daily_summary = restaurant_data.groupby('date')['储值本金'].sum().reset_index()
        daily_summary.columns = ['date', 'amount']
        grouped[restaurant] = daily_summary
        print(f"cash chongzhi {restaurant}: {daily_summary['amount'].sum():.2f}")
    
    return grouped

def process_chongzhi_zfb_data(file_path):
    """Process zfb payment data"""
    print("Processing zfb data...")
    
    df = pd.read_excel(file_path)
    
    # Filter for zfb payments only
    zfb_df = df[df['支付方式'].isin(['支付宝', '支付宝充值'])].copy()
    
    if zfb_df.empty:
        print("No zfb  payment data found")
        return {}
    
    mapping = create_chongzhi_restaurant_name_mapping()
    zfb_df['mapped_restaurant'] = zfb_df['交易门店'].map(mapping)
    
    # Filter out unmapped restaurants
    unmapped = zfb_df[zfb_df['mapped_restaurant'].isna()]
    if len(unmapped) > 0:
        print(f"Warning: {len(unmapped)} unmapped zfb chongzhi stores:")
        print(unmapped['交易门店'].unique())
    
    zfb_df = zfb_df.dropna(subset=['mapped_restaurant'])
    
    zfb_df['操作时间'] = pd.to_datetime(zfb_df['操作时间'])
    zfb_df['date'] = zfb_df['操作时间'].dt.date
    
    grouped = {}
    for restaurant in zfb_df['mapped_restaurant'].unique():
        restaurant_data = zfb_df[zfb_df['mapped_restaurant'] == restaurant]
        # Use the 储值本金 column for zfb payments
        daily_summary = restaurant_data.groupby('date')['储值本金'].sum().reset_index()
        daily_summary.columns = ['date', 'amount']
        grouped[restaurant] = daily_summary
        print(f"zfb chongzhi {restaurant}: {daily_summary['amount'].sum():.2f}")
    
    return grouped

def process_chongzhi_wx_data(file_path):
    """Process wx payment data"""
    print("Processing wx data...")
    
    df = pd.read_excel(file_path)
    
    # Filter for wx payments only
    wx_df = df[df['支付方式'].isin(['微信', '微信充值'])].copy()
    
    if wx_df.empty:
        print("No wx  payment data found")
        return {}
    
    mapping = create_chongzhi_restaurant_name_mapping()
    wx_df['mapped_restaurant'] = wx_df['交易门店'].map(mapping)
    
    # Filter out unmapped restaurants
    unmapped = wx_df[wx_df['mapped_restaurant'].isna()]
    if len(unmapped) > 0:
        print(f"Warning: {len(unmapped)} unmapped wx chongzhi stores:")
        print(unmapped['交易门店'].unique())
    
    wx_df = wx_df.dropna(subset=['mapped_restaurant'])
    
    wx_df['操作时间'] = pd.to_datetime(wx_df['操作时间'])
    wx_df['date'] = wx_df['操作时间'].dt.date
    
    grouped = {}
    for restaurant in wx_df['mapped_restaurant'].unique():
        restaurant_data = wx_df[wx_df['mapped_restaurant'] == restaurant]
        # Use the 储值本金 column for wx payments
        daily_summary = restaurant_data.groupby('date')['储值本金'].sum().reset_index()
        daily_summary.columns = ['date', 'amount']
        grouped[restaurant] = daily_summary
        print(f"wx chongzhi {restaurant}: {daily_summary['amount'].sum():.2f}")
    
    return grouped

def process_chongzhi_xyk_data(file_path):
    """Process xyk payment data"""
    print("Processing xyk data...")
    
    df = pd.read_excel(file_path)
    
    # Filter for xyk payments only
    xyk_df = df[df['支付方式'] == '信用卡'].copy()
    
    if xyk_df.empty:
        print("No xyk  payment data found")
        return {}
    
    mapping = create_chongzhi_restaurant_name_mapping()
    xyk_df['mapped_restaurant'] = xyk_df['交易门店'].map(mapping)
    
    # Filter out unmapped restaurants
    unmapped = xyk_df[xyk_df['mapped_restaurant'].isna()]
    if len(unmapped) > 0:
        print(f"Warning: {len(unmapped)} unmapped xyk chongzhi stores:")
        print(unmapped['交易门店'].unique())
    
    xyk_df = xyk_df.dropna(subset=['mapped_restaurant'])
    
    xyk_df['操作时间'] = pd.to_datetime(xyk_df['操作时间'])
    xyk_df['date'] = xyk_df['操作时间'].dt.date
    
    grouped = {}
    for restaurant in xyk_df['mapped_restaurant'].unique():
        restaurant_data = xyk_df[xyk_df['mapped_restaurant'] == restaurant]
        # Use the 储值本金 column for xyk payments
        daily_summary = restaurant_data.groupby('date')['储值本金'].sum().reset_index()
        daily_summary.columns = ['date', 'amount']
        grouped[restaurant] = daily_summary
        print(f"xyk chongzhi {restaurant}: {daily_summary['amount'].sum():.2f}")
    
    return grouped

def process_chongzhi_fy_data(file_path):
    """Process fy payment data"""
    print("Processing fy data...")
    
    df = pd.read_excel(file_path)
    
    # Filter for fy payments only
    fy_df = df[df['支付方式'] == '富有支付'].copy()
    
    if fy_df.empty:
        print("No fy  payment data found")
        return {}
    
    mapping = create_chongzhi_restaurant_name_mapping()
    fy_df['mapped_restaurant'] = fy_df['交易门店'].map(mapping)
    
    # Filter out unmapped restaurants
    unmapped = fy_df[fy_df['mapped_restaurant'].isna()]
    if len(unmapped) > 0:
        print(f"Warning: {len(unmapped)} unmapped fy chongzhi stores:")
        print(unmapped['交易门店'].unique())
    
    fy_df = fy_df.dropna(subset=['mapped_restaurant'])
    
    fy_df['操作时间'] = pd.to_datetime(fy_df['操作时间'])
    fy_df['date'] = fy_df['操作时间'].dt.date
    
    grouped = {}
    for restaurant in fy_df['mapped_restaurant'].unique():
        restaurant_data = fy_df[fy_df['mapped_restaurant'] == restaurant]
        # Use the 储值本金 column for fy payments
        daily_summary = restaurant_data.groupby('date')['储值本金'].sum().reset_index()
        daily_summary.columns = ['date', 'amount']
        grouped[restaurant] = daily_summary
        print(f"fy chongzhi {restaurant}: {daily_summary['amount'].sum():.2f}")
    
    return grouped
