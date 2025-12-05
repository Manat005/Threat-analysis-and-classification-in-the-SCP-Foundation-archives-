import streamlit as st
import pandas as pd
import pickle
import plotly.express as px
import re

# Настройка страницы
st.set_page_config(page_title="SCP Foundation | Analytics", page_icon="☢️", layout="wide")

# Загрузка модели и векторизатора
@st.cache_resource
def load_resources():
    try:
        with open('scp_model.pkl', 'rb') as f:
            model = pickle.load(f)
        with open('scp_vectorizer.pkl', 'rb') as f:
            vectorizer = pickle.load(f)
        return model, vectorizer
    except FileNotFoundError:
        st.error("Пожалуйста, сначала запустите ноутбук '2_analysis.ipynb', чтобы создать модель!")
        return None, None

# Загрузка данных
@st.cache_data
def load_data():
    return pd.read_csv('scp_raw_data.csv')

model, vectorizer = load_resources()
df = load_data()

# --- ИНТЕРФЕЙС ---
st.title("☢️ SCP FOUNDATION: DECISION SUPPORT SYSTEM")
st.markdown("Automated Threat Analysis & Classification Terminal")

# Сайдбар
st.sidebar.header("🗂 Data Filters")
selected_class = st.sidebar.multiselect("Filter by Class", df['Object_Class'].unique(), default=df['Object_Class'].unique())
filtered_df = df[df['Object_Class'].isin(selected_class)]

# KPI Метрики
col1, col2, col3 = st.columns(3)
col1.metric("Total Archives", len(filtered_df))
col2.metric("Keter Threats", len(filtered_df[filtered_df['Object_Class'] == 'Keter']))
avg_breach = filtered_df['Containment_Breaches'].mean()
col3.metric("Avg Breaches", f"{avg_breach:.1f}")

st.markdown("---")

# Графики
c1, c2 = st.columns(2)
with c1:
    st.subheader("Containment Breaches Distribution")
    fig = px.histogram(filtered_df, x="Containment_Breaches", color="Object_Class", nbins=20, 
                       color_discrete_map={'Safe':'green', 'Euclid':'yellow', 'Keter':'red'})
    st.plotly_chart(fig, use_container_width=True)

with c2:
    st.subheader("Clearance Level Ratio")
    fig2 = px.pie(filtered_df, names="Object_Class", values="Clearance_Level", hole=0.4,
                  color="Object_Class", color_discrete_map={'Safe':'green', 'Euclid':'yellow', 'Keter':'red'})
    st.plotly_chart(fig2, use_container_width=True)

# --- ML DEMO ---
st.markdown("---")
st.header("🧠 AI Classifier Protocol")
st.info("Enter a description of a new anomaly to predict its Object Class.")

user_text = st.text_area("Anomaly Description", "The object is a humanoid entity that moves when not observed. It is hostile.")

if st.button("ANALYZE THREAT LEVEL"):
    if model and vectorizer:
        # Очистка и предсказание
        clean_input = re.sub(r'[^\w\s]', '', user_text.lower())
        vec_input = vectorizer.transform([clean_input])
        prediction = model.predict(vec_input)[0]
        
        # Визуализация результата
        if prediction == 'Keter':
            st.error(f"🛑 CRITICAL THREAT DETECTED: {prediction}")
        elif prediction == 'Euclid':
            st.warning(f"⚠️ VARIABLE THREAT DETECTED: {prediction}")
        else:
            st.success(f"✅ NO THREAT DETECTED: {prediction}")
    else:
        st.error("Model not loaded.")
