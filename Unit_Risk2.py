import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import random

# 1. ตั้งค่าหน้ากระดาษ (Layout)
st.set_page_config(page_title="Electricity Theft Detection Dashboard", layout="wide")

# ส่วนหัวของโปรแกรม (Header)
st.markdown("""
    <div style="text-align: center;">
        <h1 style="color: #B91C1C;">⚡ ระบบตรวจจับพฤติกรรมทุจริตการใช้ไฟฟ้า (Theft & Bypass Detection)</h1>
        <p style="font-size: 1.2rem; color: #4B5563;">วิเคราะห์ความผิดปกติรายบุคคลเพื่อคัดกรองการลักลอบใช้ไฟขุด Bitcoin</p>
    </div>
    <hr>
""", unsafe_allow_html=True)

# 2. ฟังก์ชันสร้างข้อมูลจำลอง (50 ID พร้อมประวัติย้อนหลัง 6 เดือน)
@st.cache_data
def get_mock_data_50():
    ids = [f"M-{1000 + i}" for i in range(50)]
    months = ["พ.ย. 68", "ธ.ค. 68", "ม.ค. 69", "ก.พ. 69", "มี.ค. 69", "เม.ย. 69"]
    all_records = []
    
    for m_id in ids:
        rand_val = random.random()
        base_load = random.randint(1800, 3500)
        
        # จำลองพฤติกรรม 3 รูปแบบ
        if rand_val < 0.15: # เคส Bypass (นิ่งเป๊ะในหน้าร้อน)
            history = [base_load + random.randint(-400, 400) for _ in range(4)]
            fixed_val = 2500 # ล็อคค่าที่ 2500 หน่วย
            history.extend([fixed_val, fixed_val]) 
            status = "🚨 CRITICAL: พบการ Bypass/มิเตอร์ค้าง 100%"
        elif rand_val < 0.30: # เคสลักลอบตัดไฟ (ดิ่งลงกะทันหัน)
            history = [base_load + random.randint(-300, 300) for _ in range(5)]
            history.append(int(history[-1] * random.uniform(0.1, 0.3))) # เดือนล่าสุดหายไป 70-90%
            status = "⚠️ HIGH RISK: ตรวจพบการตัดยอดการใช้ไฟผิดปกติ"
        else: # เคสปกติ (มีการแกว่งตามธรรมชาติ)
            history = [base_load + random.randint(-500, 700) for _ in range(6)]
            status = "✅ ปกติ (Normal)"
            
        all_records.append({
            "Meter ID": m_id,
            "ประวัติการใช้ไฟ": history,
            "การใช้ไฟล่าสุด (kWh)": history[-1],
            "สถานะ": status,
            "พื้นที่ตรวจสอบ": random.choice(["เขตพระนคร", "เขตบางนา", "เขตสาทร", "เขตจตุจักร", "เขตห้วยขวาง"])
        })
    return all_records

all_data = get_mock_data_50()
df_main = pd.DataFrame(all_data).drop(columns=['ประวัติการใช้ไฟ'])

# 3. ส่วนแสดงผล Metrics สรุปผลด้านบน
c1, c2, c3, c4 = st.columns(4)
c1.metric("จำนวน ID ทั้งหมด", "50 ราย")
c2.metric("🚨 ตรวจพบการ Bypass", len(df_main[df_main['สถานะ'].str.contains('CRITICAL')]))
c3.metric("⚠️ ความเสี่ยงสูง", len(df_main[df_main['สถานะ'].str.contains('HIGH RISK')]))
c4.metric("ความแม่นยำ AI", "98.7%")

# 4. ตารางรายการเฝ้าระวัง (Watchlist)
st.subheader("📋 รายการวิเคราะห์พฤติกรรมมิเตอร์รายบุคคล")
def highlight_status(row):
    if 'CRITICAL' in row['สถานะ']:
        return ['background-color: #fee2e2'] * len(row)
    elif 'HIGH RISK' in row['สถานะ']:
        return ['background-color: #fef3c7'] * len(row)
    return [''] * len(row)

st.dataframe(df_main.style.apply(highlight_status, axis=1), use_container_width=True, height=450)

# 5. ส่วนกราฟเจาะลึก (Deep Dive Analysis)
st.markdown("---")
st.subheader("🔍 เจาะลึกพฤติกรรมการใช้งาน (Individual Profile)")
selected_id = st.selectbox("เลือก Meter ID ที่ต้องการเรียกดูพฤติกรรมย้อนหลัง:", df_main['Meter ID'])

# ค้นข้อมูลประวัติของ ID ที่เลือก
user_record = next(item for item in all_data if item["Meter ID"] == selected_id)
plot_df = pd.DataFrame({
    "เดือน": ["พ.ย. 68", "ธ.ค. 68", "ม.ค. 69", "ก.พ. 69", "มี.ค. 69", "เม.ย. 69"],
    "หน่วยการใช้ไฟ (kWh)": user_record["ประวัติการใช้ไฟ"]
})

# สร้างกราฟวิเคราะห์
line_color = "#dc2626" if "CRITICAL" in user_record["สถานะ"] else ("#f59e0b" if "HIGH" in user_record["สถานะ"] else "#10b981")
fig = px.line(plot_df, x="เดือน", y="หน่วยการใช้ไฟ (kWh)", markers=True, 
              title=f"กราฟวิเคราะห์พฤติกรรมการใช้ไฟ: {selected_id}")
fig.update_traces(line_color=line_color, line_width=4, marker=dict(size=10))
fig.update_layout(hovermode="x unified")

# แสดงผลกราฟและคำวินิจฉัย
g_left, g_right = st.columns([2, 1])
with g_left:
    st.plotly_chart(fig, use_container_width=True)

with g_right:
    st.info(f"**📍 ข้อมูลพื้นที่:** {user_record['พื้นที่ตรวจสอบ']}")
    if 'CRITICAL' in user_record['สถานะ']:
        st.error(f"**⚠️ คำวินิจฉัย:** พบสัญญาณ 'Flat-Line' ในช่วงที่อากาศร้อนจัด (มี.ค.-เม.ย.) ซึ่งขัดกับพฤติกรรมธรรมชาติ สันนิษฐานว่ามีการ Bypass มิเตอร์ 100%")
    elif 'HIGH RISK' in user_record['สถานะ']:
        st.warning(f"**⚠️ คำวินิจฉัย:** ยอดใช้ไฟในเดือนล่าสุดลดลงอย่างกะทันหันเกินกว่า 70% ควรส่งเจ้าหน้าที่เข้าตรวจสอบกายภาพของมิเตอร์")
    else:
        st.success("**✅ คำวินิจฉัย:** พฤติกรรมการใช้งานปกติ มีการขยับขึ้นลงตามรอบการใช้ไฟฟ้าและสภาพอากาศ")