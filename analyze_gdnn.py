import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

def main():
    print("Loading cleaned data...")
    # Đọc dữ liệu, nhớ ep kiểu datetime cho cột 'Ngày'
    df = pd.read_csv('cleaned_gdnn.csv', parse_dates=['Ngày'])
    
    # 1. TỔNG GIÁ TRỊ RÒNG TOÀN THỊ TRƯỜNG THEO NGÀY
    # Nhóm theo ngày và tính tổng giá trị ròng của tất cả các mã
    daily_net_value = df.groupby('Ngày')['Giá trị Ròng'].sum().reset_index()
    
    plt.figure(figsize=(12, 6))
    # Chia cho 1 tỷ (1e9) để hiển thị số dễ nhìn hơn (Tỷ VNĐ)
    plt.plot(daily_net_value['Ngày'], daily_net_value['Giá trị Ròng'] / 1e9, marker='o', linestyle='-', color='teal')
    plt.title('Tổng Giao Dịch Ròng Toàn Thị Trường Theo Ngày (Tỷ VNĐ)', fontsize=14, fontweight='bold')
    plt.xlabel('Ngày', fontsize=12)
    plt.ylabel('Giá Trị Ròng (Tỷ VNĐ)', fontsize=12)
    plt.grid(True, linestyle='--', alpha=0.7)
    # Vẽ đường số 0 màu đỏ để dễ nhận biết mua/bán ròng
    plt.axhline(0, color='red', linestyle='-', linewidth=1.2)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig('chart_daily_net_value.png', dpi=300)
    print("-> Đã lưu biểu đồ xu hướng theo ngày: 'chart_daily_net_value.png'")
    
    
    # 2. TOP 10 CỔ PHIẾU MUA RÒNG / BÁN RÒNG NHIỀU NHẤT TOÀN THỜI GIAN
    total_net_by_ticker = df.groupby('Mã CP')['Giá trị Ròng'].sum().reset_index()
    
    # Top 10 Mua Ròng (Giá trị dương lớn nhất)
    top_10_buy = total_net_by_ticker.sort_values(by='Giá trị Ròng', ascending=False).head(10)
    
    # Top 10 Bán Ròng (Giá trị âm lớn nhất)
    top_10_sell = total_net_by_ticker.sort_values(by='Giá trị Ròng', ascending=True).head(10)
    
    fig, axes = plt.subplots(1, 2, figsize=(15, 6))
    
    # Cột 1: Top Mua
    sns.barplot(x='Mã CP', y=top_10_buy['Giá trị Ròng'] / 1e9, data=top_10_buy, ax=axes[0], hue='Mã CP', palette='Greens_r', legend=False)
    axes[0].set_title('Top 10 Cổ Phiếu Mua Ròng Nhiều Nhất', fontweight='bold')
    axes[0].set_ylabel('Giá Trị Ròng (Tỷ VNĐ)')
    axes[0].set_xlabel('Mã Cổ Phiếu')
    
    # Cột 2: Top Bán
    sns.barplot(x='Mã CP', y=top_10_sell['Giá trị Ròng'] / 1e9, data=top_10_sell, ax=axes[1], hue='Mã CP', palette='Reds_r', legend=False)
    axes[1].set_title('Top 10 Cổ Phiếu Bán Ròng Nhiều Nhất', fontweight='bold')
    axes[1].set_ylabel('Giá Trị Ròng (Tỷ VNĐ)')
    axes[1].set_xlabel('Mã Cổ Phiếu')
    
    plt.tight_layout()
    plt.savefig('chart_top_10_buy_sell.png', dpi=300)
    print("-> Đã lưu biểu đồ Top 10 Mua/Bán: 'chart_top_10_buy_sell.png'")

if __name__ == "__main__":
    main()
