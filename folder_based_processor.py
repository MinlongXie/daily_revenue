import os
import pandas as pd
from pathlib import Path
from restaurant_excel_processor import process_restaurant_data, add_platform_row
from douyin_daily import process_douyin_data, process_douyin_maidan_data
from meituan_daily import process_meituan_groupbuy_data, process_meituan_pay_data
from jiezhang_daily import process_alipay_data, process_wechat_data
from yinlian_daily import process_unionpay_data
from xianshang_daily import process_wechat_online_data, process_alipay_online_data
from fuyou_daily import process_FuyouPay_data
from zhaoshang_daily import process_zhaoshang_data
from zhaoou_daily import process_zhaoou_data
from chongzhi_daily import process_chongzhi_cash_data, process_chongzhi_fy_data, process_chongzhi_wx_data, process_chongzhi_xyk_data, process_chongzhi_zfb_data
from catego import group_similar_items
from openpyxl import load_workbook
from openpyxl.styles import PatternFill
from guangfa_daily import process_guangfa_data
from meiwei_daily import process_meiwei_data
from xinye_daily import process_xinye_pay_data
from xinyequan_daily import process_xinyequan_pay_data
from xfquan_daily import process_xfquan_data
from yinlian_daily_hfh import process_unionpay_data_hfh
from jiaotong_daily import process_jiaotong_data
from gaode_daily import process_gaode_data


def get_restaurant_folders():
    """
    Get all folders in the current directory that contain restaurant data
    """
    current_dir = os.getcwd()
    folders = []
    
    for item in os.listdir(current_dir):
        if os.path.isdir(item) and not item.startswith('.'):
            # Check if folder contains restaurant-related files
            folder_path = os.path.join(current_dir, item)
            
            # Look for typical restaurant data structure
            has_restaurant_data = False
            try:
                files = os.listdir(folder_path)
                
                # Check for main restaurant summary file
                restaurant_files = [f for f in files if '单店日报明细一览表' in f and f.endswith('.xlsm')]
                
                # Check for platform data subfolder
                platform_subfolder = None
                for subitem in files:
                    subpath = os.path.join(folder_path, subitem)
                    if os.path.isdir(subpath) and '平台' in subitem:
                        platform_subfolder = subpath
                        break
                
                if restaurant_files and platform_subfolder:
                    has_restaurant_data = True
                    platform_files = os.listdir(platform_subfolder)
                    file_count = len([f for f in platform_files if f.endswith(('.xlsx', '.xls', '.csv'))])
                    
                    folders.append({
                        'name': item,
                        'path': folder_path,
                        'restaurant_file': restaurant_files[0],
                        'platform_folder': platform_subfolder,
                        'file_count': file_count
                    })
            except (PermissionError, FileNotFoundError):
                continue
    
    return sorted(folders, key=lambda x: x['name'])


def build_restaurant_file_paths(base_folder):
    """
    Build file paths based on the selected folder for restaurant processing
    """
    folder_name = os.path.basename(base_folder)
    
    # Find the main restaurant summary file
    files = os.listdir(base_folder)
    restaurant_file = None
    for f in files:
        if '单店日报明细一览表' in f and f.endswith('.xlsm'):
            restaurant_file = os.path.join(base_folder, f)
            break
    
    if not restaurant_file:
        raise FileNotFoundError("未找到单店日报明细一览表文件")
    
    # Find the platform data subfolder
    platform_folder = None
    for item in files:
        item_path = os.path.join(base_folder, item)
        if os.path.isdir(item_path) and '平台' in item:
            platform_folder = item_path
            break
    
    if not platform_folder:
        raise FileNotFoundError("未找到平台资料文件夹")
    
    print(f"主文件: {os.path.basename(restaurant_file)}")
    print(f"平台文件夹: {os.path.basename(platform_folder)}")
    
    # Build all file paths
    file_paths = {
        'restaurant_file': restaurant_file,
        'meituan_pay_file': os.path.join(platform_folder, "美团买单.xlsx"),
        'jiezhang_file': os.path.join(platform_folder, "微信支付宝结账.csv"),
        'xianshang_file': os.path.join(platform_folder, "微信支付宝线上.xlsx"),
        'fuyou_file': os.path.join(platform_folder, "富友.csv"),
        'chongzhi_file': os.path.join(platform_folder, "充值明细.xlsx"),
        'meiwei_file': os.path.join(platform_folder, "美味.csv"),
        'xinye_file' : os.path.join(platform_folder, "兴业买单.xlsx"),
        'xinyequan_file' : os.path.join(platform_folder, "兴业券.xlsx"),
        'xfquan_file' : os.path.join(platform_folder, "消费券.xlsx"),
        #'yinlian_hfh_file' : os.path.join(platform_folder, "华丰汇银联.xlsx"),
        "jiaotong_file" : os.path.join(platform_folder, "交行.csv"),
        "gaode_file" : os.path.join(platform_folder, "高德.xlsx"),
        "douyin_maidan_file" : os.path.join(platform_folder, "抖音买单.xlsx"),
        
    }
    
    # Multi-file lists
    file_paths['douyin_quan_file'] = [
        os.path.join(platform_folder, "抖音券.xlsx"),
        os.path.join(platform_folder, "抖音素菜馆.xlsx"),
        os.path.join(platform_folder, "抖音四哥酸菜鱼.xlsx")
    ]
    
    file_paths['meituan_groupbuy_file'] = [
        os.path.join(platform_folder, "美团券.xlsx"),
        os.path.join(platform_folder, "美团券四哥酸菜鱼.xlsx")
    ]
    
    file_paths['yinlian_file'] = [
        os.path.join(platform_folder, "银联集团1.xlsx"),
        os.path.join(platform_folder, "银联集团2.xlsx")
    ]
    
    file_paths['zhaoshang_file'] = [
        os.path.join(platform_folder, "佛山一招过.xls"),
        os.path.join(platform_folder, "广州一招过.xls"),
        os.path.join(platform_folder, "东莞一招过.xls")
    ]
    
    file_paths['zhaoou_file'] = [
        os.path.join(platform_folder, "德润素食招行门店数据统计.xlsx"),
        os.path.join(platform_folder, "广州客家班招行门店数据统计.xlsx"),
        os.path.join(platform_folder, "东莞招行门店数据统计.xlsx"),
        os.path.join(platform_folder, "佛山客家班招行门店数据统计.xlsx"),
    ]
    
    file_paths['guangfa_file'] = [
        os.path.join(platform_folder, "广发清远顺盈.xlsx"),
        os.path.join(platform_folder, "广发清远万达.xlsx"),
        os.path.join(platform_folder, "广发天河欢乐颂.xlsx"),
        os.path.join(platform_folder, "广发大石万民城.xlsx"),
        os.path.join(platform_folder, "广发恒宝广场.xlsx"),
        os.path.join(platform_folder, "广发荔胜广场.xlsx"),
        os.path.join(platform_folder, "广发流花中心.xlsx"),
    ]

    return file_paths


def check_restaurant_file_existence(file_paths):
    """
    Check which files exist and report missing ones for restaurant processing
    """
    print("\n=== 检查文件存在性 ===")
    
    existing_files = {}
    missing_files = []
    
    for key, path in file_paths.items():
        if isinstance(path, list):
            # Handle file lists
            existing_list = []
            for p in path:
                if os.path.exists(p):
                    existing_list.append(p)
                    print(f"✅ {os.path.basename(p)}")
                else:
                    print(f"❌ {os.path.basename(p)} (缺失)")
                    missing_files.append(os.path.basename(p))
            existing_files[key] = existing_list
        else:
            # Handle single files
            if os.path.exists(path):
                existing_files[key] = path
                print(f"✅ {os.path.basename(path)}")
            else:
                existing_files[key] = None
                print(f"❌ {os.path.basename(path)} (缺失)")
                missing_files.append(os.path.basename(path))
    
    if missing_files:
        print(f"\n⚠️  警告: {len(missing_files)} 个文件缺失")
        print("缺失的文件:", ", ".join(missing_files))
        
        proceed = input("\n是否继续处理现有文件? (y/n): ").strip().lower()
        if proceed not in ['y', 'yes', '是']:
            return None
    else:
        print(f"\n✅ 所有文件都存在!")
    
    return existing_files


def choose_restaurant_folder():
    """
    Interactive restaurant folder selection
    """
    print("=== 餐厅数据处理系统 ===")
    print("正在扫描餐厅数据文件夹...")
    
    folders = get_restaurant_folders()
    
    if not folders:
        print("当前目录下没有找到包含餐厅数据的文件夹。")
        print("请确保文件夹包含:")
        print("- 单店日报明细一览表.xlsm")
        print("- 平台资料文件夹 (包含抖音.xlsx, 美团买单.xlsx等)")
        return None
    
    print(f"\n找到 {len(folders)} 个餐厅数据文件夹:")
    for i, folder in enumerate(folders, 1):
        print(f"  {i}. {folder['name']}")
        print(f"     主文件: {folder['restaurant_file']}")
        print(f"     平台文件: {folder['file_count']} 个")
    
    while True:
        try:
            choice = input(f"\n请选择要处理的文件夹 (1-{len(folders)}): ").strip()
            choice_num = int(choice)
            
            if 1 <= choice_num <= len(folders):
                selected_folder = folders[choice_num - 1]
                print(f"\n已选择文件夹: {selected_folder['name']}")
                return selected_folder['path']
            else:
                print(f"请输入 1 到 {len(folders)} 之间的数字。")
        except ValueError:
            print("请输入有效的数字。")
        except KeyboardInterrupt:
            print("\n操作已取消。")
            return None


def process_restaurant_folder(folder_path):
    """
    Process restaurant data from the selected folder
    """
    if not folder_path:
        return None
    
    folder_name = os.path.basename(folder_path)
    print(f"\n=== 处理餐厅文件夹: {folder_name} ===")
    
    try:
        # Build file paths
        file_paths = build_restaurant_file_paths(folder_path)
        
        # Check file existence
        existing_files = check_restaurant_file_existence(file_paths)
        if existing_files is None:
            return None
        
        print(f"\n开始处理门店日明细数据...")
        
        # Process all data
        restaurant_data = process_restaurant_data(existing_files.get('restaurant_file'))
        
        # Process platform data
        platform_data = {}
        
        if existing_files.get('douyin_quan_file'):
            print("Processing Douyin data...")
            platform_data['douyin_quan'] = process_douyin_data(existing_files.get('douyin_quan_file'))

        if existing_files.get('douyin_maidan_file'):
            print("Processing Douyin Maidan data...")
            platform_data['douyin_maidan'] = process_douyin_maidan_data(existing_files.get('douyin_maidan_file'))
        
        if existing_files.get('meituan_pay_file'):
            print("Processing Meituan pay data...")
            platform_data['meituan_pay'] = process_meituan_pay_data(existing_files.get('meituan_pay_file'))
        
        if existing_files.get('meituan_groupbuy_file'):
            print("Processing Meituan groupbuy data...")
            platform_data['meituan_groupbuy'] = process_meituan_groupbuy_data(existing_files.get('meituan_groupbuy_file'))
        
        if existing_files.get('jiezhang_file'):
            print("Processing Jiezhang data...")
            platform_data['jiezhang_wechat'] = process_wechat_data(existing_files.get('jiezhang_file'))
            platform_data['jiezhang_alipay'] = process_alipay_data(existing_files.get('jiezhang_file'))
        
        if existing_files.get('yinlian_hfh_file'):
            print("Processing Yinlian_hfh data...")
            platform_data['yinlian_hfh'] = process_unionpay_data_hfh(existing_files.get('yinlian_hfh_file'))

        if existing_files.get('yinlian_file'):
            print("Processing Yinlian data...")
            platform_data['yinlian'] = process_unionpay_data(existing_files.get('yinlian_file'))
        
        if existing_files.get('xianshang_file'):
            print("Processing Xianshang data...")
            platform_data['xianshang_wechat'] = process_wechat_online_data(existing_files.get('xianshang_file'))
            platform_data['xianshang_alipay'] = process_alipay_online_data(existing_files.get('xianshang_file'))
        
        if existing_files.get('fuyou_file'):
            print("Processing Fuyou data...")
            platform_data['fuyou'] = process_FuyouPay_data(existing_files.get('fuyou_file'))
        
        if existing_files.get('zhaoshang_file'):
            print("Processing Zhaoshang data...")
            platform_data['zhaoshang'] = process_zhaoshang_data(existing_files.get('zhaoshang_file'))
        
        if existing_files.get('zhaoou_file'):
            print("Processing Zhaoou data...")
            platform_data['zhaoou'] = process_zhaoou_data(existing_files.get('zhaoou_file'))
        
        if existing_files.get('chongzhi_file'):
            print("Processing Chongzhi data...")
            platform_data['chongzhi_cash'] = process_chongzhi_cash_data(existing_files.get('chongzhi_file'))
            platform_data['chongzhi_zfb'] = process_chongzhi_zfb_data(existing_files.get('chongzhi_file'))
            platform_data['chongzhi_wx'] = process_chongzhi_wx_data(existing_files.get('chongzhi_file'))
            platform_data['chongzhi_fy'] = process_chongzhi_fy_data(existing_files.get('chongzhi_file'))
            platform_data['chongzhi_xyk'] = process_chongzhi_xyk_data(existing_files.get('chongzhi_file'))

        if existing_files.get('guangfa_file'):
            print("Processing guangfa data...")
            platform_data['guangfa'] = process_guangfa_data(existing_files.get('guangfa_file'))

        if existing_files.get('meiwei_file'):
            print("Processing meiwei data...")
            platform_data['meiwei'] = process_meiwei_data(existing_files.get('meiwei_file'))

        if existing_files.get('xinye_file'):
            print("Processing xinye data...")
            platform_data['xinye'] = process_xinye_pay_data(existing_files.get('xinye_file'))

        if existing_files.get('xinyequan_file'):
            print("Processing xinyequan data...")
            platform_data['xinyequan'] = process_xinyequan_pay_data(existing_files.get('xinyequan_file'))

        if existing_files.get('xfquan_file'):
            print("Processing xfquan data...")
            platform_data['xfquan'] = process_xfquan_data(existing_files.get('xfquan_file'))
            
        if existing_files.get('jiaotong_file'):
            print("Processing jiaotong data...")
            platform_data['jiaotong'] = process_jiaotong_data(existing_files.get('jiaotong_file'))
            
        if existing_files.get('gaode_file'):
            print("Processing gaode data...")
            platform_data['gaode'] = process_gaode_data(existing_files.get('gaode_file'))
            
        # Create output directory
        output_dir = f"{folder_name}_日明细对照"
        os.makedirs(output_dir, exist_ok=True)
        
        # Process each restaurant
        print("\nGenerating final files...")
        for restaurant_name, restaurant_df in restaurant_data.items():
            updated_df = restaurant_df.copy()
            
            # Get date columns
            date_columns = [col for col in updated_df.columns 
                           if col not in ['门店名称', '项目名称', '门店编码'] 
                           and (any(char.isdigit() for char in str(col)) if isinstance(col, str) else False)]
            
            # Add platform rows
            if 'douyin_quan' in platform_data and restaurant_name in platform_data['douyin_quan']:
                updated_df = add_platform_row(updated_df, restaurant_name, '抖音券平台核销', 
                                            platform_data['douyin_quan'][restaurant_name], date_columns)

            if 'douyin_maidan' in platform_data and restaurant_name in platform_data['douyin_maidan']:
                updated_df = add_platform_row(updated_df, restaurant_name, '抖音买单平台核销', 
                                            platform_data['douyin_maidan'][restaurant_name], date_columns)                
            
            if 'meituan_pay' in platform_data and restaurant_name in platform_data['meituan_pay']:
                updated_df = add_platform_row(updated_df, restaurant_name, '美团结账平台核销', 
                                            platform_data['meituan_pay'][restaurant_name], date_columns)
            
            if 'meituan_groupbuy' in platform_data and restaurant_name in platform_data['meituan_groupbuy']:
                updated_df = add_platform_row(updated_df, restaurant_name, '美团券平台核销', 
                                            platform_data['meituan_groupbuy'][restaurant_name], date_columns)
                
            if 'jiezhang_wechat' in platform_data and restaurant_name in platform_data['jiezhang_wechat']:
                updated_df = add_platform_row(updated_df, restaurant_name, '微信结账平台核销', 
                                            platform_data['jiezhang_wechat'][restaurant_name], date_columns)
                
            if 'jiezhang_alipay' in platform_data and restaurant_name in platform_data['jiezhang_alipay']:
                updated_df = add_platform_row(updated_df, restaurant_name, '支付宝结账平台核销', 
                                            platform_data['jiezhang_alipay'][restaurant_name], date_columns)
                
            if 'yinlian' in platform_data and restaurant_name in platform_data['yinlian']:
                updated_df = add_platform_row(updated_df, restaurant_name, '银联平台核销', 
                                            platform_data['yinlian'][restaurant_name], date_columns)
                
            if 'yinlian_hfh' in platform_data and restaurant_name in platform_data['yinlian_hfh']:
                updated_df = add_platform_row(updated_df, restaurant_name, '银联华丰汇平台核销', 
                                            platform_data['yinlian_hfh'][restaurant_name], date_columns)
                
            if 'xianshang_wechat' in platform_data and restaurant_name in platform_data['xianshang_wechat']:
                updated_df = add_platform_row(updated_df, restaurant_name, '微信线上平台核销', 
                                            platform_data['xianshang_wechat'][restaurant_name], date_columns)
                
            if 'xianshang_alipay' in platform_data and restaurant_name in platform_data['xianshang_alipay']:
                updated_df = add_platform_row(updated_df, restaurant_name, '支付宝线上平台核销', 
                                            platform_data['xianshang_alipay'][restaurant_name], date_columns)
                
            if 'fuyou' in platform_data and restaurant_name in platform_data['fuyou']:
                updated_df = add_platform_row(updated_df, restaurant_name, '富有平台核销', 
                                            platform_data['fuyou'][restaurant_name], date_columns)
                
            if 'zhaoshang' in platform_data and restaurant_name in platform_data['zhaoshang']:
                updated_df = add_platform_row(updated_df, restaurant_name, '招商一招过平台核销', 
                                            platform_data['zhaoshang'][restaurant_name], date_columns)
                
            if 'zhaoou' in platform_data and restaurant_name in platform_data['zhaoou']:
                updated_df = add_platform_row(updated_df, restaurant_name, '招商莲藕|素食平台核销', 
                                            platform_data['zhaoou'][restaurant_name], date_columns)

            if 'chongzhi_cash' in platform_data and restaurant_name in platform_data['chongzhi_cash']:
                updated_df = add_platform_row(updated_df, restaurant_name, '现金充值', 
                                            platform_data['chongzhi_cash'][restaurant_name], date_columns)

            if 'chongzhi_zfb' in platform_data and restaurant_name in platform_data['chongzhi_zfb']:
                updated_df = add_platform_row(updated_df, restaurant_name, '支付宝充值', 
                                            platform_data['chongzhi_zfb'][restaurant_name], date_columns)

            if 'chongzhi_wx' in platform_data and restaurant_name in platform_data['chongzhi_wx']:
                updated_df = add_platform_row(updated_df, restaurant_name, '微信充值', 
                                            platform_data['chongzhi_wx'][restaurant_name], date_columns)

            if 'chongzhi_fy' in platform_data and restaurant_name in platform_data['chongzhi_fy']:
                updated_df = add_platform_row(updated_df, restaurant_name, '富有支付充值', 
                                            platform_data['chongzhi_fy'][restaurant_name], date_columns)

            if 'chongzhi_xyk' in platform_data and restaurant_name in platform_data['chongzhi_xyk']:
                updated_df = add_platform_row(updated_df, restaurant_name, '信用卡充值', 
                                            platform_data['chongzhi_xyk'][restaurant_name], date_columns)
                
            if 'guangfa' in platform_data and restaurant_name in platform_data['guangfa']:
                updated_df = add_platform_row(updated_df, restaurant_name, '广发平台核销', 
                                            platform_data['guangfa'][restaurant_name], date_columns)

            if 'meiwei' in platform_data and restaurant_name in platform_data['meiwei']:
                updated_df = add_platform_row(updated_df, restaurant_name, '美味平台核销', 
                                            platform_data['meiwei'][restaurant_name], date_columns)

            if 'xinye' in platform_data and restaurant_name in platform_data['xinye']:
                updated_df = add_platform_row(updated_df, restaurant_name, '兴业买单平台核销', 
                                            platform_data['xinye'][restaurant_name], date_columns)
                
            if 'xinyequan' in platform_data and restaurant_name in platform_data['xinyequan']:
                updated_df = add_platform_row(updated_df, restaurant_name, '兴业券平台核销', 
                                            platform_data['xinyequan'][restaurant_name], date_columns) 
                  
            if 'xfquan' in platform_data and restaurant_name in platform_data['xfquan']:
                updated_df = add_platform_row(updated_df, restaurant_name, '消费券平台核销', 
                                            platform_data['xfquan'][restaurant_name], date_columns)   
                
            if 'jiaotong' in platform_data and restaurant_name in platform_data['jiaotong']:
                updated_df = add_platform_row(updated_df, restaurant_name, '交行平台核销', 
                                            platform_data['jiaotong'][restaurant_name], date_columns)   

            if 'gaode' in platform_data and restaurant_name in platform_data['gaode']:
                updated_df = add_platform_row(updated_df, restaurant_name, '高德平台核销', 
                                            platform_data['gaode'][restaurant_name], date_columns)   
                
            # Remove columns where the column name is NaN
            if len(updated_df.columns) > 4:
                updated_df = updated_df.drop(updated_df.columns[[3, 4]], axis=1)
            
            # List of project names that should be converted to negative
            negative_projects = ["抖音券平台核销", 
                            "抖音买单平台核销",     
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
                            "广发平台核销",
                            "美味平台核销",
                            "兴业买单平台核销",
                            "兴业券平台核销",
                            "消费券平台核销",
                            "银联华丰汇平台核销",
                            "交行平台核销",
                            "高德平台核销",
            ]

            # Get all indices for these projects
            indices = updated_df[~updated_df['项目名称'].isin(negative_projects)].index

            numeric_cols = [col for col in updated_df.columns 
                    if col not in ['门店名称', '项目名称', '门店编码'] 
                    ]
            # Convert all matching rows to negative
            updated_df.loc[indices, numeric_cols] = -updated_df.loc[indices, numeric_cols]
            
            # Group similar items before saving            
            updated_df = group_similar_items(updated_df)

            # Save file
            safe_name = "".join(c for c in restaurant_name if c.isalnum() or c in (' ', '-', '_')).rstrip()
            output_file = f"{output_dir}/{safe_name}_final.xlsx"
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
                          "|__美味相关_合计/平台差异",
                          "|__兴业相关_合计/平台差异",
                          "|__交行相关_合计/平台差异",
                          "|__高德相关_合计/平台差异",
            ]
            
            # Load the workbook and apply formatting
            wb = load_workbook(output_file)
            ws = wb.active
            
            # Create light yellow fill
            light_yellow_fill = PatternFill(start_color="FFFF99", end_color="FFFF99", fill_type="solid")
            
            # Find rows with matching project names and format non-zero cells
            for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=False), start=2):
                project_name_cell = ws.cell(row=row_idx, column=1)
                
                if project_name_cell.value in total_diff:
                    for col_idx, cell in enumerate(row, start=1):
                        if col_idx > 2:
                            try:
                                if cell.value is not None and float(cell.value) != 0:
                                    cell.fill = light_yellow_fill
                            except (ValueError, TypeError):
                                pass
            
            # Save the formatted workbook
            wb.save(output_file)
            wb.close()
            
            print(f"Saved with formatting: {output_file}")
        
        # Summary
        print(f"\n=== Summary ===")
        print(f"Restaurants processed: {len(restaurant_data)}")
        processed_platforms = sum(1 for key in platform_data.keys() if platform_data[key])
        print(f"Platform data types processed: {processed_platforms}")
        print(f"Output directory: {output_dir}/")
        
        return True
            
    except Exception as e:
        print(f"\n❌ 处理过程中出现错误: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


def batch_process_all_restaurant_folders():
    """
    Process all available restaurant folders automatically
    """
    folders = get_restaurant_folders()
    
    if not folders:
        print("没有找到包含餐厅数据的文件夹。")
        return
    
    print(f"找到 {len(folders)} 个餐厅文件夹，将依次处理...")
    
    results = {}
    
    for folder in folders:
        print(f"\n{'='*60}")
        print(f"正在处理: {folder['name']}")
        print(f"{'='*60}")
        
        try:
            result = process_restaurant_folder(folder['path'])
            results[folder['name']] = {
                'success': result is not None,
                'result': result
            }
        except Exception as e:
            print(f"处理 {folder['name']} 时出错: {str(e)}")
            results[folder['name']] = {'success': False, 'error': str(e)}
    
    # Summary
    print(f"\n{'='*60}")
    print("批量处理完成汇总:")
    print(f"{'='*60}")
    
    successful = 0
    for folder_name, result in results.items():
        status = "✅ 成功" if result['success'] else "❌ 失败"
        print(f"{folder_name}: {status}")
        if result['success']:
            successful += 1
    
    print(f"\n成功处理: {successful}/{len(folders)} 个文件夹")


# Main execution
if __name__ == "__main__":
    print("=== 门店日明细数据处理系统 ===")
    print("选择处理模式:")
    print("1. 选择单个文件夹处理")
    print("2. 批量处理所有文件夹")
    print("3. 退出")
    
    while True:
        try:
            mode = input("\n请选择模式 (1-3): ").strip()
            
            if mode == '1':
                # Single folder processing
                selected_folder = choose_restaurant_folder()
                if selected_folder:
                    result = process_restaurant_folder(selected_folder)
                    if result:
                        print("\n处理成功完成!")
                break
                
            elif mode == '2':
                # Batch processing
                confirm = input("确定要批量处理所有餐厅文件夹吗? (y/n): ").strip().lower()
                if confirm in ['y', 'yes', '是']:
                    batch_process_all_restaurant_folders()
                break
                
            elif mode == '3':
                print("退出程序。")
                break
                
            else:
                print("请输入 1、2 或 3。")
                
        except KeyboardInterrupt:
            print("\n程序已退出。")
            break
        except Exception as e:
            print(f"发生错误: {str(e)}")
            break