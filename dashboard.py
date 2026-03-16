import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Cấu hình trang
st.set_page_config(page_title="Banking Foreign Trading Dashboard", layout="wide")

# Tiêu đề
st.title("🏦 Dashboard Phân Tích Dòng Vốn Ngoại - Ngành Ngân Hàng")
st.markdown("Dashboard này giúp trực quan hóa mối tương quan giữa **Dòng Tiền Khối Ngoại** (Net Flow) và **Biến động Giá Cổ Phiếu** (Stock Price) của 17 Ngân hàng lớn nhất trong 1 năm qua.")

# Load dữ liệu
@st.cache_data
def load_data():
    df = pd.read_csv('banking_merged_data_with_sentiment.csv', parse_dates=['Ngày'])
    df = df.sort_values('Ngày')
    # Tính luỹ kế giá trị ròng từ đầu năm
    df['Luỹ Kế Ròng'] = df.groupby('Mã CP')['Giá trị Ròng'].cumsum()
    return df

try:
    df = load_data()
except FileNotFoundError:
    st.error("Không tìm thấy file dữ liệu 'banking_merged_data_with_sentiment.csv'. Vui lòng chạy quy trình nlp_sentiment.py và merge trước.")
    st.stop()

# Sidebar: Bảng điều khiển
st.sidebar.header("Bảng Điều Khiển")
tickers = df['Mã CP'].unique().tolist()
selected_ticker = st.sidebar.selectbox("Chọn Mã Cổ Phiếu Ngân Hàng:", tickers, index=tickers.index('VCB') if 'VCB' in tickers else 0)

# Lọc dữ liệu theo mã cổ phiếu được chọn
df_selected = df[df['Mã CP'] == selected_ticker].copy()

# Metric tổng quan
st.subheader(f"Tổng Quan Cổ Phiếu: {selected_ticker}")
col1, col2, col3, col4 = st.columns(4)

current_price = df_selected['close'].iloc[-1]
start_price = df_selected['close'].iloc[0]
pct_change = ((current_price - start_price) / start_price) * 100

total_net = df_selected['Giá trị Ròng'].sum() / 1e9  # Tỷ VNĐ
max_net_day = df_selected.loc[df_selected['Giá trị Ròng'].idxmax()]
min_net_day = df_selected.loc[df_selected['Giá trị Ròng'].idxmin()]

col1.metric("Giá Hiện Tại", f"{current_price:,.0f} VNĐ", f"{pct_change:.2f}% (1 Năm)")
col2.metric("Tổng Mua/Bán Ròng (1 Năm)", f"{total_net:,.0f} Tỷ", "Khối Ngoại")
col3.metric("Phiên Gom Mạnh Nhất", f"{max_net_day['Giá trị Ròng']/1e9:,.0f} Tỷ", max_net_day['Ngày'].strftime('%d-%m-%Y'))
col4.metric("Phiên Xả Mạnh Nhất", f"{min_net_day['Giá trị Ròng']/1e9:,.0f} Tỷ", min_net_day['Ngày'].strftime('%d-%m-%Y'))

st.markdown("---")

# Vẽ Biểu đồ Kép (Dual Axis Chart) với Plotly
st.subheader(f"Mối Tương Quan 1: Giá Cổ Phiếu vs Dòng Tiền Khối Ngoại ({selected_ticker})")

# Tạo 2 trục Y
fig = make_subplots(specs=[[{"secondary_y": True}]])

# 1. Vẽ Giá Cổ Phiếu (Line chart) trên trục Y thứ nhất (Bên trái)
fig.add_trace(
    go.Scatter(x=df_selected['Ngày'], y=df_selected['close'], name="Giá Đóng Cửa", line=dict(color='blue', width=2)),
    secondary_y=False,
)

# 2. Vẽ Giá Trị Ròng (Bar chart) trên trục Y thứ hai (Bên phải)
# Đổi màu xanh cho Mua Ròng (>0), Đỏ cho Bán Ròng (<0)
colors = ['green' if val > 0 else 'red' for val in df_selected['Giá trị Ròng']]
fig.add_trace(
    go.Bar(x=df_selected['Ngày'], y=df_selected['Giá trị Ròng'] / 1e9, name="Giá Trị Ròng (Tỷ VNĐ)", marker_color=colors, opacity=0.6),
    secondary_y=True,
)

# Thêm đường số 0
fig.add_hline(y=0, line_dash="dash", line_color="black", secondary_y=True)

# Tùy chỉnh Layout
fig.update_layout(
    height=500,
    hovermode="x unified",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
)

fig.update_yaxes(title_text="<b>Giá Cổ Phiếu</b> (VNĐ)", secondary_y=False)
fig.update_yaxes(title_text="<b>Giá Trị Ròng</b> (Tỷ VNĐ)", secondary_y=True)

st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# BIỂU ĐỒ MỚI: SENTIMENT SCORE
st.subheader(f"Mối Tương Quan 2: Tác động của Tin Tức (AI Sentiment) đến Giá Cổ Phiếu")

fig_sentiment = make_subplots(specs=[[{"secondary_y": True}]])

# Line Cổ phiếu
fig_sentiment.add_trace(
    go.Scatter(x=df_selected['Ngày'], y=df_selected['close'], name="Giá Đóng Cửa", line=dict(color='blue', width=2)),
    secondary_y=False,
)

# Line Sentiment (Tạo màu theo độ lớn)
fig_sentiment.add_trace(
    go.Scatter(x=df_selected['Ngày'], y=df_selected['Sentiment_MA3'], name="Chỉ số Cảm Xúc NLP (Trung bình 3 ngày)", 
               fill='tozeroy', line=dict(color='orange', width=2), mode='lines'),
    secondary_y=True,
)

# Cột mốc số 0 (Trung lập)
fig_sentiment.add_hline(y=0, line_dash="dot", line_color="black", secondary_y=True, annotation_text="Trung Lập")

fig_sentiment.update_layout(
    height=400,
    hovermode="x unified",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
)
fig_sentiment.update_yaxes(title_text="<b>Giá Cổ Phiếu</b> (VNĐ)", secondary_y=False)
fig_sentiment.update_yaxes(title_text="<b>Điểm Tin Tức</b> (Tích Cực > 0 > Tiêu Cực)", range=[-1, 1], secondary_y=True)

st.plotly_chart(fig_sentiment, use_container_width=True)

# Hiển thị bảng dữ liệu thô
if st.checkbox("Hiển thị bảng dữ liệu chi tiết (Bao gồm điểm số NLP)"):
    display_cols = ['Ngày', 'Mã CP', 'close', 'Giá trị Ròng', 'Luỹ Kế Ròng', 'Final_Sentiment', 'Sentiment_MA3']
    st.dataframe(df_selected[display_cols].sort_values('Ngày', ascending=False))
