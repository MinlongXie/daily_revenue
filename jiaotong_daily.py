import pandas as pd
from io import StringIO

def create_jiaotong_restaurant_name_mapping():
    """
    Create mapping dictionary from jiaotong restaurant names to actual restaurant names.
    
    Returns:
        dict: Mapping from jiaotong names to actual restaurant names
    """
    mapping = {
        "客家班客家菜（大良悦然店）":"大良悦然店",
        "客家班客家菜（桂城金铂店）":"佛山桂城金铂店",
        "客家班·客家菜（新DNA店）":"佛山禅城新DNA店",
        "客家班客家菜(美的悦然广场店)":"北滘美的店",
    }
    return mapping

# Read the CSV file and extract the data between the two markers
def extract_transaction_data(filename):
    # Read the file with proper encoding (Chinese characters)
    with open(filename, 'r', encoding='gbk') as f:
        lines = f.readlines()
    
    # Find the start and end markers
    start_idx = None
    end_idx = None
    
    for i, line in enumerate(lines):
        if '##动账流水明细' in line:
            start_idx = i
        if '##按交易类型汇总' in line:
            end_idx = i
            break
    
    if start_idx is None or end_idx is None:
        raise ValueError("Markers not found in the file")
    
    # Extract the data section (header + data rows)
    # start_idx + 1 is the header, start_idx + 2 onwards is data
    data_lines = lines[start_idx + 1:end_idx]
    
    # Write to a temporary string buffer
    data_buffer = StringIO(''.join(data_lines))
    
    # Read as DataFrame
    df = pd.read_csv(data_buffer)
    
    return df

def process_jiaotong_data(file_path):
    """Process jiaotong data"""
    print("Processing jiaotong data...")
    
    df = extract_transaction_data(file_path)
    mapping = create_jiaotong_restaurant_name_mapping()
    df['mapped_restaurant'] = df['门店名称'].map(mapping)
    
    # Filter out unmapped restaurants
    unmapped = df[df['mapped_restaurant'].isna()]
    if len(unmapped) > 0:
        print(f"Warning: {len(unmapped)} unmapped Meitaun_pay merchants:")
        print(unmapped['门店名称'].unique())   

    df = df.dropna(subset=['mapped_restaurant'])
    
    df['交易日期'] = pd.to_datetime(df['交易日期'])
    df['date'] = df['交易日期'].dt.date
    
    grouped = {}
    for restaurant in df['mapped_restaurant'].unique():
        restaurant_data = df[df['mapped_restaurant'] == restaurant]
        daily_summary = restaurant_data.groupby('date')['交易金额'].sum().reset_index()
        daily_summary.columns = ['date', 'amount']
        grouped[restaurant] = daily_summary
        print(f"jiaotong {restaurant}: {daily_summary['amount'].sum():.2f}")
    
    return grouped

