import pandas as pd

def categorize_project_name(name):
    name_str = str(name)

    # 广场 (Square) categories  
    if any(x in name_str for x in ['广场', '物业']):
        return '广场相关'
    
    # 抖音 (Douyin) categories
    elif '抖音' in name_str:
        return '抖音相关'
        
    # 饿了么 (Ele.me) categories
    elif '饿了么' in name_str:
        return '饿了么相关'
        
    # 美团 (Meituan) categories
    elif '美团' in name_str:
        if '结账' in name_str:
            return '美团结账相关'
        elif any(x in name_str for x in ['券', '餐', '煲', '团购']):
            return '美团券相关'
        elif '外卖' in name_str:
            return '美团外卖相关'
        else:
            return '美团其他'
        
    # 广发 categories
    elif '广发' in name_str:
        return '广发相关'
        
    # 贪吃 categories
    elif any(x in name_str for x in ['贪吃', '商场']):
        return '贪吃券相关'
    
    # 美味 categories
    elif '美味' in name_str:
        return '美味相关'
        
    # 富有 categories
    elif '富有' in name_str:
        return '富有相关'
        
    # 会员卡 categories
    elif '会员卡' in name_str:
        return '会员卡相关'
        
    # 兴业 categories
    elif '兴业' in name_str:
        return '兴业相关'
        
    # 招商 categories
    elif '招商' in name_str:
        return '招商券相关'
        
    # 中信 categories
    elif '中信' in name_str:
        return '中信券相关'
        
    # 银行卡 categories
    elif any(x in name_str for x in ['银行卡', '消费', '信用卡', '银联']):
        return '银行卡相关'
        
    # 支付宝 categories
    elif '支付宝' in name_str:
        if '结账' in name_str:
            return '支付宝结账相关'
        elif any(x in name_str for x in ['补贴', '线上', '支付', '充值']):
            return '支付宝线上相关'
        else:
            return '支付宝其他'
            
    # 人民币现金 categories
    elif any(x in name_str for x in ['人民币', '现金充值']):
        return '人民币相关'             

    # 微信 categories
    elif '微信' in name_str:
        if '结账' in name_str:
            return '微信结账相关'
        elif any(x in name_str for x in ['补贴', '线上', '支付', '充值']):
            return '微信线上相关'
        else:
            return '微信其他'
        
    # 京东 categories
    elif any(x in name_str for x in ['京东', '自外卖']):
        return '京东相关'
    
    # 交行 categories
    elif '交行' in name_str:
        return '交行相关'
    
    # 高德 categories
    elif '高德' in name_str:
        return '高德相关'
            
    # Keep original name for others
    else:
        return name_str
    
    
def group_similar_items(df):
    """
    Group similar items together and add sum rows for each group.
    Items are clustered together with their sum at the end of each group.
    
    Args:
        df (pandas.DataFrame): The processed DataFrame
    
    Returns:
        pandas.DataFrame: DataFrame with grouped items and their sums
    """
    
    # Add category column
    df_work = df.copy()
    df_work['类别'] = df_work['项目名称'].apply(categorize_project_name)
    
    # Get numeric columns (all columns except 项目名称 and 类别)
    numeric_columns = [col for col in df_work.columns if col not in ['项目名称', '类别', '门店名称', '门店编码']]
    
    # Group data by category
    grouped_categories = df_work.groupby('类别')
    
    # Create result dataframe
    result_rows = []
    
    for category, group in grouped_categories:
        # Add all individual items in this category
        for _, row in group.iterrows():
            result_rows.append(row[['项目名称'] + numeric_columns])
        
        # Add sum row for this category (only if there's more than 1 item)
        if len(group) > 1:
            sum_row = group[numeric_columns].sum()
            sum_row['项目名称'] = f"|__{category}_合计/平台差异"
            result_rows.append(sum_row[['项目名称'] + numeric_columns])
        
        # Add empty row for separation between categories
        # empty_row = pd.Series([''] * len(['项目名称'] + numeric_columns), 
        #                      index=['项目名称'] + numeric_columns)
        # result_rows.append(empty_row)
    
    # Convert to DataFrame
    result_df = pd.DataFrame(result_rows)
    
    # Remove the last empty row
    # result_df = result_df[:-1]
    
    # Reset index
    result_df = result_df.reset_index(drop=True)
    
    return result_df