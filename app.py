import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="GBBO Bakers", page_icon="🎂", layout="wide")

@st.cache_data
def load_data():
    df = pd.read_csv("Bakers.csv")
    df["Gender"] = df["Gender"].map({"M": "Male", "F": "Female"})
    return df

df = load_data()
seasons = sorted(df["Season"].unique())

st.title("Great British Bake Off — Bakers by Season")

selected_season = st.select_slider("Select Season", options=seasons, value=seasons[0])

season_df = df[df["Season"] == selected_season].reset_index(drop=True)

col_stats1, col_stats2, col_stats3, col_stats4 = st.columns(4)
col_stats1.metric("Bakers", len(season_df))
col_stats2.metric("Average Age", f"{season_df['Age'].mean():.0f}")
col_stats3.metric("Female", int((season_df["Gender"] == "Female").sum()))
col_stats4.metric("Male", int((season_df["Gender"] == "Male").sum()))

st.divider()

tab_gallery, tab_charts, tab_table = st.tabs(["Baker Gallery", "Charts", "Data Table"])

with tab_gallery:
    cols_per_row = 4
    for row_start in range(0, len(season_df), cols_per_row):
        row_bakers = season_df.iloc[row_start : row_start + cols_per_row]
        cols = st.columns(cols_per_row)
        for col, (_, baker) in zip(cols, row_bakers.iterrows()):
            with col:
                try:
                    st.image(baker["Image Link"], use_container_width=True)
                except Exception:
                    st.markdown("_(no image)_")
                gender_icon = "♀" if baker["Gender"] == "Female" else "♂"
                st.markdown(
                    f"**{baker['Baker']}** {gender_icon}  \nAge: {baker['Age']}"
                )

with tab_charts:
    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        gender_counts = season_df["Gender"].value_counts().reset_index()
        gender_counts.columns = ["Gender", "Count"]
        fig_gender = px.pie(
            gender_counts,
            names="Gender",
            values="Count",
            title="Gender Split",
            color="Gender",
            color_discrete_map={"Female": "#e377c2", "Male": "#1f77b4"},
            hole=0.4,
        )
        fig_gender.update_layout(margin=dict(t=40, b=0, l=0, r=0))
        st.plotly_chart(fig_gender, use_container_width=True)

    with chart_col2:
        fig_age = px.bar(
            season_df.sort_values("Age"),
            x="Baker",
            y="Age",
            color="Gender",
            color_discrete_map={"Female": "#e377c2", "Male": "#1f77b4"},
            title="Baker Ages",
        )
        fig_age.update_layout(xaxis_tickangle=-45, margin=dict(t=40, b=80))
        st.plotly_chart(fig_age, use_container_width=True)

    fig_all = px.scatter(
        df,
        x="Season",
        y="Age",
        color="Gender",
        color_discrete_map={"Female": "#e377c2", "Male": "#1f77b4"},
        hover_data=["Baker"],
        title="All Bakers — Age Across Seasons",
        opacity=0.7,
    )
    fig_all.add_vline(x=selected_season, line_dash="dash", line_color="orange", annotation_text=f"Season {selected_season}")
    fig_all.update_layout(margin=dict(t=40, b=0))
    st.plotly_chart(fig_all, use_container_width=True)

with tab_table:
    display_df = season_df[["Baker", "Age", "Gender"]].copy()
    st.dataframe(display_df, use_container_width=True, hide_index=True)
