import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime
import os

def load_from_database():
    """從資料庫讀取資料"""
    try:
        conn = sqlite3.connect('data.db')
        query = "SELECT * FROM weather_data ORDER BY location, data_date"
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df
    except Exception as e:
        return None

def check_database_exists():
    """檢查資料庫是否存在"""
    return os.path.exists('data.db')

# Streamlit 頁面設定
st.set_page_config(
    page_title="台灣氣象資料查詢系統",
    page_icon="🌤️",
    layout="wide"
)

# 標題
st.title("🌤️ 台灣農業氣象資料查詢系統")
st.markdown("---")

# 側邊欄資訊
with st.sidebar:
    st.header("📖 使用說明")
    st.markdown("""
    ### 如何使用
    
    1️⃣ **建立/更新資料庫**
    ```bash
    python build_db.py
    ```
    
    2️⃣ **啟動介面**
    ```bash
    streamlit run app.py
    ```
    
    3️⃣ **查詢資料**
    - 使用篩選功能查看特定地區
    - 查看日溫度與累積溫度
    - 下載CSV檔案進行分析
    """)
    
    st.markdown("---")
    
    st.info("""
    **資料說明**
    
    🌡️ **日溫度 (degreeDay)**  
    當日溫度數值
    
    📊 **累積溫度**  
    溫度累積總和
    """)
    
    st.markdown("---")
    
    if st.button("🔄 重新載入資料"):
        st.rerun()

# 檢查資料庫是否存在
if not check_database_exists():
    st.error("❌ 找不到資料庫檔案 data.db")
    st.info("💡 請先執行以下命令建立資料庫：")
    st.code("python build_db.py", language="bash")
    st.stop()

# 載入資料
df = load_from_database()

if df is None or df.empty:
    st.warning("⚠️ 資料庫中沒有資料")
    st.info("💡 請先執行以下命令下載並建立資料：")
    st.code("python build_db.py", language="bash")
    st.stop()

# 資料統計區
st.subheader("📊 資料統計")
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("📍 地區數量", df['location'].nunique())

with col2:
    st.metric("📋 資料筆數", len(df))

with col3:
    st.metric("📅 日期範圍", f"{df['data_date'].nunique()} 天")

with col4:
    if 'update_time' in df.columns and not df['update_time'].isna().all():
        last_update = df['update_time'].iloc[0][:16]
    else:
        last_update = "N/A"
    st.metric("🕐 最後更新", last_update)

st.markdown("---")

# 篩選功能區
st.subheader("🔍 資料篩選")
col1, col2 = st.columns(2)

with col1:
    locations = ['全部'] + sorted(df['location'].unique().tolist())
    selected_location = st.selectbox("選擇地區", locations, key="location_filter")

with col2:
    dates = ['全部'] + sorted(df['data_date'].unique().tolist(), reverse=True)
    selected_date = st.selectbox("選擇日期", dates, key="date_filter")

# 過濾資料
filtered_df = df.copy()

if selected_location != '全部':
    filtered_df = filtered_df[filtered_df['location'] == selected_location]

if selected_date != '全部':
    filtered_df = filtered_df[filtered_df['data_date'] == selected_date]

# 顯示過濾後的資料數量
st.info(f"🔢 符合條件的資料：{len(filtered_df)} 筆")

st.markdown("---")

# 資料表格區
st.subheader("📋 氣象資料明細")

# 選擇要顯示的欄位
display_df = filtered_df[['location', 'data_date', 'degree_day', 'accumulated_temperature']].copy()

# 重新命名欄位為中文
display_df.columns = ['地區', '日期', '日溫度 (°C)', '累積溫度 (°C)']

# 顯示資料表
st.dataframe(
    display_df,
    use_container_width=True,
    hide_index=True,
    height=400
)

# 統計資訊
if len(filtered_df) > 0:
    st.markdown("---")
    st.subheader("📈 統計資訊")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        try:
            avg_degree = pd.to_numeric(filtered_df['degree_day'], errors='coerce').mean()
            st.metric("平均日溫度", f"{avg_degree:.2f} °C" if not pd.isna(avg_degree) else "N/A")
        except:
            st.metric("平均日溫度", "N/A")
    
    with col2:
        try:
            max_degree = pd.to_numeric(filtered_df['degree_day'], errors='coerce').max()
            st.metric("最高日溫度", f"{max_degree:.2f} °C" if not pd.isna(max_degree) else "N/A")
        except:
            st.metric("最高日溫度", "N/A")
    
    with col3:
        try:
            min_degree = pd.to_numeric(filtered_df['degree_day'], errors='coerce').min()
            st.metric("最低日溫度", f"{min_degree:.2f} °C" if not pd.isna(min_degree) else "N/A")
        except:
            st.metric("最低日溫度", "N/A")

# 下載功能區
st.markdown("---")
col1, col2 = st.columns([1, 3])

with col1:
    # 準備CSV下載
    csv = filtered_df.to_csv(index=False, encoding='utf-8-sig')
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    st.download_button(
        label="📥 下載CSV檔案",
        data=csv,
        file_name=f"weather_data_{timestamp}.csv",
        mime="text/csv",
        use_container_width=True
    )

with col2:
    st.info("💡 下載的CSV檔案可用Excel或其他試算表軟體開啟")

# 頁尾
st.markdown("---")
st.caption("資料來源：中央氣象署開放資料平臺 - 農業氣象預報資料")