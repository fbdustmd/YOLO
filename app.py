"""완성 예제: 로컬 PC의 CPU에서 이미지 객체 탐지."""
from collections import Counter
from pathlib import Path
from threading import Lock

from PIL import Image, ImageOps, UnidentifiedImageError
from ultralytics import YOLO
import streamlit as st

ROOT = Path(__file__).resolve().parent
MODEL_PATH = ROOT / "models" / "yolo11n.pt"



@st.cache_resource
def load_model():
    """페이지가 다시 실행되어도 모델을 재사용합니다."""
    # 캐시된 모델을 여러 세션이 동시에 호출하지 않도록 잠금도 공유합니다.
    return YOLO(str(MODEL_PATH)), Lock()


st.set_page_config(page_title="사진 속 물체 탐지 및 개수 분석기", layout="wide")
st.title("사진 속 물체 탐지 및 개수 분석기")
st.write("예제 사진이나 내 사진을 선택하고, 신뢰도 기준에 따라 탐지 결과가 어떻게 달라지는지 비교하세요.")
st.caption("YOLO11 nano · CPU 추론 · 모델을 재학습하지 않습니다.")

confidence = st.slider("최소 탐지 신뢰도", 0.05, 0.95, 0.25, 0.05, help="기준을 높이면 점수가 낮은 후보가 제외됩니다.")
use_example = st.radio("분석할 사진", ["예제 사진", "내 사진"], horizontal=True) == "예제 사진"
uploaded = st.file_uploader("이미지 선택", type=["jpg", "jpeg", "png"]) if not use_example else None
image_source = ROOT / "assets" / "astronaut.png" if use_example else uploaded

if image_source is None:
    st.info("JPG 또는 PNG 사진을 선택하세요.")
    st.stop()

if uploaded is not None and not use_example and uploaded.size > 10 * 1024 * 1024:
    st.warning("실습에서는 10MB 이하의 이미지를 사용하세요.")
    st.stop()

try:
    # EXIF 회전 방향을 반영하고, 흑백/RGBA 이미지도 RGB로 통일합니다.
    with Image.open(image_source) as source:
        image = ImageOps.exif_transpose(source).convert("RGB")
        image.thumbnail((1600, 1600))
except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
    st.error("이미지를 읽지 못했습니다. 정상적인 JPG 또는 PNG 파일을 선택하세요.")
    st.stop()

run_detection = st.button("탐지 시작", type="primary")
left, right = st.columns(2)
left.image(image, caption="원본 이미지", width="stretch")

if run_detection:
    if not MODEL_PATH.is_file():
        st.error("모델 파일이 없습니다. 터미널에서 python prepare_model.py를 실행하세요.")
        st.stop()
    try:
        with st.spinner("CPU에서 객체를 찾고 있습니다..."):
            model, model_lock = load_model()
            with model_lock:
                result = model.predict(
                    image, conf=confidence, device="cpu", verbose=False
                )[0]
        # Ultralytics의 plot() 결과는 BGR, Streamlit 기본 표시는 RGB입니다.
        annotated_rgb = result.plot()[:, :, ::-1]
        right.image(annotated_rgb, caption="탐지 결과", width="stretch")
        count = len(result.boxes)
        totals = Counter(result.names[int(i)] for i in result.boxes.cls.tolist())
        st.subheader("종류별 탐지 결과")
        st.write(f"총 {count}개 · {len(totals)}종")
        if totals:
            st.table([{"종류": label, "개수": number} for label, number in totals.most_common()])
        if count == 0:
            st.warning("현재 임계값에서 찾은 객체가 없습니다. 다른 이미지도 비교하세요.")
        else:
            st.success("탐지가 끝났습니다. 원본과 결과를 비교해보세요.")
        st.caption(f"Confidence 임계값: {confidence:.2f}. 점수는 정답률이 아닙니다.")
    except Exception as exc:
        st.error("모델 실행에 실패했습니다. 아래 오류와 README의 문제 해결을 확인하세요.")
        st.code(f"{type(exc).__name__}: {exc}")

st.caption("위젯을 바꾸면 화면이 다시 실행됩니다. 탐지 시작을 다시 눌러 결과를 확인하세요.")

