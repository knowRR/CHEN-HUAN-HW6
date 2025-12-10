import requests
import json
import sqlite3

# API URL
API_URL = "https://opendata.cwa.gov.tw/fileapi/v1/opendataapi/F-A0010-001?Authorization=CWA-1FFDDAEC-161F-46A3-BE71-93C32C52829F&downloadType=WEB&format=JSON"

def download_weather_data():
    """下載氣象資料"""
    print("正在下載氣象資料...")
    try:
        response = requests.get(API_URL)
        response.raise_for_status()
        print("✅ 資料下載成功")
        return response.json()
    except Exception as e:
        print(f"❌ 下載資料時發生錯誤: {e}")
        return None

def extract_temperature_data(data):
    """從JSON資料中提取溫度資訊"""
    print("正在解析資料...")
    records = []
    
    try:
        # 根據新的資料結構解析
        dataset = data['cwaopendata']['resources']['resource']['data']['agrWeatherForecasts']['agrAdvices']
        locations = dataset['agrForecasts']['location']
        
        for loc in locations:
            location_name = loc.get('locationName', 'N/A')
            weather_elements = loc.get('weatherElements', {})
            daily_data = weather_elements.get('daily', [])
            
            # 提取每日溫度資料
            for daily in daily_data:
                data_date = daily.get('dataDate', 'N/A')
                degree_day = daily.get('degreeDay', 'N/A')
                accumulated_temp = daily.get('accumulatedTemperature', 'N/A')
                
                records.append({
                    'location': location_name,
                    'data_date': data_date,
                    'degree_day': degree_day,
                    'accumulated_temperature': accumulated_temp
                })
        
        print(f"✅ 成功解析 {len(records)} 筆資料")
    except Exception as e:
        print(f"❌ 解析資料時發生錯誤: {e}")
        import traceback
        traceback.print_exc()
    
    return records

def create_database(records):
    """建立資料庫並儲存資料"""
    print("正在建立資料庫...")
    
    try:
        conn = sqlite3.connect('data.db')
        cursor = conn.cursor()
        
        # 建立資料表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS weather_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                location TEXT,
                data_date TEXT,
                degree_day TEXT,
                accumulated_temperature TEXT,
                update_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 清空舊資料
        cursor.execute('DELETE FROM weather_data')
        print("已清空舊資料")
        
        # 插入新資料
        for record in records:
            cursor.execute('''
                INSERT INTO weather_data (location, data_date, degree_day, accumulated_temperature)
                VALUES (?, ?, ?, ?)
            ''', (record['location'], record['data_date'], 
                  record['degree_day'], record['accumulated_temperature']))
        
        conn.commit()
        conn.close()
        
        print(f"✅ 成功將 {len(records)} 筆資料存入資料庫 data.db")
        
        # 顯示資料摘要
        print("\n" + "=" * 50)
        print("📊 資料摘要")
        print("=" * 50)
        
        # 統計各地區資料筆數
        location_counts = {}
        for record in records:
            loc = record['location']
            location_counts[loc] = location_counts.get(loc, 0) + 1
        
        for loc, count in sorted(location_counts.items()):
            print(f"  {loc}: {count} 筆")
        
        print("=" * 50)
        
        return True
        
    except Exception as e:
        print(f"❌ 建立資料庫時發生錯誤: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主程式"""
    print("=" * 50)
    print("氣象資料下載與資料庫建立程式")
    print("=" * 50)
    
    # 步驟1: 下載資料
    data = download_weather_data()
    if not data:
        print("程式結束")
        return
    
    # 步驟2: 提取溫度資料
    records = extract_temperature_data(data)
    if not records:
        print("未找到溫度資料，程式結束")
        return
    
    # 步驟3: 建立資料庫
    success = create_database(records)
    
    if success:
        print("\n" + "=" * 50)
        print("🎉 資料庫建立完成！")
        print("現在可以執行 streamlit run app.py 來查看資料")
        print("=" * 50)
    else:
        print("資料庫建立失敗")

if __name__ == "__main__":
    main()