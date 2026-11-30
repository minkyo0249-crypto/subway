# 🚇 서울시 지하철 승하차 API 분석 웹 앱

서울시 열린데이터 광장 Open API를 기반으로 선택한 일자의 역별 지하철 승하차 인원 데이터를 조회, 분석 및 시각화하는 Streamlit 대시보드 웹 애플리케이션입니다.

---

## 📌 주요 기능

1. **날짜별 데이터 조회**: 사이드바의 날짜 선택기를 통해 특정 일자의 지하철 승하차 통계를 실시간으로 API 요청
2. **요약 데이터 및 품질 확인**: 
   - 총 수집 역/노선 수, 결측치 개수, 중복 행 개수 출력
   - 해당 일자의 승객수 (최대 / 최소 / 평균) 요약 통계 제공
3. **상위 역 순위 카드**: 총승객수 기준 상위 3개 역 정보 표시
4. **시각화 그래프**:
   - 총승객수 기준 상위 10개 역(호선 포함) 추출
   - 막대 그래프(총승객수) 및 꺾은선 그래프(승차/하차 인원) 복합 시각화
5. **다양한 OS 한글 폰트 대응**: Windows(`NanumGothic`), macOS(`AppleGothic`), Linux 환경 자동 호환

---

## 🛠 기술 스택

- **Frontend / Dashboard**: Streamlit
- **Data Analysis**: Pandas, NumPy
- **Visualization**: Matplotlib
- **Network / API**: Requests
- **Data Source**: 서울 열린데이터 광장 (`CardSubwayStatsNew` API)

---

## 🚀 설치 및 실행 방법

### 1. 프로젝트 복사 (Clone) 및 이동
```bash
git clone <REPOSITORY_URL>
cd <REPOSITORY_FOLDER>
```

### 2. 가상환경 생성 및 필수 패키지 설치
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

pip install streamlit pandas numpy matplotlib requests
```

### 3. API 키 설정 (`.streamlit/secrets.toml`)
프로젝트 루트 디렉토리에 `.streamlit` 폴더를 생성하고 `secrets.toml` 파일에 서울시 Open API 인증키를 설정합니다.

```toml
# .streamlit/secrets.toml
seoulkey = "발급받은_서울시_OPEN_API_KEY"
```

> ⚠️ **주의**: `.streamlit/secrets.toml` 파일은 GitHub 등 공용 저장소에 올리지 않도록 `.gitignore`에 추가해 주세요.

### 4. 애플리케이션 실행
```bash
streamlit run subwayapp.py
```

---

## 📂 프로젝트 구조

```text
├── subwayapp.py               # Streamlit 메인 애플리케이션 코드
├── README.md                  # 프로젝트 설명서
└── .streamlit/
    └── secrets.toml           # API 키 등 보안 정보 (사용자 작성 필요)
```

---

## 📊 화면 구성 예시

- **상단**: 웹앱 타이틀 및 CSS 애니메이션 (지하철 통과 효과)
- **사이드바**: 날짜 선택 캘린더 Widget
- **본문 1**: 데이터 기본 정보 (수집 수, 결측치, 중복)
- **본문 2**: 총승객수 통계 요약 (최대, 최소, 평균)
- **본문 3**: 승객수 상위 3개 역 Ranking Card
- **본문 4**: 상위 10개 역 승하차 데이터 복합 차트 (Matplotlib)