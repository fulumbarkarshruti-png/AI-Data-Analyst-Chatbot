import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px

st.set_page_config(page_title="AI Data Analyst Chatbot - Shruti", page_icon="📊", layout="wide")
st.title("📊 AI Data Analyst Chatbot")
st.write("Query Sales Data in Plain English - No SQL Needed! | By Shruti Fulumbarkar")

# --- Sales Data Create (Resume nusar - Sales Data) ---
# Real Sales Data - 100 Rows
import random
random.seed(42)
cities = ['Mumbai','Pune','Nanded','Delhi','Bangalore']
products = ['Laptop','Mobile','Tablet','Headphones','Smartwatch']
data = []
for i in range(100):
    data.append({
        'Order_ID': 1000+i,
        'City': random.choice(cities),
        'Product': random.choice(products),
        'Quantity': random.randint(1,5),
        'Sales': random.randint(5000,60000),
        'Month': random.choice(['Jan','Feb','Mar','Apr'])
    })
df = pd.DataFrame(data)

# SQL Database madhe Tak - Resume nusar - SQL + Pandas
conn = sqlite3.connect(":memory:")
df.to_sql("sales", conn, index=False, if_exists="replace")

st.sidebar.header("About Project")
st.sidebar.write("Tech: Python, SQL, Streamlit, Pandas")
st.sidebar.write("Data: Sales Data - 100 Orders")
st.sidebar.write("Feature: Plain English → SQL → Answer")
st.sidebar.dataframe(df.head(5))

st.subheader("📋 Sales Data Preview")
st.dataframe(df.head(10))

# --- Chat Style Interface - Resume nusar ---
st.divider()
st.subheader("💬 Chat with Your Sales Data")

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": "Hi! 👋 Mi tumcha AI Data Analyst aahe. Sales data baddal plain English madhe vichara. Example: 'show total sales' / 'top products' / 'show summary'"}]

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# Quick Buttons - Non-technical users sathi
col1, col2, col3, col4 = st.columns(4)
if col1.button("Total Sales"):
    st.session_state.q = "show total sales"
if col2.button("Top Products"):
    st.session_state.q = "top products"
if col3.button("Show Summary"):
    st.session_state.q = "show summary"
if col4.button("Sales by City"):
    st.session_state.q = "sales by city"

prompt = st.chat_input("Sales baddal vichara... Example: top products", key="chat")

# Jar Button Dabla Tar - To Question Ghe
if "q" in st.session_state and st.session_state.q:
    prompt = st.session_state.q
    st.session_state.q = ""

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)

    p = prompt.lower()
    sql = ""
    reply = ""
    result = None
    fig = None

    # Plain English -> SQL - Resume nusar Logic
    if "total" in p and "sales" in p:
        sql = "SELECT SUM(Sales) as Total_Sales FROM sales"
        result = pd.read_sql(sql, conn)
        reply = f"Total Sales: Rs. {result.iloc[0,0]:,.0f}"
    elif "top" in p and "product" in p:
        sql = "SELECT Product, SUM(Sales) as Total_Sales, SUM(Quantity) as Total_Qty FROM sales GROUP BY Product ORDER BY Total_Sales DESC"
        result = pd.read_sql(sql, conn)
        reply = "Top Products by Sales:"
        fig = px.bar(result, x='Product', y='Total_Sales', title="Top Products by Sales", color='Product')
    elif "summary" in p or "summar" in p:
        sql = "SELECT COUNT(*) as Total_Orders, SUM(Sales) as Total_Sales, AVG(Sales) as Avg_Sales FROM sales"
        result = pd.read_sql(sql, conn)
        reply = f"Summary:\n- Total Orders: {result.iloc[0,0]}\n- Total Sales: Rs. {result.iloc[0,1]:,.0f}\n- Avg Sales: Rs. {result.iloc[0,2]:,.0f}"
    elif "city" in p:
        sql = "SELECT City, SUM(Sales) as Total_Sales FROM sales GROUP BY City ORDER BY Total_Sales DESC"
        result = pd.read_sql(sql, conn)
        reply = "Sales by City:"
        fig = px.bar(result, x='City', y='Total_Sales', title="Sales by City", color='City')
    elif "average" in p or "avg" in p:
        sql = "SELECT AVG(Sales) as Avg_Sales FROM sales"
        result = pd.read_sql(sql, conn)
        reply = f"Average Sales: Rs. {result.iloc[0,0]:,.0f}"
    elif "month" in p:
        sql = "SELECT Month, SUM(Sales) as Total_Sales FROM sales GROUP BY Month"
        result = pd.read_sql(sql, conn)
        reply = "Sales by Month:"
        fig = px.bar(result, x='Month', y='Total_Sales', title="Sales by Month", color='Month')
    elif "count" in p or "how many" in p:
        sql = "SELECT COUNT(*) as Total_Orders FROM sales"
        result = pd.read_sql(sql, conn)
        reply = f"Total Orders: {result.iloc[0,0]}"
    else:
        sql = "SELECT * FROM sales LIMIT 5"
        result = pd.read_sql(sql, conn)
        reply = f"'{prompt}' sathi - Top 5 Sales Records dakhavte. Try kara: total sales / top products / show summary / sales by city"

    # Answer Dakhva - SQL Sobat - Interviewer la SQL Dakhavayla
    st.session_state.messages.append({"role": "assistant", "content": reply})
    with st.chat_message("assistant"):
        st.write(reply)
        st.code(sql, language="sql")
        st.caption("👆 Plain English → SQL Query - Auto Generated - Tumhala SQL lihaychi garaj nahi!")
        if result is not None:
            st.dataframe(result)
        if fig is not None:
            st.plotly_chart(fig, use_container_width=True)

if st.sidebar.button("Chat Clear Kar"):
    st.session_state.messages = [{"role": "assistant", "content": "Hi! Sales data baddal vichara!"}]
    st.rerun()