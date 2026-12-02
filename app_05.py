import pandas as pd
import streamlit as st
import plotly.express as px

# 데이터 불러오기
df = pd.read_csv("/content/drive/MyDrive/엔지니어링_데이터 분석/date/motor_analysis_result.csv")

# 컬럼명 변경
df = df.rename(columns={
    '다음측정시각': '목표시각',
    'AI예측': 'AI예측온도_C'
})

# 날짜형 변환
df["측정시각"] = pd.to_datetime(df["측정시각"])
df["목표시각"] = pd.to_datetime(df["목표시각"])

# 제목과 설명
st.title("철도 데이터 분석 대시보드")
st.write("설비 상태와 AI 점검 후보 및 온도 예측 결과를 확인합니다.")

# ★ 설비 선택
equipment = st.selectbox("설비 선택", df["설비ID"].unique())
view = df[df["설비ID"] == equipment].copy()

# ★ 기간 선택 (처음 값: 자료의 첫날 ~ 마지막 날)
start = st.date_input("시작일", view["측정시각"].min().date())
end = st.date_input("종료일", view["측정시각"].max().date())

# ★ 시작일과 종료일을 모두 포함해 조회
view = view[
    (view["측정시각"].dt.date >= start) &
    (view["측정시각"].dt.date <= end)
].sort_values("측정시각")

# ★ 조회 결과
st.subheader("조회 결과")
st.write("조회 설비:", equipment)
st.write("조회 기간:", start, "~", end)
st.write("조회 행 수:", len(view))

if len(view) == 0:
    st.warning("조회 결과가 없습니다. 날짜를 다시 선택하세요.")
    st.stop()

st.dataframe(view)

# ★ AI 점검 후보
st.subheader("AI 점검 후보")

candidates = view[view["AI결과"] == "확인후보"]

st.metric("AI 확인후보 건수", len(candidates))
st.dataframe(view["AI결과"].value_counts())

# 온도 추이와 AI 확인후보 그래프
fig = px.line(
    view,
    x="측정시각",
    y="온도_C",
    title="온도 추이와 AI 확인후보"
)

fig.add_scatter(
    x=candidates["측정시각"],
    y=candidates["온도_C"],
    mode="markers",
    name="확인후보",
    marker=dict(color="red", size=10)
)

st.plotly_chart(fig)
st.dataframe(candidates)

# ★ 다음 1시간 온도 예측
st.subheader("다음 1시간 온도 예측")

# 실제·예측이 모두 있는 행
pred = view.dropna(
    subset=["목표시각", "다음온도_C", "AI예측온도_C"]
).sort_values("목표시각")

if len(pred) == 0:
    st.warning("비교할 수 있는 예측 자료가 없습니다.")
    mae_text = "평가 자료 없음"

else:
    # 평균 절대 오차(MAE)
    mae = (
        pred["다음온도_C"] - pred["AI예측온도_C"]
    ).abs().mean()

    mae_text = f"{mae:.2f} ℃"

    st.metric("평균 절대 오차(MAE)", mae_text)
    st.write("비교한 자료:", len(pred), "건")

    # 실제 온도와 AI 예측 온도 그래프
    fig2 = px.line(
        pred,
        x="목표시각",
        y=["다음온도_C", "AI예측온도_C"],
        title="실제 온도와 AI 예측 온도"
    )

    st.plotly_chart(fig2)


# ==========================================
# 5교시 실습 : 업무메모와 결과 저장
# ==========================================

# ★ 업무메모
st.subheader("업무메모와 결과 저장")

# 업무메모 자동 작성
memo = f"""[설비 상태 분석 업무메모]

■ 조회 설비: {equipment}
■ 조회 기간: {start} ~ {end}
■ 전체 조회 건수: {len(view)}건
■ AI 확인후보 건수: {len(candidates)}건
■ 온도 예측 비교 건수: {len(pred)}건
■ 평균 절대 오차(MAE): {mae_text}

■ 점검 의견
AI 확인후보 시점의 온도, 진동, 전류 및 부하율을
확인할 필요가 있음.

AI 확인후보는 실제 고장 확정이 아닌 점검 대상임.

■ 추가 조치 사항

"""

# 업무메모 입력 및 수정
memo = st.text_area(
    "업무메모",
    value=memo,
    height=350
)

# ★ 업무메모 다운로드
st.download_button(
    label="업무메모 다운로드(TXT)",
    data=memo.encode("utf-8-sig"),
    file_name="motor_memo.txt",
    mime="text/plain"
)

# ★ 조회 결과 CSV 다운로드
st.download_button(
    label="조회 결과 다운로드(CSV)",
    data=view.to_csv(index=False).encode("utf-8-sig"),
    file_name="motor_view_result.csv",
    mime="text/csv"
)

# ★ AI 확인후보 CSV 다운로드
st.download_button(
    label="AI 확인후보 다운로드(CSV)",
    data=candidates.to_csv(index=False).encode("utf-8-sig"),
    file_name="motor_ai_candidates.csv",
    mime="text/csv"
)
