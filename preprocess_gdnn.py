import pandas as pd
import os

# Đường dẫn tới file gốc
input_file = "historical_gdnn.csv"
output_file = "cleaned_gdnn.csv"

def preprocess_data():
    if not os.path.exists(input_file):
        print(f"Error: Could not find {input_file}")
        return

    print("Loading raw data...")
    # Load dataset
    df = pd.read_csv(input_file)
    print(f"Original shape: {df.shape}")

    # 1. Loại bỏ các dòng trùng lặp (nếu có do chạy lệnh nhiều lần hoặc lỗi lưu trùng)
    df = df.drop_duplicates()
    print(f"Shape after dropping duplicates: {df.shape}")

    # 2. Xử lý kiểu dữ liệu ngày tháng (Datetime)
    # Cột 'Ngày' đang ở dạng string "dd/mm/yyyy", chuyển về chuẩn Datetime
    df['Ngày'] = pd.to_datetime(df['Ngày'], format="%d/%m/%Y")

    # 3. Đảm bảo các cột số liệu đúng định dạng int/float
    numeric_columns = ['KL Mua', 'Giá trị Mua', 'KL Bán', 'Giá trị Bán', 'KL Ròng', 'Giá trị Ròng']
    for col in numeric_columns:
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0).astype('int64')

    # 4. Sắp xếp dữ liệu theo thứ tự thời gian (từ cũ đến mới), sau đó theo Mã Cổ Phiếu
    df = df.sort_values(by=['Ngày', 'Mã CP'], ascending=[True, True])

    # 5. Xuất ra file mới đã dọn dẹp (Lưu ý: Không xuất index để file CSV gọn đẹp)
    df.to_csv(output_file, index=False)
    
    print("\nPre-processing Summary:")
    print("-------------------------")
    print(df.info())
    print("\nData preview:")
    print(df.head())
    print(f"\nSuccess! Cleaned data saved to: {output_file}")

if __name__ == "__main__":
    preprocess_data()
