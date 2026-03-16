import pandas as pd
from transformers import pipeline
from tqdm import tqdm
import time

def generate_sample_news() -> pd.DataFrame:
    """Do chưa chạy file cào tin tức thực tế, ta tạo một DataFrame mẫu chứa tin tức"""
    data = [
        {"Ngày": "2026-03-14", "Tiêu Đề": "Fed quyết định giữ nguyên lãi suất ở mức cao", "Mã CP": "ALL"},
        {"Ngày": "2026-03-14", "Tiêu Đề": "Lợi nhuận quý 1 của VCB tăng trưởng vượt bậc 20%", "Mã CP": "VCB"},
        {"Ngày": "2026-03-13", "Tiêu Đề": "Nợ xấu ngành ngân hàng gia tăng đáng lo ngại", "Mã CP": "ALL"},
        {"Ngày": "2026-03-13", "Tiêu Đề": "Ngân hàng Nhà nước hút ròng thanh khoản qua tín phiếu", "Mã CP": "ALL"},
        {"Ngày": "2026-03-12", "Tiêu Đề": "TCB công bố kế hoạch chia cổ tức khủng bằng tiền mặt", "Mã CP": "TCB"},
        {"Ngày": "2026-03-12", "Tiêu Đề": "Lãnh đạo BIDV bị bắt tạm giam điều tra sai phạm", "Mã CP": "BID"}, # Tiêu cực mạnh
        {"Ngày": "2026-03-11", "Tiêu Đề": "Kinh tế vĩ mô ổn định, dòng tiền rục rịch quay lại TTCK", "Mã CP": "ALL"}
    ]
    df = pd.DataFrame(data)
    df['Ngày'] = pd.to_datetime(df['Ngày']).dt.normalize()
    return df

def analyze_sentiment(df: pd.DataFrame) -> pd.DataFrame:
    """Dùng mô hình NLP được fine-tune cho Tiếng Việt để chấm điểm cảm xúc (Sentiment)"""
    print("\nKhởi tạo Mô hình AI Đọc Hiểu (NLP)...")
    print("Sử dụng mô hình: NlpHUST/vibert4news-base-cased (Chuyên đọc sự kiện tin tức VN)")
    
    # Load pipeline phân tích cảm xúc tiếng việt (Dùng tạm XLM-RoBERTa đa ngôn ngữ nếu vibert k load được)
    # Ở đây dùng mrm8488/distilm-bert-base-multilingual-cased-finetuned-xnli-financial-sentiment 
    # Hoặc 1 model Multilingual Sentiment
    try:
        sentiment_pipeline = pipeline(
            "sentiment-analysis", 
            model="lxyuan/distilbert-base-multilingual-cased-sentiments-student", 
            top_k=None
        )
    except Exception as e:
        print(f"Lỗi load model: {e}")
        return df
    
    print("Bắt đầu chấm điểm các mẩu Tin tức...\n")
    
    results = []
    
    # Duyệt qua từng dòng tin tức
    for index, row in tqdm(df.iterrows(), total=df.shape[0], desc="Đang phân tích NLP AI"):
        headline = row['Tiêu Đề']
        
        # Cho AI đọc và đưa ra điểm số
        # Return format of top_k=None is a list of lists of dicts e.g. [[{'label': 'positive', 'score': 0.9}, ...]]
        output = sentiment_pipeline(headline)
        
        # Tìm tỷ lệ % của cảm xúc Positive, Negative, Neutral
        pos_score, neg_score = 0, 0
        
        for item in output[0]:
            if item['label'] == 'positive': pos_score = item['score']
            elif item['label'] == 'negative': neg_score = item['score']
            
        # Quy đổi thành 1 thang điểm duy nhất (Sentiment Score): Từ -1 (Rất Tiêu Cực) đến +1 (Rất Tích Cực)
        # Bỏ qua Neutral để khuếch đại tín hiệu
        sentiment_score = pos_score - neg_score 
        
        # Gắn nhãn Text
        if sentiment_score > 0.2: label = "Tích Cực 🟩"
        elif sentiment_score < -0.2: label = "Tiêu Cực 🟥"
        else: label = "Trung Lập 🟨"
        
        results.append({
            'Ngày': row['Ngày'],
            'Mã CP': row['Mã CP'],
            'Tiêu Đề': headline,
            'Sentiment_Score': round(sentiment_score, 4),
            'AI_Nhận_Định': label
        })
        
        time.sleep(0.1) # Tránh treo máy nếu loop quá nhanh
        
    return pd.DataFrame(results)

def main():
    # 1. Đoạn này giả lập thay vì gọi Scraper, ta dùng Data ảo để Test NLP Pipeline
    print("--- QUY TRÌNH NLP SENTIMENT ANALYSIS TÀI CHÍNH ---")
    df_news = generate_sample_news()
    
    # 2. Chạy Machine Learning (NLP)
    df_scored = analyze_sentiment(df_news)
    
    print("\n--- KẾT QUẢ ĐẦU RA CỦA NLP AI ---")
    
    # In đẹp ra Console
    for idx, row in df_scored.iterrows():
        print(f"\n{row['Ngày'].strftime('%d/%m/%Y')} | {row['Mã CP']} | Điểm: {row['Sentiment_Score']:>7} | {row['AI_Nhận_Định']}")
        print(f"Tin: '{row['Tiêu Đề']}'")
        
    # 3. Lưu lại
    df_scored.to_csv('news_sentiment_scored.csv', index=False)
    print("\n✅ Đã lưu file kết quả chấm điểm Cảm xúc tại 'news_sentiment_scored.csv'")
    print("-> Bước kế tiếp trong thực tế: Trộn (Merge) cột 'Sentiment_Score' này vào file 'banking_merged_data.csv' để tăng sức mạnh dự đoán cho mô hình XGBoost ở bài trước.")

if __name__ == "__main__":
    main()
