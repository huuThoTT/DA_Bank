import pandas as pd
from vnstock import Vnstock
import time

def fetch_banking_prices(start_date, end_date):
    # Danh sách các mã Ngân Hàng trọng điểm
    banks = ['VCB', 'BID', 'CTG', 'TCB', 'MBB', 'VPB', 'ACB', 'STB', 'HDB', 'SHB', 'VIB', 'MSB', 'SSB', 'EIB', 'OCB', 'LPB', 'TPB']
    dfs = []
    
    print("Bắt đầu tải Dữ liệu Giá Cổ phiếu Ngân hàng từ vnstock (Nguồn KBS)...")
    for bank in banks:
        print(f"Đang tải {bank}...")
        try:
            stock = Vnstock().stock(symbol=bank, source='KBS')
            df = stock.quote.history(start=start_date, end=end_date)
            
            if not df.empty:
                df['Mã CP'] = bank
                dfs.append(df)
            else:
                print(f"Không có dữ liệu cho {bank}")
                
            time.sleep(1) # Tránh bị rate limit bởi server
        except Exception as e:
            print(f"Lỗi khi tải {bank}: {e}")
            
    if dfs:
        all_prices = pd.concat(dfs, ignore_index=True)
        # vnstock trả về cột 'time', 'open', 'high', 'low', 'close', 'volume'
        if 'time' in all_prices.columns:
            all_prices = all_prices.rename(columns={'time': 'Ngày'})
            # Ép kiểu datetime về dạng date (bỏ giờ, phút) để dễ merge với data GDNN
            all_prices['Ngày'] = pd.to_datetime(all_prices['Ngày']).dt.normalize()
            return all_prices
    return None

def main():
    print("Đang đọc dữ liệu Khối ngoại (cleaned_gdnn.csv)...")
    df_gdnn = pd.read_csv('cleaned_gdnn.csv', parse_dates=['Ngày'])
    df_gdnn['Ngày'] = pd.to_datetime(df_gdnn['Ngày']).dt.normalize()
    
    # Lấy khoảng thời gian từ data GDNN để tải giá cho khớp
    start_date = df_gdnn['Ngày'].min().strftime('%Y-%m-%d')
    end_date = df_gdnn['Ngày'].max().strftime('%Y-%m-%d')
    print(f"Khoảng thời gian cần quét: {start_date} đến {end_date}")
    
    # Lấy dữ liệu giá
    df_prices = fetch_banking_prices(start_date, end_date)
    
    if df_prices is not None:
        print(f"\nĐã tải xong giá! Tổng số dòng giá: {len(df_prices)}")
        
        print("Đang gộp (merge) 2 tập dữ liệu...")
        banks = ['VCB', 'BID', 'CTG', 'TCB', 'MBB', 'VPB', 'ACB', 'STB', 'HDB', 'SHB', 'VIB', 'MSB', 'SSB', 'EIB', 'OCB', 'LPB', 'TPB']
        df_gdnn_banks = df_gdnn[df_gdnn['Mã CP'].isin(banks)]
        
        # Merge (Inner join trên Ngày và Mã CP)
        merged_df = pd.merge(df_gdnn_banks, df_prices, on=['Ngày', 'Mã CP'], how='inner')
        
        print("\n=== KẾT QUẢ GỘP (MERGE) ===")
        print(merged_df.info())
        print("\nXem thử 5 dòng đầu:")
        print(merged_df.head())
        
        merged_filename = 'banking_merged_data.csv'
        merged_df.to_csv(merged_filename, index=False)
        print(f"\n✅ THÀNH CÔNG! Đã lưu tập dữ liệu chuẩn cho Machine Learning tại: {merged_filename}")
    else:
        print("❌ Lỗi: Không tải được thông tin Giá cổ phiếu nào.")

if __name__ == "__main__":
    main()
