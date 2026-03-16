# 🏦 Banking Data Analysis (Banking DA) - Foreign Trading & Sentiment AI

Dự án phân tích luồng vốn ngoại (Foreign Net Flow), biến động giá cổ phiếu (Stock Price) và ứng dụng Trí tuệ nhân tạo (NLP Sentiment Analysis) vào việc đánh giá tác động của tin tức đối với nhóm ngành Ngân hàng tại thị trường chứng khoán Việt Nam.

## 🌟 Chức Năng Chính (Key Features)

Dự án bao gồm 4 đường ống (Pipeline) chính được lập trình hoàn toàn bằng Python:

1. **Web Scraping (Scrapy)**: Tự động cào dữ liệu giao dịch khối ngoại hàng ngày từ các nguồn tin tức tài chính (CafeF). Dữ liệu được trích xuất suốt 1 năm (365 ngày) cho toàn bộ mã cổ phiếu.
2. **Data Processing & Merging (Pandas)**: 
    * Làm sạch dữ liệu giao dịch khối ngoại.
    * Tích hợp API `vnstock` để cào tự động lịch sử giá cổ phiếu (OHLCV) của 17 Ngân hàng Lớn.
    * Hợp nhất (Merge) hai tệp dữ liệu tạo thành kho dữ liệu tài chính đa chiều.
3. **AI Sentiment Analysis (Hugging Face Transformers)**:
    * Xây dựng lõi AI xử lý ngôn ngữ tự nhiên (NLP) phân tích tiêu đề tin tức tài chính.
    * Mô hình `distilbert-base-multilingual-cased-sentiments-student` đọc hiểu và tự động chấm điểm sắc thái tin tức: Tích cực (Positive), Tiêu cực (Negative), hoặc Trung lập (Neutral).
    * Hợp nhất điểm Cảm xúc (Sentiment Score) vào chuỗi dữ liệu giá cổ phiếu.
4. **Interactive BI Dashboard (Streamlit & Plotly)**: 
    * Giao diện Web tương tác trực quan (Data Visualization).
    * Hiển thị mối tương quan kép giữa: Biến động Giá - Dòng Tiền Khối Ngoại - Tâm lý Tin Tức AI.

## 🛠️ Cài đặt & Cấu hình (Installation)

**Yêu cầu môi trường:** Python 3.10+

Cài đặt các thư viện cần thiết:
```bash
pip install -r requirements.txt
```

## 🚀 Hướng Dẫn Sử Dụng (Usage)

Toàn bộ quy trình chạy Data Pipeline từ A-Z:

**Bước 1: Cào dữ liệu Khối Ngoại (1 năm qua)**
```bash
scrapy crawl gdnn -O historical_gdnn.csv
```

**Bước 2: Tiền xử lý dữ liệu**
```bash
python preprocess_gdnn.py
```

**Bước 3: Tải dữ liệu Giá Cổ Phiếu & Merge**
```bash
python fetch_merge_prices.py
```

**Bước 4: Chạy AI phân tích Cảm xúc Tin tức & Nối Data**
```bash
python nlp_sentiment.py
python merge_sentiment.py
```

**Bước 5: Khởi chạy Giao diện Dashboard quản trị**
```bash
streamlit run dashboard.py
```
*(Mở trình duyệt tại đường dẫn `http://localhost:8501`)*

## 🤖 Mô Hình Machine Learning (Bonus)
Dự án có tích hợp sẵn thuật toán **XGBoost Classifier** để xây dựng mô hình dự đoán xu hướng Tăng/Giảm của giá cổ phiếu ngân hàng ngày hôm sau dựa trên các biến số đã Feature Engineering.

Chạy lệnh sau để Train & Test Model:
```bash
python predict_gdnn.py
```
*(Độ chính xác Baseline hiện tại: ~57%)*

---
*Developed with ❤️ for Data Analytics Portfolio*
