import datetime
import platform
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests
import streamlit as st

인증키 = st.secrets["seoulkey"]

system_name = platform.system()
if system_name == "Windows":
    plt.rcParams["font.family"] = "NanumGothic"
elif system_name == "Darwin":
    plt.rcParams["font.family"] = "AppleGothic"
else:
    plt.rcParams["font.family"] = "NanumGothic"
plt.rcParams["axes.unicode_minus"] = False

st.set_page_config(page_title="지하철 승하차 API 분석", layout="wide")


def pick_column(df, candidates):
    for col in candidates:
        if col in df.columns:
            return col
    lower_map = {c.lower(): c for c in df.columns}
    for col in candidates:
        if col.lower() in lower_map:
            return lower_map[col.lower()]
    raise KeyError(
        f"다음 후보 컬럼 중 일치하는 열을 찾을 수 없습니다: {candidates} / 실제 컬럼: {list(df.columns)}"
    )


with st.sidebar:
    st.header("조회 설정")
    selected_date = st.date_input(
        "사용일자",
        value=datetime.date.today(),
    )
    use_ymd = selected_date.strftime("%Y%m%d")

st.markdown(
    """
    <style>
    .title-wrapper {
        text-align: center;
        margin-bottom: 12px;
    }
    .main-title {
        font-size: 2.35rem;
        font-weight: 800;
        margin-bottom: 6px;
        color: #111827;
    }
    .subway-track-container {
        position: relative;
        width: 340px;
        max-width: 90%;
        height: 30px;
        margin: 0 auto;
        overflow: hidden;
        border-bottom: 3px solid #334155;
    }
    .subway-train {
        position: absolute;
        bottom: 2px;
        left: -90px;
        display: inline-flex;
        align-items: center;
        gap: 2px;
        animation: subway-pass 5.5s linear infinite;
    }
    .subway-car {
        width: 42px;
        height: 15px;
        background: #2563eb;
        border-radius: 4px 7px 3px 3px;
        position: relative;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.2);
    }
    .subway-car::before {
        content: "";
        position: absolute;
        top: 3px;
        left: 5px;
        width: 22px;
        height: 5px;
        background: #dbeafe;
        border-radius: 2px;
    }
    .subway-car::after {
        content: "";
        position: absolute;
        top: 4px;
        right: 3px;
        width: 5px;
        height: 5px;
        background: #fde047;
        border-radius: 50%;
    }
    .subway-car.tail {
        background: #1d4ed8;
        border-radius: 4px;
    }
    @keyframes subway-pass {
        0% {
            left: -95px;
        }
        100% {
            left: 100%;
        }
    }
    .stat-card {
        background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 16px 18px;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    }
    .stat-label {
        font-size: 0.9rem;
        color: #64748b;
        margin-bottom: 6px;
        font-weight: 600;
    }
    .stat-value {
        font-size: 1.5rem;
        font-weight: 700;
        color: #0f172a;
    }
    .rank-card {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-left: 5px solid #2563eb;
        border-radius: 10px;
        padding: 12px 16px;
        margin-bottom: 10px;
        box-shadow: 0 1px 4px rgba(15, 23, 42, 0.03);
    }
    .chart-box {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 16px 18px;
        box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
    }
    </style>
    <div class="title-wrapper">
        <div class="main-title">지하철 승하차 API 분석</div>
        <div class="subway-track-container">
            <div class="subway-train">
                <div class="subway-car tail"></div>
                <div class="subway-car"></div>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.expander("프로젝트 설명서"):
    st.write("서울시 지하철 역별 승하차 인원 Open API 데이터를 조회하고 통계 및 시각화를 제공합니다.")
    st.write("사이드바의 달력에서 사용일자를 선택하면 해당 일자의 데이터 기본 정보, 요약 통계, 상위 역을 출력합니다.")
    st.write("역명(호선명) 기준 총승객수 상위 10개 항목의 막대·꺾은선 복합 그래프를 함께 확인할 수 있습니다.")

st.divider()

if not 인증키:
    st.error("환경변수 'seoulkey'가 설정되어 있지 않습니다. .env 파일을 확인해주세요.")
    st.stop()

url = f"http://openapi.seoul.go.kr:8088/{인증키}/json/CardSubwayStatsNew/1/1000/{use_ymd}"

try:
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    data = response.json()
except Exception as e:
    st.error(f"데이터 요청 중 오류가 발생했습니다: {e}")
    st.stop()

root_key = next((k for k in data.keys() if k != "RESULT"), None)
if not root_key or "row" not in data[root_key]:
    msg = data.get("RESULT", {}).get("MESSAGE", "해당 사용일자의 데이터가 없습니다.")
    st.warning(f"{msg} 다른 날짜를 선택해주세요.")
    st.stop()

rows = data[root_key]["row"]
if isinstance(rows, dict):
    rows = [rows]
if not rows:
    st.warning("해당 사용일자의 데이터가 없습니다. 다른 날짜를 선택해주세요.")
    st.stop()

df = pd.DataFrame(rows)
try:
    ride_col = pick_column(df, ["RIDE_PASGR_NUM", "GTON_TNOPE"])
    alight_col = pick_column(df, ["ALIGHT_PASGR_NUM", "GTOFF_TNOPE"])
    station_col = pick_column(df, ["SUB_STA_NM", "SBWY_STNS_NM"])
    line_col = pick_column(df, ["LINE_NUM", "SBWY_ROUT_LN_NM"])
except KeyError as e:
    st.error(f"컬럼 매핑 오류: {e}")
    st.stop()

st.subheader("[데이터 기본 정보]")
c1, c2, c3 = st.columns(3)
with c1:
    st.markdown(
        f"""
        <div class="stat-card">
            <div class="stat-label">총 수집된 역/노선 수</div>
            <div class="stat-value">{len(df)} 개</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with c2:
    st.markdown(
        f"""
        <div class="stat-card">
            <div class="stat-label">결측치</div>
            <div class="stat-value">{int(df.isna().sum().sum())} 개</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with c3:
    st.markdown(
        f"""
        <div class="stat-card">
            <div class="stat-label">중복 행</div>
            <div class="stat-value">{int(df.astype(str).duplicated().sum())} 개</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

df[ride_col] = pd.to_numeric(df[ride_col], errors="coerce").fillna(0).astype(int)
df[alight_col] = pd.to_numeric(df[alight_col], errors="coerce").fillna(0).astype(int)
df["총승객수"] = df[ride_col] + df[alight_col]

st.subheader("[총승객수 통계 요약]")
s1, s2, s3 = st.columns(3)
with s1:
    st.markdown(
        f"""
        <div class="stat-card">
            <div class="stat-label">최대 총승객수</div>
            <div class="stat-value">{int(df['총승객수'].max()):,} 명</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with s2:
    st.markdown(
        f"""
        <div class="stat-card">
            <div class="stat-label">최소 총승객수</div>
            <div class="stat-value">{int(df['총승객수'].min()):,} 명</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with s3:
    st.markdown(
        f"""
        <div class="stat-card">
            <div class="stat-label">평균 총승객수</div>
            <div class="stat-value">{round(df['총승객수'].mean()):,} 명</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

station_totals = (
    df.groupby(station_col)["총승객수"].sum().sort_values(ascending=False).head(3)
)
st.subheader("[역명별 총승객수 상위 3개 역]")
for idx, (station_name, total_val) in enumerate(station_totals.items(), start=1):
    st.markdown(
        f"""
        <div class="rank-card">
            <strong>{idx}위. {station_name}</strong> : {int(total_val):,}명
        </div>
        """,
        unsafe_allow_html=True,
    )

df["역명(호선명)"] = df[station_col].astype(str) + "(" + df[line_col].astype(str) + ")"
grouped = (
    df.groupby("역명(호선명)", as_index=False)[[ride_col, alight_col, "총승객수"]]
    .sum()
    .sort_values(by="총승객수", ascending=False)
    .head(10)
)

x = np.arange(len(grouped))

fig, ax1 = plt.subplots(figsize=(12, 6))

ax1.bar(x, grouped["총승객수"], width=0.8, color="steelblue", alpha=0.8, label="총승객수")
ax1.set_ylabel("총승객수")
ax1.set_xticks(x)
ax1.set_xticklabels(grouped["역명(호선명)"], rotation=45, ha="right")

ax2 = ax1.twinx()
ax2.plot(x, grouped[ride_col], color="crimson", marker="o", label="승차총승객수")
ax2.plot(x, grouped[alight_col], color="darkorange", marker="s", label="하차총승객수")
ax2.set_ylabel("승하차 승객수")
ax2.set_yticks(range(0, 140001, 20000))
ax2.set_ylim(0, 140000)

handles1, labels1 = ax1.get_legend_handles_labels()
handles2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(handles1 + handles2, labels1 + labels2, loc="upper right")

title_date = f"{use_ymd[:4]}년 {use_ymd[4:6]}월 {use_ymd[6:8]}일"
plt.title(
    f"[{title_date}] 지하철 역명(호선명)기준 승하차 인원 상위 10개 항목",
    fontweight="bold",
)
plt.tight_layout()

st.markdown('<div class="chart-box">', unsafe_allow_html=True)
st.pyplot(fig)
st.markdown("</div>", unsafe_allow_html=True)