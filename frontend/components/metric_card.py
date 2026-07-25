import streamlit as st


def metric_card(title, value, subtitle, icon="📊"):
    with st.container(border=True):
        col1, col2 = st.columns([5, 1])

        with col1:
            st.caption(title)

        with col2:
            st.markdown(f"### {icon}")

        st.markdown(f"## {value}")
        st.caption(subtitle)