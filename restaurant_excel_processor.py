import pandas as pd
from openpyxl import load_workbook
import os
import numpy as np
from openpyxl.styles import PatternFill
from catego import group_similar_items
from meituan_daily import process_meituan_groupbuy_data, process_meituan_pay_data
from douyin_daily import process_douyin_data
from jiezhang_daily import process_alipay_data, process_wechat_data
from yinlian_daily import process_unionpay_data
from xianshang_daily import process_wechat_online_data, process_alipay_online_data
from fuyou_daily import process_FuyouPay_data
from zhaoshang_daily import process_zhaoshang_data
from zhaoou_daily import process_zhaoou_data
from chongzhi_daily import process_chongzhi_cash_data, process_chongzhi_fy_data, process_chongzhi_wx_data, process_chongzhi_xyk_data, process_chongzhi_zfb_data
from guangfa_daily import process_guangfa_data

def process_restaurant_data(file_path):
    """Process restaurant data from Excel file"""
    print("Processing restaurant data...")
    
    workbook = load_workbook(file_path, data_only=True)
    worksheet = workbook['Sheet1']
    
    restaurant_boundaries = []
    current_restaurant = None
    
    for row in range(1, worksheet.max_row + 1):
        restaurant_cell = worksheet.cell(row=row, column=3).value
        if restaurant_cell and str(restaurant_cell).strip() and str(restaurant_cell).strip() != "门店名称":
            current_restaurant = str(restaurant_cell).strip()
        
        project_cell = worksheet.cell(row=row, column=5).value
        if project_cell and str(project_cell).strip() == "区域收入总计" and current_restaurant:
            start_row = row
            for end_row_search in range(row + 1, worksheet.max_row + 1):
                end_cell = worksheet.cell(row=end_row_search, column=5).value
                if end_cell and str(end_cell).strip() == "收银金额":
                    restaurant_boundaries.append({
                        'restaurant': current_restaurant,
                        'start_row': start_row,
                        'end_row': end_row_search
                    })
                    break
    
    workbook.close()
    print(f"Found {len(restaurant_boundaries)} restaurants")
    
    restaurant_data = {}
    for boundary in restaurant_boundaries:
        restaurant_name = boundary['restaurant']
        start_row = boundary['start_row']
        end_row = boundary['end_row']
        
        try:
            header_df = pd.read_excel(file_path, sheet_name='Sheet1', skiprows=6, nrows=1, header=None)
            
            # Convert Timestamp columns to str
            for col in header_df.columns:
                if isinstance(header_df[col][0], pd.Timestamp):
                    header_df[col] = str(header_df[col][0].date())
                    
            data_df = pd.read_excel(file_path, sheet_name='Sheet1', skiprows=start_row, nrows=end_row-start_row-1, header=None)
            
            result_df = pd.concat([header_df, data_df], ignore_index=True)
            result_df = result_df.dropna(axis=1, how='all').dropna(how='all')
            
            if len(result_df) > 0:
                result_df.columns = result_df.iloc[0]
                result_df = result_df.iloc[1:].reset_index(drop=True)
                
                columns_to_remove = ['序号', '收银项目编码']
                result_df = result_df.drop([col for col in columns_to_remove if col in result_df.columns], axis=1)
                result_df = result_df.dropna(how='all')
                
                restaurant_data[restaurant_name] = result_df
                print(f"Processed {restaurant_name}: {len(result_df)} rows")
        except Exception as e:
            print(f"Error processing {restaurant_name}: {str(e)}")
    
    return restaurant_data


# def add_platform_row(df, restaurant_name, platform_name, platform_data, date_columns):
#     """Add a platform reconciliation row to DataFrame"""
#     row = {
#         '门店名称': restaurant_name,
#         '门店编码': df['门店编码'].iloc[0] if '门店编码' in df.columns else '',
#         '项目名称': platform_name
#     }
    
#     # Initialize all date columns with 0
#     for col in date_columns:
#         row[col] = 0.0
    
#     # Fill in actual amounts for matching dates
#     for _, record in platform_data.iterrows():
#         platform_date = record['date']
#         platform_amount = record['amount']
        
#         for date_col in date_columns:
#             try:
#                 col_date = pd.to_datetime(date_col).date()
#                 if col_date == platform_date:
#                     row[date_col] = platform_amount
#                     break
#             except:
#                 if str(platform_date) in str(date_col):
#                     row[date_col] = platform_amount
#                     break
        
#     # Calculate the sum of all date columns for the 合计 column
#     row['合计'] = sum(row[col] for col in date_columns)
    
#     return pd.concat([df, pd.DataFrame([row])], ignore_index=True)

def add_platform_row(df, restaurant_name, platform_name, platform_data, date_columns):
    """Add a platform reconciliation row to DataFrame"""
    row = {
        '门店名称': restaurant_name,
        '门店编码': df['门店编码'].iloc[0] if '门店编码' in df.columns else '',
        '项目名称': platform_name
    }
    
    # Initialize all date columns with 0
    for col in date_columns:
        row[col] = 0.0
    
    # Fill in actual amounts for matching dates
    for _, record in platform_data.iterrows():
        platform_date = record['date']        # object (datetime.date)
        platform_amount = record['amount']
        
        for date_col in date_columns:          # datetime64
            try:
                # Since date_col is datetime64, convert it to date
                col_date = pd.to_datetime(date_col).date()
                
                # Since platform_date is object, ensure it's a date
                if isinstance(platform_date, str):
                    platform_date_obj = pd.to_datetime(platform_date).date()
                elif hasattr(platform_date, 'date'):
                    platform_date_obj = platform_date.date() if callable(getattr(platform_date, 'date')) else platform_date
                else:
                    platform_date_obj = platform_date
                
                if col_date == platform_date_obj:
                    row[date_col] = platform_amount
                    break
                    
            except:
                # Fallback to string matching
                if str(platform_date) in str(date_col):
                    row[date_col] = platform_amount
                    break
    
    # Calculate the sum of all date columns for the 合计 column
    row['合计'] = sum(row[col] for col in date_columns)
    
    return pd.concat([df, pd.DataFrame([row])], ignore_index=True)

if __name__ == "__main__":
    # File paths
    restaurant_file = "7.1-7.28\单店日报明细一览表.xlsx"
    douyin_file = ["7.1-7.28\平台资料\抖音.xlsx", "7.1-7.28\平台资料\抖音素菜馆.xlsx"]
    meituan_pay_file = "7.1-7.28\平台资料\美团买单.xlsx"
    meituan_groupbuy_file = "7.1-7.28\平台资料\美团券.xlsx"
    jiezhang_file = "7.1-7.28\平台资料\微信支付宝结账.csv"
    yinlian_file = ["7.1-7.28\平台资料\银联集团1.xlsx", "7.1-7.28\平台资料\银联集团2.xlsx"]
    xianshang_file = "7.1-7.28\平台资料\微信支付宝线上.xlsx"
    fuyou_file = "7.1-7.28\平台资料\富友.csv"
    zhaoshang_file = ["7.1-7.28\平台资料\佛山一招过.xls", "7.1-7.28\平台资料\广州客家班一招过.xls", "7.1-7.28\平台资料\东莞一招过.xls"]
    zhaoou_file = ["7.1-7.28\平台资料\德润素食招行门店数据统计.xlsx", "7.1-7.28\平台资料\广州客家班招行门店数据统计.xlsx"]
    chongzhi_file = "7.1-7.28\平台资料\充值明细.xlsx"
    guangfa_file = ["7.1-7.28/平台资料/广发清远顺盈.xlsx", "7.1-7.28/平台资料/广发清远万达.xlsx", "7.1-7.28/平台资料/广发.xlsx", "7.1-7.28/平台资料/广发大石.xlsx", "7.1-7.28/平台资料/广发恒宝.xlsx", "7.1-7.28/平台资料/广发荔胜.xlsx", "7.1-7.28/平台资料/广发流花.xlsx", "7.1-7.28/平台资料/广发南沙.xlsx"]


    
    print("=== Processing Restaurant Data with Platform Reconciliation ===")
    
    # Process all data
    restaurant_data = process_restaurant_data(restaurant_file)
    douyin_data = process_douyin_data(douyin_file)
    meituan_pay_data = process_meituan_pay_data(meituan_pay_file)
    meituan_groupbuy_data = process_meituan_groupbuy_data(meituan_groupbuy_file)
    jiezhang_wechat_data = process_wechat_data(jiezhang_file)
    jiezhang_alipay_data = process_alipay_data(jiezhang_file)
    yinlian_data = process_unionpay_data(yinlian_file)
    xianshang_wechat_data = process_wechat_online_data(xianshang_file)
    xianshang_alipay_data = process_alipay_online_data(xianshang_file)
    fuyou_data = process_FuyouPay_data(fuyou_file)
    zhaoshang_data = process_zhaoshang_data(zhaoshang_file)
    zhaoou_data = process_zhaoou_data(zhaoou_file)
    chongzhi_cash_data = process_chongzhi_cash_data(chongzhi_file)
    chongzhi_zfb_data = process_chongzhi_zfb_data(chongzhi_file)
    chongzhi_wx_data = process_chongzhi_wx_data(chongzhi_file)
    chongzhi_fy_data = process_chongzhi_fy_data(chongzhi_file)
    chongzhi_xyk_data = process_chongzhi_xyk_data(chongzhi_file)
    guangfa_data = process_guangfa_data(guangfa_file)

    # Create output directory
    os.makedirs("final_output", exist_ok=True)
    
    # Process each restaurant
    print("\nGenerating final files...")
    for restaurant_name, restaurant_df in restaurant_data.items():
        updated_df = restaurant_df.copy()
        
        # Get date columns
        date_columns = [col for col in updated_df.columns 
                       if col not in ['门店名称', '项目名称', '门店编码'] 
                       and (any(char.isdigit() for char in str(col)) if isinstance(col, str) else False)]
        
        # Add platform rows
        if restaurant_name in douyin_data:
            updated_df = add_platform_row(updated_df, restaurant_name, '抖音平台核销', 
                                        douyin_data[restaurant_name], date_columns)
        
        if restaurant_name in meituan_pay_data:
            updated_df = add_platform_row(updated_df, restaurant_name, '美团结账平台核销', 
                                        meituan_pay_data[restaurant_name], date_columns)
        
        if restaurant_name in meituan_groupbuy_data:
            updated_df = add_platform_row(updated_df, restaurant_name, '美团券平台核销', 
                                        meituan_groupbuy_data[restaurant_name], date_columns)
            
        if restaurant_name in jiezhang_wechat_data:
            updated_df = add_platform_row(updated_df, restaurant_name, '微信结账平台核销', 
                                        jiezhang_wechat_data[restaurant_name], date_columns)
            
        if restaurant_name in jiezhang_alipay_data:
            updated_df = add_platform_row(updated_df, restaurant_name, '支付宝结账平台核销', 
                                        jiezhang_alipay_data[restaurant_name], date_columns)
            
        if restaurant_name in yinlian_data:
            updated_df = add_platform_row(updated_df, restaurant_name, '银联平台核销', 
                                        yinlian_data[restaurant_name], date_columns)
            
        if restaurant_name in xianshang_wechat_data:
            updated_df = add_platform_row(updated_df, restaurant_name, '微信线上平台核销', 
                                        xianshang_wechat_data[restaurant_name], date_columns)
            
        if restaurant_name in xianshang_alipay_data:
            updated_df = add_platform_row(updated_df, restaurant_name, '支付宝线上平台核销', 
                                        xianshang_alipay_data[restaurant_name], date_columns)
            
        if restaurant_name in fuyou_data:
            updated_df = add_platform_row(updated_df, restaurant_name, '富有平台核销', 
                                        fuyou_data[restaurant_name], date_columns)
            
        if restaurant_name in zhaoshang_data:
            updated_df = add_platform_row(updated_df, restaurant_name, '招商一招过平台核销', 
                                        zhaoshang_data[restaurant_name], date_columns)
            
        if restaurant_name in zhaoou_data:
            updated_df = add_platform_row(updated_df, restaurant_name, '招商莲藕|素食平台核销', 
                                        zhaoou_data[restaurant_name], date_columns)

        if restaurant_name in chongzhi_cash_data:
            updated_df = add_platform_row(updated_df, restaurant_name, '现金充值', 
                                        chongzhi_cash_data[restaurant_name], date_columns)

        if restaurant_name in chongzhi_zfb_data:
            updated_df = add_platform_row(updated_df, restaurant_name, '支付宝充值', 
                                        chongzhi_zfb_data[restaurant_name], date_columns)

        if restaurant_name in chongzhi_wx_data:
            updated_df = add_platform_row(updated_df, restaurant_name, '微信充值', 
                                        chongzhi_wx_data[restaurant_name], date_columns)

        if restaurant_name in chongzhi_fy_data:
            updated_df = add_platform_row(updated_df, restaurant_name, '富有支付充值', 
                                        chongzhi_fy_data[restaurant_name], date_columns)

        if restaurant_name in chongzhi_xyk_data:
            updated_df = add_platform_row(updated_df, restaurant_name, '信用卡充值', 
                                        chongzhi_xyk_data[restaurant_name], date_columns)
            
        if restaurant_name in guangfa_data:
            updated_df = add_platform_row(updated_df, restaurant_name, '广发平台核销', 
                                        guangfa_data[restaurant_name], date_columns)
            
        #  Remove columns where the column name is NaN
        updated_df = updated_df.drop(updated_df.columns[[3, 4]], axis=1)
        
        # List of project names that should be converted to negative
        negative_projects = ["抖音平台核销", 
                        "美团结账平台核销", 
                        "美团券平台核销",
                        "微信结账平台核销",
                        "支付宝结账平台核销",
                        "银联平台核销",
                        "微信线上平台核销",
                        "支付宝线上平台核销",
                        "富有平台核销",
                        "招商一招过平台核销",
                        "招商莲藕|素食平台核销",
                        "广发平台核销"
        ]

        # Get all indices for these projects
        indices = updated_df[~updated_df['项目名称'].isin(negative_projects)].index

        numeric_cols = [col for col in updated_df.columns 
                if col not in ['门店名称', '项目名称', '门店编码'] 
                ]
        # Convert all matching rows to negative
        updated_df.loc[indices, numeric_cols] = -updated_df.loc[indices, numeric_cols]
        
        # Group similar items before saving            
        updated_df  = group_similar_items(updated_df)

        # Save file
        safe_name = "".join(c for c in restaurant_name if c.isalnum() or c in (' ', '-', '_')).rstrip()
        output_file = f"final_output/{safe_name}_final.xlsx"
        updated_df.to_excel(output_file, index=False)
        print(f"Saved: {output_file}")

        # Apply formatting to specific rows
        total_diff = ["|__微信线上相关_合计/平台差异", 
                      "|__微信结账相关_合计/平台差异",
                      "|__抖音相关_合计/平台差异",
                      "|__招商券相关_合计/平台差异",
                      "|__支付宝线上相关_合计/平台差异",
                      "|__支付宝结账相关_合计/平台差异",
                      "|__美团券相关_合计/平台差异",
                      "|__美团结账相关_合计/平台差异",
                      "|__富有相关_合计/平台差异",
                      "|__银行卡相关_合计/平台差异",
                      "|__广发相关_合计/平台差异",
        ]
        
        # Load the workbook and apply formatting
        wb = load_workbook(output_file)
        ws = wb.active
        
        # Create light yellow fill
        light_yellow_fill = PatternFill(start_color="FFFF99", end_color="FFFF99", fill_type="solid")
        
        # Find rows with matching project names and format non-zero cells
        for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=False), start=2):  # Start from row 2 (skip header)
            # Check if the project name (first column) is in total_diff list
            project_name_cell = ws.cell(row=row_idx, column=1)  # Assuming 项目名称 is in column 1
            
            if project_name_cell.value in total_diff:
                # Format all non-zero numeric cells in this row (skip first few columns with text)
                for col_idx, cell in enumerate(row, start=1):
                    if col_idx > 2:  # Skip text columns (项目名称, 门店名称, etc.)
                        try:
                            if cell.value is not None and float(cell.value) != 0:
                                cell.fill = light_yellow_fill
                        except (ValueError, TypeError):
                            # Skip if cell value is not numeric
                            pass
        
        # Save the formatted workbook
        wb.save(output_file)
        wb.close()
        
        print(f"Saved with formatting: {output_file}")
    
    # Summary
    print(f"\n=== Summary ===")
    print(f"Restaurants processed: {len(restaurant_data)}")
    print(f"Restaurants with Douyin: {len([r for r in restaurant_data if r in douyin_data])}")
    print(f"Restaurants with Meituan pay: {len([r for r in restaurant_data if r in meituan_pay_data])}")
    print(f"Restaurants with Meituan groupbuy: {len([r for r in restaurant_data if r in meituan_groupbuy_data])}")
    print("All files saved in: final_output/")