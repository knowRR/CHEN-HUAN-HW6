import requests
from bs4 import BeautifulSoup
import csv
import time

def scrape_movie_page(url):
    """爬取單一頁面的電影資料"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        response.encoding = 'utf-8'
        
        soup = BeautifulSoup(response.text, 'html.parser')
        movies = []
        
        # 找出所有電影項目
        movie_items = soup.find_all('div', class_='el-card')
        
        for item in movie_items:
            try:
                # 電影名稱
                name_tag = item.find('h2', class_='m-b-sm')
                name = name_tag.text.strip() if name_tag else 'N/A'
                
                # 電影圖片 URL
                img_tag = item.find('img', class_='cover')
                img_url = img_tag['src'] if img_tag and 'src' in img_tag.attrs else 'N/A'
                
                # 評分
                score_tag = item.find('p', class_='score')
                score = score_tag.text.strip() if score_tag else 'N/A'
                
                # 類型 - 找出所有的 button 標籤
                categories = []
                category_buttons = item.find_all('button')
                for btn in category_buttons:
                    category_text = btn.text.strip()
                    if category_text:  # 確保不是空字串
                        categories.append(category_text)
                category = ', '.join(categories) if categories else 'N/A'
                
                movies.append({
                    '電影名稱': name,
                    '圖片URL': img_url,
                    '評分': score,
                    '類型': category
                })
                
            except Exception as e:
                print(f"解析電影項目時發生錯誤: {e}")
                continue
        
        return movies
        
    except requests.RequestException as e:
        print(f"請求 {url} 時發生錯誤: {e}")
        return []

def main():
    """主程式：爬取所有頁面並儲存為CSV"""
    base_url = "https://ssr1.scrape.center/page/"
    all_movies = []
    
    print("開始爬取電影資料...")
    
    # 爬取第1到第10頁
    for page in range(1, 11):
        url = f"{base_url}{page}"
        print(f"正在爬取第 {page} 頁: {url}")
        
        movies = scrape_movie_page(url)
        all_movies.extend(movies)
        
        print(f"第 {page} 頁完成，共取得 {len(movies)} 部電影")
        
        # 避免請求過快，加入延遲
        if page < 10:
            time.sleep(1)
    
    # 儲存為CSV檔案
    if all_movies:
        csv_filename = 'movie.csv'
        with open(csv_filename, 'w', newline='', encoding='utf-8-sig') as f:
            fieldnames = ['電影名稱', '圖片URL', '評分', '類型']
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            
            writer.writeheader()
            writer.writerows(all_movies)
        
        print(f"\n爬取完成！共取得 {len(all_movies)} 部電影")
        print(f"資料已儲存至 {csv_filename}")
    else:
        print("\n未取得任何電影資料")

if __name__ == "__main__":
    main()