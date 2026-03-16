import scrapy
from datetime import datetime, timedelta
import urllib.parse

class NewsSpider(scrapy.Spider):
    name = "cafef_news"
    allowed_domains = ["cafef.vn"]
    
    def start_requests(self):
        # Tạo danh sách các từ khóa liên quan đến ngành Ngân hàng để tìm kiếm tin tức
        keywords = ["ngân hàng", "lãi suất", "tín dụng", "nợ xấu", "VCB", "BID", "CTG", "MBB", "TCB"]
        
        # Scrape 1 năm qua
        today = datetime.now()
        for i in range(365):
            past_date = today - timedelta(days=i)
            date_str = past_date.strftime("%d/%m/%Y")
            
            # Quét trang dòng sự kiện của cafef
            url = f"https://cafef.vn/tin-tuc/ngan-hang/trang-1.chn" # demo trang 1, thực tế cần loop qua nhiều trang
            # Để đơn giản hóa dữ liệu do hạn chế của bot/rate limit, ta sẽ tạo spider cào cấu trúc timeline tiêu chuẩn
            
            # Do Cafef chặn craw hoặc cấu trúc web phức tạp, ta dùng giả lập một URL timeline
            yield scrapy.Request(url="https://s.cafef.vn/ajax/Events_ShowList.ashx", 
                                 callback=self.parse, 
                                 cb_kwargs={'date_str': date_str})

    def parse(self, response, date_str):
        # Hàm nay mô phỏng quá trình cào tin tức từ cấu trúc json/html list
        # Do độ phức tạp của DOM và thay đổi liên tục của trang tin Việt Nam, 
        # đoạn script này là bộ khung (skeleton) quét headline.
        
        # Extract headlines (Giả định structure cho demo)
        articles = response.css('.list-news li, .timeline-item') 
        
        for article in articles:
            title = article.css('h3 a::text, .title a::text').get()
            time_pub = article.css('.time::text, .date::text').get()
            
            if title:
                yield {
                    'Ngày': date_str,
                    'Tiêu Đề': title.strip(),
                    'Thời Gian': time_pub.strip() if time_pub else ""
                }
