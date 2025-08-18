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
