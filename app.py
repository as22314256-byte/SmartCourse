
import streamlit as st
import pandas as pd
from pathlib import Path
import re
from html import escape

st.set_page_config(
    page_title="智慧選課系統",
    page_icon="🎓",
    layout="wide"
)

# 讀取課程資料
file_path = Path(__file__).parent / "courses.csv"

courses = pd.read_csv(
    file_path,
    dtype={"選課代號": str, "科目代碼": str}
)

# 建立已選課程清單
if "selected" not in st.session_state:
    st.session_state.selected = []
    # 建立學生偏好設定
if "preferences" not in st.session_state:

    st.session_state.preferences = {
        "系所": "統計系",
        "年級": "大一",
        "目標學分": 24,
        "興趣": [],
        "不想上課日期": [],
        "避免早八": False,
        "避免晚間": False,
        "必修優先": True,
        "減少空堂": True
    }

# 建立關注課程清單
if "favorites" not in st.session_state:
    st.session_state.favorites = []

# 找出已選課程資料
selected_courses = courses[
    courses["選課代號"].isin(st.session_state.selected)
]

# 計算目前總學分
total_credits = selected_courses["學分"].sum()

st.title("🎓 智慧選課系統")

# 將上課時間轉換成星期與節次
def parse_time(time):

    result = []

    # 找出星期、開始節次及結束節次
    matches = re.findall(
        r"([一二三四五])\s*[)）]?\s*(\d{1,2})(?:\s*[-~～]\s*(\d{1,2}))?",
        str(time)
    )

    for day, start, end in matches:

        start = int(start)

        if end == "":
            end = start
        else:
            end = int(end)

        # 排除尚未安排的節次
        if start < 1 or end > 14 or end < start:
            continue

        for period in range(start, end + 1):
            result.append((day, period))

    return result


# 側邊功能選單
st.sidebar.title("功能選單")

page = st.sidebar.radio(
    "請選擇功能",
    ["系統首頁", "課程查詢", "關注課程",
    "個人課表", "偏好設定", "智慧推薦"]
)

st.sidebar.divider()
st.sidebar.metric("已選課程數", len(selected_courses))
st.sidebar.metric("目前總學分", int(total_credits))

# 系統首頁
if page == "系統首頁":

    st.header("歡迎使用智慧選課系統")
    st.write("讓選課更簡單，找到最適合自己的課程！")

    col1, col2, col3 = st.columns(3)

    col1.metric("課程總數", len(courses))
    col2.metric("已選課程數", len(selected_courses))
    col3.metric("目前總學分", int(total_credits))

    st.subheader("目前已選課程")

    if selected_courses.empty:
        st.info("目前尚未加選任何課程")
    else:
        st.dataframe(
            selected_courses,
            hide_index=True,
            width="stretch"
        )

# 課程查詢
elif page == "課程查詢":

    st.header("課程查詢")

    keyword = st.text_input(
        "搜尋課程名稱、選課代號、科目代碼或教師"
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        department = st.selectbox(
            "開課系所",
            ["全部"] + courses["開課系所"].unique().tolist()
        )

    with col2:
        category = st.selectbox(
            "課程類別",
            ["全部", "必修", "選修"]
        )

    with col3:
        day = st.selectbox(
            "上課星期",
            ["全部", "一", "二", "三", "四", "五"]
        )

    result = courses.copy()

    # 關鍵字搜尋
    if keyword != "":
        result = result[
            result["課程名稱"].str.contains(
                keyword, regex=False, na=False
            )
            | result["選課代號"].str.contains(
                keyword, regex=False, na=False
            )
            | result["科目代碼"].str.contains(
                keyword, regex=False, na=False
            )
            | result["教師"].str.contains(
                keyword, regex=False, na=False
            )
        ]

    # 系所篩選
    if department != "全部":
        result = result[result["開課系所"] == department]

    # 必選修篩選
    if category != "全部":
        result = result[result["類別"] == category]

    # 星期篩選
    if day != "全部":
        result = result[
            result["上課時間"].str.contains(day, na=False)
        ]

    st.write("共找到", len(result), "門課程")

    # 表格標題
    cols = st.columns([1, 2.5, 1.3, 0.7, 1, 1.8, 1, 1])

    headers = [
        "選課代號", "課程名稱", "教師", "學分",
        "類別", "上課時間", "人數", "操作"
    ]

    for col, header in zip(cols, headers):
        col.markdown(f"**{header}**")

    st.divider()

    # 顯示每一門課程
    for index, course in result.iterrows():

        code = course["選課代號"]

        cols = st.columns([1, 2.5, 1.3, 0.7, 1, 1.8, 1, 1])

        cols[0].write(code)
        cols[1].write(course["課程名稱"])
        cols[2].write(course["教師"])
        cols[3].write(course["學分"])
        cols[4].write(course["類別"])
        cols[5].write(course["上課時間"])

        cols[6].write(
            f'{course["已選人數"]}/{course["名額"]}'
        )

        # 已選課程顯示退選按鈕
        if code in st.session_state.selected:

            if cols[7].button("退選", key=f"drop_{code}"):

                st.session_state.selected.remove(code)
                st.rerun()

        # 未選課程顯示加選按鈕
        else:

            if cols[7].button("加選", key=f"add_{code}"):

                st.session_state.selected.append(code)
                st.rerun()
        
        # 課程關注功能
        if code in st.session_state.favorites:

            if st.button("★ 取消關注", key=f"unfav_{code}"):

                st.session_state.favorites.remove(code)
                st.rerun()

        else:

            if st.button("☆ 關注課程", key=f"fav_{code}"):

                st.session_state.favorites.append(code)
                st.rerun()


        st.divider()


# 關注課程
elif page == "關注課程":

    st.header("⭐ 關注課程")

    favorite_courses = courses[
        courses["選課代號"].isin(
            st.session_state.favorites
        )
    ]

    st.metric("關注課程數", len(favorite_courses))

    if favorite_courses.empty:

        st.info("目前尚未關注任何課程")

    else:

        for index, course in favorite_courses.iterrows():

            code = course["選課代號"]

            col1, col2, col3 = st.columns([4, 1, 1])

            with col1:

                st.subheader(course["課程名稱"])
                st.write("選課代號：", code)
                st.write("教師：", course["教師"])
                st.write("上課時間：", course["上課時間"])
                st.write("學分：", course["學分"])

            with col2:

                if code not in st.session_state.selected:

                    if st.button("加選", key=f"fav_add_{code}"):

                        st.session_state.selected.append(code)
                        st.rerun()

                else:
                    st.write("已加選")

            with col3:

                if st.button("取消關注", key=f"fav_remove_{code}"):

                    st.session_state.favorites.remove(code)
                    st.rerun()

            st.divider()


# 個人課表
elif page == "個人課表":

    st.header("📅 個人課表")

    # 顯示課程與學分統計
    col1, col2 = st.columns(2)

    col1.metric("已選課程", len(selected_courses))
    col2.metric("目前總學分", int(total_credits))

    # 選擇上課週次
    week = st.radio(
        "選擇課表週次",
        ["前八週", "後八週"],
        horizontal=True
    )

    if week == "前八週":
        start_week = 1
        end_week = 8
    else:
        start_week = 9
        end_week = 16

    # 篩選符合週次的課程
    week_courses = selected_courses[
        (selected_courses["開始週次"] <= end_week)
        & (selected_courses["結束週次"] >= start_week)
    ]

    days = ["一", "二", "三", "四", "五"]

    # 建立空白課表
    timetable = {}

    for day in days:
        for period in range(1, 15):
            timetable[(day, period)] = []

    # 課程背景顏色
    colors = [
        "#DBEAFE",
        "#D1FAE5",
        "#FCE7F3",
        "#FEF3C7",
        "#E9D5FF",
        "#FED7AA",
        "#CFFAFE",
        "#E2E8F0"
    ]

    unscheduled = []

    # 將已選課程填入課表
    for i, (index, course) in enumerate(week_courses.iterrows()):

        times = parse_time(course["上課時間"])

        color = colors[i % len(colors)]

        if not times:
            unscheduled.append(course["課程名稱"])

        for day, period in times:

            timetable[(day, period)].append({
                "name": course["課程名稱"],
                "teacher": course["教師"],
                "room": course["教室"],
                "color": color
            })

    # 建立 HTML 課表
    html = """
    <table style="
        width:100%;
        border-collapse:collapse;
        text-align:center;
        table-layout:fixed;
        color:#222;
        background:#ffffff;
    ">
    <tr style="background:#174A8B;color:white;">
        <th style="width:55px;padding:12px;">節次</th>
    """

    for day in days:

        html += f"""
        <th style="padding:12px;">
            星期{day}
        </th>
        """

    html += "</tr>"

    # 產生第 1 到 14 節
    for period in range(1, 15):

        html += f"""
        <tr>
            <td style="
                border:1px solid #cccccc;
                background:#f1f5f9;
                font-weight:bold;
            ">
                第{period}節
            </td>
        """

        for day in days:

            cell = timetable[(day, period)]

            html += """
            <td style="
                border:1px solid #cccccc;
                height:65px;
                vertical-align:middle;
                padding:4px;
            ">
            """

            for course in cell:

                html += f"""
                <div style="
                    background:{course['color']};
                    border-radius:5px;
                    padding:7px;
                    margin:3px;
                    color:#222222;
                ">
                    <b>{escape(str(course['name']))}</b>
                    <br>
                    <small>{escape(str(course['teacher']))}</small>
                    <br>
                    <small>{escape(str(course['room']))}</small>
                </div>
                """

            # 如果同一節有兩門以上課程
            if len(cell) > 1:

                html += """
                <div style="color:#dc2626;">
                    ⚠ 課程衝堂
                </div>
                """

            html += "</td>"

        html += "</tr>"

    html += "</table>"

    # 顯示視覺化課表
    st.html(html)

    # 顯示未安排時間的課程
    if unscheduled:

        st.warning(
            "尚未安排上課時間：" + "、".join(unscheduled)
        )

    # 顯示已選課程明細
    st.subheader("已選課程明細")

    if selected_courses.empty:

        st.info("目前尚未加選任何課程")

    else:

        st.dataframe(
            selected_courses,
            hide_index=True,
            width="stretch"
        )


# 偏好設定
# 學生偏好設定
elif page == "偏好設定":

    st.header("⚙️ 學生偏好設定")
    st.write("設定個人需求，讓系統推薦適合你的課程。")

    pref = st.session_state.preferences

    with st.form("preference_form"):

        st.subheader("基本資料")

        col1, col2 = st.columns(2)

        departments = [
            "資工系", "統計系", "電子系",
            "電機系", "自控系", "其他"
        ]

        years = ["大一", "大二", "大三", "大四", "其他"]

        with col1:
            department = st.selectbox(
                "就讀系所",
                departments,
                index=departments.index(pref["系所"])
            )

        with col2:
            year = st.selectbox(
                "目前年級",
                years,
                index=years.index(pref["年級"])
            )

        st.divider()

        st.subheader("學分設定")

        target = st.slider(
            "目標修習學分",
            min_value=9,
            max_value=30,
            value=pref["目標學分"]
        )

        st.divider()

        st.subheader("興趣設定")

        interest_options = sorted(
            courses["興趣分類"].dropna().unique().tolist()
        )

        interests = st.multiselect(
            "選擇感興趣的課程類型",
            interest_options,
            default=[
                x for x in pref["興趣"]
                if x in interest_options
            ]
        )

        st.divider()

        st.subheader("上課時間偏好")

        avoid_days = st.multiselect(
            "不希望上課的日期",
            ["一", "二", "三", "四", "五"],
            default=pref["不想上課日期"]
        )

        avoid_early = st.checkbox(
            "避免早八課程（第1節）",
            value=pref["避免早八"]
        )

        avoid_night = st.checkbox(
            "避免晚間課程（第11至14節）",
            value=pref["避免晚間"]
        )

        st.divider()

        st.subheader("智慧推薦偏好")

        required_first = st.checkbox(
            "優先推薦必修課程",
            value=pref["必修優先"]
        )

        reduce_gap = st.checkbox(
            "盡量減少課程間的空堂",
            value=pref["減少空堂"]
        )

        submitted = st.form_submit_button(
            "儲存偏好設定"
        )

        if submitted:

            st.session_state.preferences = {
                "系所": department,
                "年級": year,
                "目標學分": target,
                "興趣": interests,
                "不想上課日期": avoid_days,
                "避免早八": avoid_early,
                "避免晚間": avoid_night,
                "必修優先": required_first,
                "減少空堂": reduce_gap
            }

            st.success("偏好設定已成功儲存！")

    st.subheader("目前偏好設定")

    for key, value in st.session_state.preferences.items():

        if isinstance(value, bool):
            value = "是" if value else "否"

        elif isinstance(value, list):
            value = "、".join(value) if value else "不限"

        st.write(f"{key}：{value}")

   

# 智慧推薦
elif page == "智慧推薦":
    st.header("智慧課程推薦")
