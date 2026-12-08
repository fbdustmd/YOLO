# 사진 속 물체 탐지 및 개수 분석기

사진 한 장에서 YOLO11n이 탐지한 물체를 확인하고 종류별 수를 집계하는 Streamlit 앱입니다. 10주차 수업 자료 Week10_YOLO_Practice.zip의 app.py를 수정했고, 11주차 실습의 GitHub Actions 워크플로를 적용했습니다. 모델, 예제 사진, 외부 코드의 출처와 이용 조건은 MODEL_INFO.md, THIRD_PARTY_NOTICES.md, LICENSE에 있습니다.

## Windows 실행 방법
Python 3.11 또는 3.12가 설치된 PC에서 압축을 풀고 app.py가 있는 폴더의 터미널에서 실행합니다.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install torch==2.5.1 torchvision==0.20.1 --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python prepare_model.py
.\.venv\Scripts\python -m streamlit run app.py
```

Python 3.11을 사용할 때는 첫 줄에서 -3.11을 지정합니다. ZIP에는 검증용 모델이 포함됩니다. Git으로 받은 경우 prepare_model.py가 공식 가중치를 다운로드한 뒤 SHA-256을 확인합니다.

## 시연
1. 예제 사진과 기본 신뢰도 0.25에서 탐지 시작을 누릅니다. 원본과 박스 이미지를 비교한 뒤 표의 행을 확인합니다.
2. 0.80으로 올리고 다시 탐지합니다. 사라진 박스가 집계표에서도 사라집니다. 예제의 sports ball은 헬멧을 공으로 잘못 분류한 결과입니다.
3. 내 사진을 선택해 10 MB 이하 JPG 또는 PNG로 반복합니다. 탐지된 물체가 없으면 0개로 표시합니다.

## 구현과 검사
기존 고정 임계값을 슬라이더로 변경하고, 예측 결과의 클래스 번호를 모델의 이름으로 변환해 Counter로 집계합니다. 표와 이미지가 한 번의 추론 결과를 공유합니다. main 대상 PR에서 문법 검사, 모델 검증, 실제 예제 사진을 사용한 Streamlit 테스트를 실행합니다. 로컬 검사 명령은 `.\.venv\Scripts\python -m unittest -v`입니다.
# YOLO
