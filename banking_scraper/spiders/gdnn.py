import scrapy
from datetime import datetime, timedelta

class GDNNSpider(scrapy.Spider):
    name = "gdnn"
    allowed_domains = ["cafef.vn"]
    
    # Sử dụng start_requests thay vì start_urls để tuỳ chỉnh linh hoạt
    def start_requests(self):
        # Lấy ngày hôm nay
        today = datetime.now()
        
        # Lặp lại để quét dữ liệu 1 năm qua (365 ngày)
        for i in range(365):
            # Lùi về i ngày trong quá khứ
            past_date = today - timedelta(days=i)
            # Format ngày thành dd/mm/yyyy theo chuẩn của API web Cafef
            date_str = past_date.strftime("%d/%m/%Y")
            
            # Khởi tạo URL lấy dữ liệu
            url = f"https://cafef.vn/du-lieu/Ajax/PageNew/DataGDNN/GDNuocNgoai.ashx?TradeCenter=HOSE&Date={date_str}"
            
            # Thả nhện đi bắt dữ liệu và đính kèm theo biến date_str để con nhện biết đang chộp ngày nào
            yield scrapy.Request(url=url, callback=self.parse, cb_kwargs={'date_str': date_str})

    def parse(self, response, date_str):
        data = response.json()
        
        # Access the list of items from the JSON response
        if "Data" in data and "ListDataNN" in data["Data"] and data["Data"]["ListDataNN"] is not None:
            items = data["Data"]["ListDataNN"]
            
            for item in items:
                # Bỏ qua các mã cổ phiếu không có giao dịch (KL Mua và KL Bán đều bằng 0)
                buy_vol = item.get('BuyVolume', 0)
                sell_vol = item.get('SellVolume', 0)
                
                if buy_vol == 0 and sell_vol == 0:
                    continue
                    
                yield {
                    'Ngày': date_str,  # Thêm cột Ngày để dễ phân tích (DA) theo chuỗi thời gian
                    'Mã CP': item.get('Symbol', ''),
                    'KL Mua': buy_vol,
                    'Giá trị Mua': item.get('BuyValue', 0),
                    'KL Bán': sell_vol,
                    'Giá trị Bán': item.get('SellValue', 0),
                    'KL Ròng': item.get('NetVolume', 0),
                    'Giá trị Ròng': item.get('NetValue', 0),
                }
