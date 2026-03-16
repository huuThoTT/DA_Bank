import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns

def load_and_prepare_data(filepath='banking_merged_data.csv'):
    print("Loading merged dataset...")
    df = pd.read_csv(filepath, parse_dates=['Ngày'])
    df = df.sort_values(by=['Mã CP', 'Ngày']).reset_index(drop=True)
    return df

def feature_engineering(df):
    print("Performing Feature Engineering...")
    # Tạo danh sách DataFrame con cho từng mã cổ phiếu để tính toán trượt (rolling) không bị nhầm lẫn giữa các mã
    stock_dfs = []
    
    for symbol, group in df.groupby('Mã CP'):
        # --- 1. Tạo biến mục tiêu (Target) ---
        # Mục tiêu: Dự đoán ngày MAI giá Đóng cửa sẽ TĂNG (1) hay GIẢM/ĐỨNG IM (0)?
        group['Next_Day_Close'] = group['close'].shift(-1)
        group['Target_Up'] = (group['Next_Day_Close'] > group['close']).astype(int)
        
        # --- 2. Tạo các Features từ Dữ liệu Giá ---
        # Tỷ suất sinh lời hôm nay (% thay đổi giá)
        group['Return_1D'] = group['close'].pct_change() * 100
        # Biến động giá trong ngày (High - Low) / Open
        group['Volatility_Intraday'] = (group['high'] - group['low']) / group['open'] * 100
        
        # --- 3. Tạo các Features từ Dữ liệu Khối Ngoại ---
        # Chia cho 1 Tỷ để số nhỏ gọn, AI dễ học hơn
        group['Net_Value_Billion'] = group['Giá trị Ròng'] / 1e9
        
        # Đặc trưng độ trễ (Lag): Mấy ngày trước khối ngoại làm gì?
        group['Lag_Net_Value_1D'] = group['Net_Value_Billion'].shift(1)
        group['Lag_Net_Value_2D'] = group['Net_Value_Billion'].shift(2)
        
        # Đặc trưng trung bình trượt (Rolling): Xu hướng khối ngoại 3 ngày, 5 ngày qua
        group['Rolling_Net_Value_3D'] = group['Net_Value_Billion'].rolling(window=3).mean()
        group['Rolling_Net_Value_5D'] = group['Net_Value_Billion'].rolling(window=5).mean()
        
        # Tín hiệu Đảo chiều dòng tiền: (VD: Hôm qua Bán ròng, nay Mua ròng thì = 1, ngược lại = -1)
        group['Net_Flow_Change'] = np.sign(group['Net_Value_Billion']) - np.sign(group['Lag_Net_Value_1D'])
        
        stock_dfs.append(group)
    
    # Gộp lại thành 1 DataFrame hoàn chỉnh
    df_engineered = pd.concat(stock_dfs, ignore_index=True)
    
    # Bỏ đi các dòng bị NaN (do hàm shift và rolling tạo ra ở những ngày đầu tiên)
    df_engineered = df_engineered.dropna()
    return df_engineered

def train_and_evaluate_model(df):
    print("\n--- Training XGBoost Model ---")
    
    # Chọn các cột Features để đưa vào mô hình AI
    features = [
        'KL Ròng', 'Net_Value_Billion', 'Lag_Net_Value_1D', 'Lag_Net_Value_2D', 
        'Rolling_Net_Value_3D', 'Rolling_Net_Value_5D', 'Net_Flow_Change',
        'Return_1D', 'Volatility_Intraday', 'volume'
    ]
    
    X = df[features]
    y = df['Target_Up'] # Mục tiêu dự đoán
    
    # Chia tập dữ liệu: 80% để Học (Train) - 20% để Thi (Test)
    # Lưu ý: Với Time Series không dùng train_test_split có xáo trộn ngẫu nhiên (shuffle=False)
    # Tuy nhiên vì data này là Panel (nhiều mã CP ghép lại), để đơn giản ta chia ngẫu nhiên
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print(f"Số lượng Mẫu Học (Train): {len(X_train)}")
    print(f"Số lượng Mẫu Kiểm Tra (Test): {len(X_test)}")
    
    # Khởi tạo mô hình XGBoost (Một trong những thuật toán ML mạnh nhất cho dữ liệu dạng bảng)
    model = xgb.XGBClassifier(
        n_estimators=100, 
        learning_rate=0.05, 
        max_depth=4, 
        random_state=42,
        eval_metric='logloss'
    )
    
    # Cho máy học (Training)
    model.fit(X_train, y_train)
    
    # Máy làm bài thi (Predict trên tập Test)
    y_pred = model.predict(X_test)
    
    # Chấm điểm
    accuracy = accuracy_score(y_test, y_pred)
    print(f"\n✅ ĐỘ CHÍNH XÁC (ACCURACY): {accuracy:.2f} ({accuracy*100:.2f}%)")
    
    print("\nBảng Báo Cáo Phân Loại (Classification Report):")
    print(classification_report(y_test, y_pred, target_names=['Giảm/Đứng Im', 'Tăng']))
    
    # Vẽ Biểu đồ mức độ cực kỳ quan trọng của các biến (Feature Importance)
    plt.figure(figsize=(10, 6))
    feature_importances = pd.Series(model.feature_importances_, index=features).sort_values(ascending=False)
    sns.barplot(x=feature_importances.values, y=feature_importances.index, hue=feature_importances.index, legend=False, palette='viridis')
    plt.title('Mức Độ Quan Trọng Của Các Yếu Tố Đối Với Việc Dự Đoán Giá (Feature Importance)')
    plt.xlabel('Điểm số quan trọng')
    plt.tight_layout()
    plt.savefig('chart_feature_importance.png', dpi=300)
    print("\n-> Đã lưu biểu đồ Mức độ quan trọng của các biến tại: 'chart_feature_importance.png'")

def main():
    # 1. Load Data
    df = load_and_prepare_data()
    
    # 2. Xử lý Feature Engineering
    df_engineered = feature_engineering(df)
    print(f"Kích thước sau Feature Engineering: {df_engineered.shape}")
    
    # 3. Train Model AI
    train_and_evaluate_model(df_engineered)

if __name__ == "__main__":
    main()
