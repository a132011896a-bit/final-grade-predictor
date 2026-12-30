import pandas as pd
import streamlit as st

st.set_page_config(page_title="期末成績試算與目標預測器", page_icon="🎓", layout="centered")

st.title("🎓 期末成績試算與目標預測器")
st.write("輸入目前的平時、期中成績與各項佔比，系統將自動計算累積分數並反推期末考最低目標。")

st.divider()

# 1. 輸入資料區
st.subheader("1️⃣ 成績與佔比設定")

col1, col2 = st.columns(2)
with col1:
    regular_score = st.number_input("平時成績（分）", min_value=0.0, max_value=100.0, value=85.0, step=1.0)
    midterm_score = st.number_input("期中考成績（分）", min_value=0.0, max_value=100.0, value=75.0, step=1.0)

with col2:
    regular_weight = st.number_input("平時成績佔比（%）", min_value=0.0, max_value=100.0, value=30.0, step=5.0)
    midterm_weight = st.number_input("期中考佔比（%）", min_value=0.0, max_value=100.0, value=30.0, step=5.0)

final_weight = 100.0 - regular_weight - midterm_weight
target_total = st.slider("設定學期目標總分（分）", min_value=0, max_value=100, value=60, step=1)

# 檢查佔比是否合理
if final_weight < 0:
    st.error(f"⚠️ 平時與期中佔比總和已超過 100%（目前為 {regular_weight + midterm_weight:.0f}%），請重新調整！")
else:
    st.info(f"📊 系統自動計算：**期末考佔比為 {final_weight:.0f}%**")

    # 2. 主要計算邏輯
    regular_earned = regular_score * (regular_weight / 100.0)
    midterm_earned = midterm_score * (midterm_weight / 100.0)
    current_total = regular_earned + midterm_earned
    needed_from_final = target_total - current_total

    if final_weight > 0:
        required_final_score = needed_from_final / (final_weight / 100.0)
    else:
        required_final_score = 0.0

    st.divider()

    # 3. 輸出結果：指標卡
    st.subheader("2️⃣ 試算結果分析")
    m1, m2, m3 = st.columns(3)
    m1.metric("目前累積總分", f"{current_total:.2f} 分")
    m2.metric("距離目標還差", f"{max(0.0, needed_from_final):.2f} 分")

    if final_weight == 0:
        m3.metric("期末最低需考", "無期末考")
    elif required_final_score <= 0:
        m3.metric("期末最低需考", "0.00 分", delta="已達標！", delta_color="normal")
    else:
        m3.metric("期末最低需考", f"{required_final_score:.2f} 分")

    # 狀態提示
    if final_weight == 0:
        if current_total >= target_total:
            st.success("🎉 恭喜！本課程無期末考，且你目前已達成目標總分！")
        else:
            st.warning("😢 本課程無期末考，目前分數未達目標總分。")
    elif required_final_score <= 0:
        st.success("🎉 太棒了！你目前的累積分數已經超過目標總分，期末考無壓力！")
    elif required_final_score > 100:
        st.error(f"🚨 警報！期末考需要考到 **{required_final_score:.2f} 分**（超過滿分 100 分），建議調整目標總分或爭取額外加分。")
    elif required_final_score >= 85:
        st.warning(f"🔥 加油！期末考需要考到 **{required_final_score:.2f} 分** 才能達標，需要全力衝刺！")
    else:
        st.info(f"💪 穩穩準備！期末考只要考到 **{required_final_score:.2f} 分** 就能達成目標。")

    # 4. 輸出結果：分數結構長條圖
    st.subheader("3️⃣ 分數結構長條圖")
    final_contribution = max(0.0, min(needed_from_final, final_weight))
    chart_data = pd.DataFrame(
        {
            "分數項目": ["1. 平時已得分數", "2. 期中已得分數", "3. 期末目標所需貢獻"],
            "得分（分）": [round(regular_earned, 2), round(midterm_earned, 2), round(final_contribution, 2)],
        }
    ).set_index("分數項目")

    st.bar_chart(chart_data)

    # 5. 下載試算報告
    report_df = pd.DataFrame(
        {
            "平時成績": [regular_score],
            "平時佔比(%)": [regular_weight],
            "期中成績": [midterm_score],
            "期中佔比(%)": [midterm_weight],
            "期末佔比(%)": [final_weight],
            "目前累積總分": [round(current_total, 2)],
            "目標總分": [target_total],
            "期末最低需考分數": [round(max(0.0, required_final_score), 2) if final_weight > 0 else 0.0],
        }
    )
    csv_data = report_df.to_csv(index=False).encode("utf-8-sig")

    st.download_button(
        label="📥 下載成績試算結果 (CSV)",
        data=csv_data,
        file_name="final_grade_prediction.csv",
        mime="text/csv",
    )

