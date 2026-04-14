
import pandas as pd

def create_unionpay_restaurant_name_mapping():
    """
    Create mapping dictionary from UnionPay merchant names to actual restaurant names.
    
    Returns:
        dict: Mapping from UnionPay merchant names to actual restaurant names
    """
    mapping = {
        "89844015812A013":"均禾店",
        "898440658125126":"均禾店",
        "89844015812ADHX":"同和金铂店",
        "89844015812ADHY":"同和金铂店",
        "89844015812ADHW":"同和金铂店",
        "89844015812A257":"嘉禾金铂店",
        "89844015812A258":"嘉禾金铂店",
        "89844015812ACQG":"大朗里悦里店",
        "89844015812ACQE":"大朗里悦里店",
        "89844015812ACQF":"大朗里悦里店",
        "898440158129040":"东晓南店",
        "898440158129039":"东晓南店",
        "89844015812A028":"海珠万国店",
        "89844015812A029":"海珠万国店",
        "89844015812ABPL":"芳村荔胜店",
        "89844015812ABPJ":"芳村荔胜店",
        "89844015812ABPK":"芳村荔胜店",
        "89844015812A151":"南沙悠方店",
        "89844015812A150":"南沙悠方店",
        "89844015812ACVV":"南沙大涌星河店",
        "89844015812ACVU":"南沙大涌星河店",
        "89844015812ACVT":"南沙大涌星河店",
        "898441906363458":"长安万科店",
        "898441906363457": "长安万科店",
        "898440158129354":"松山湖店",
        "898440158128111":"松山湖店",
        "898440158129355":"松山湖店",
        "898440158129848":"寮步万润店",
        "898440158129847":"寮步万润店",
        "89844015812ACXW":"北滘美的店",
        "89844015812ACXX":"北滘美的店",
        "89844015812ACXV":"北滘美的店",
        "898440658124383":"花都融创店",
        "898440658124382":"花都融创店",
        "898440658125100":"花都来又来店",
        "898440658125099":"花都来又来店",
        "898440100002241":"南沙万达店",
        "898440100002240":"南沙万达店",
        "898440100002239":"南沙万达店",
        "898440658125017":"南沙万达店",
        "898440658125016":"南沙万达店",
        "907445812100095":"南沙万达店",
        "898440158125217":"南沙万达店",
        "898440158129356":"清远万达店",
        "898440158129357":"清远万达店",
        "89844015812ABSQ":"大石万民店",
        "89844015812ABSR":"大石万民店",
        "89844015812ABSP":"大石万民店",
        "89844015812ADHM":"番禺永旺店",
        "89844015812ADHN":"番禺永旺店",
        "89844015812ADHL":"番禺永旺店",
        "89844015812AATK":"江燕万科里店",
        "89844015812AATL":"江燕万科里店",
        "89844015812AATJ":"江燕万科里店",
        "89844015812ADEY":"清远顺盈店",
        "89844015812ADEZ":"清远顺盈店",
        "89844015812ADEX":"清远顺盈店",
        "89844015812ACSK":"天河新天地店",
        "89844015812ACSL":"天河新天地店",
        "89844015812ACSJ":"天河新天地店",
        "898440106056732":"南沙悦方城店",
        "898440106056731":"南沙悦方城店",
        "898440106056730":"南沙悦方城店",
        "89844015812ADMA":"越秀流花中心店",
        "89844015812ADLY":"越秀流花中心店",
        "89844015812ADLZ":"越秀流花中心店",
        "89844015812ADLX":"荔湾恒宝广场店",
        "89844015812ADLW":"荔湾恒宝广场店",
        "89844015812ADLV":"荔湾恒宝广场店",
        "898440106957389":"陈家祠扬韬店",
        "898440106957390":"陈家祠扬韬店",
        "898440106957388":"陈家祠扬韬店",
        "898440606749127":"佛山桂城金铂店",
        "898440606749126":"佛山桂城金铂店",
        "898440606749125":"佛山桂城金铂店",
        "898440106845755":"天河欢乐颂店",
        "898440106845754":"天河欢乐颂店",
        "898440106845753":"天河欢乐颂店",
        "898440606914406":"佛山禅城新DNA店",
        "898440606914407":"佛山禅城新DNA店",
        "898440606914405":"佛山禅城新DNA店",
        "89844015812ADNH":"南沙环宇城店",
        "89844015812ADNI":"南沙环宇城店",
        "89844015812ADNG":"南沙环宇城店",
        "8984401581ZADNG": "南沙环宇城店",
        "104448858124980": "番禺华丰汇店",

    }
    return mapping

def process_unionpay_data(file_paths):
    """Process UnionPay payment data"""
    print("Processing UnionPay payment data...")

    # Handle both single file and multiple files
    if isinstance(file_paths, str):
        file_paths = [file_paths]
    
    all_dfs = []
    
    # Read all Excel files
    for file_path in file_paths:
        print(f"Reading file: {file_path}")
        df = pd.read_excel(file_path)
        print(f"File {file_path} data shape: {df.shape}")
        all_dfs.append(df)
    
    # Combine all dataframes
    combined_df = pd.concat(all_dfs, ignore_index=True)
    print(f"Combined data shape: {combined_df.shape}")

    # Filter for successful transactions (消费, excluding 消费撤消), don't need to filte (08/21/2025)
    succ_df = combined_df.copy()
    
    succ_df['商户编号'] = succ_df['商户编号'].astype('string')
    mapping = create_unionpay_restaurant_name_mapping()
    succ_df['mapped_restaurant'] = succ_df['商户编号'].map(mapping)
    
    # Filter out unmapped restaurants
    unmapped = succ_df[succ_df['mapped_restaurant'].isna()]
    if len(unmapped) > 0:
        print(f"Warning: {len(unmapped)} unmapped UnionPay merchants:")
        print(unmapped['商户编号'].unique())
    
    succ_df = succ_df.dropna(subset=['mapped_restaurant'])
    
    succ_df['交易日期'] = pd.to_datetime(succ_df['交易日期'])
    succ_df['date'] = succ_df['交易日期'].dt.date
    
    grouped = {}
    for restaurant in succ_df['mapped_restaurant'].unique():
        restaurant_data = succ_df[succ_df['mapped_restaurant'] == restaurant]
        daily_summary = restaurant_data.groupby('date')['交易金额'].sum().reset_index()
        daily_summary.columns = ['date', 'amount']
        grouped[restaurant] = daily_summary
        print(f"UnionPay {restaurant}: {daily_summary['amount'].sum():.2f}")
    
    return grouped