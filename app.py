
# import streamlit as st
# import pandas as pd
# import sqlite3
# import google.generativeai as genai
# import os
# from dotenv import load_dotenv

# # ---------------------------
# # Load Gemini API
# # ---------------------------
# load_dotenv()
# genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# # Use fast model (no quota issues)
# model = genai.GenerativeModel("models/gemini-flash-latest")

# # ---------------------------
# # Streamlit UI
# # ---------------------------
# st.set_page_config(page_title="Talk to CSV", page_icon="📊")
# st.title("📊 Talk to Your CSV using AI")

# uploaded_file = st.file_uploader("Upload your CSV file", type=["csv"])

# if uploaded_file:
#     # Read CSV
#     df = pd.read_csv(uploaded_file)

#     st.success("CSV Uploaded!")

#     st.subheader("Preview")
#     st.dataframe(df)

#     columns = list(df.columns)

#     st.subheader("Columns in your dataset")
#     st.write(columns)

#     # ---------------------------
#     # Load into SQLite
#     # ---------------------------
#     conn = sqlite3.connect("data.db")
#     df.to_sql("data", conn, if_exists="replace", index=False)

#     st.success("Data loaded into SQLite database")

#     # ---------------------------
#     # Ask Question
#     # ---------------------------
#     st.subheader("Ask your data in English")
#     user_question = st.text_input("Example: Show total sales by region")

#     if user_question:
#         prompt = f"""
# Convert the user's question into SQLite SQL.

# Table name: data
# Columns: {columns}

# Rules:
# - Use only the table data
# - Use only these columns
# - Output ONLY SQL
# - SQL must start with SELECT
# - No explanations

# Question: {user_question}
# """

#         response = model.generate_content(prompt)

#         raw_output = response.text.strip()

#         # Remove markdown if any
#         raw_output = raw_output.replace("```sql", "").replace("```", "").strip()

#         # Clean garbage before SELECT
#         if "select" in raw_output.lower():
#             sql_query = raw_output[raw_output.lower().index("select"):]
#         else:
#             sql_query = raw_output

#         sql_query = sql_query.strip()

#         st.subheader("Generated SQL")
#         st.code(sql_query)

#         # ---------------------------
#         # Run SQL
#         # ---------------------------
#         try:
#             result = pd.read_sql(sql_query, conn)

#             st.subheader("Query Result")
#             st.dataframe(result)

#         except Exception as e:
#             st.error("SQL Error: " + str(e))
import streamlit as st
import pandas as pd
import sqlite3
import google.generativeai as genai
import os
from dotenv import load_dotenv

# Load Gemini API
load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = genai.GenerativeModel("models/gemini-flash-latest")

st.set_page_config(page_title="Talk to CSV", page_icon="📊")
st.title("📊 Talk to Your CSV using AI")

uploaded_file = st.file_uploader("Upload your CSV file", type=["csv"])

if uploaded_file:
    df = pd.read_csv(uploaded_file)

    st.success("CSV Uploaded!")
    st.subheader("Preview")
    st.dataframe(df)

    columns = list(df.columns)
    st.subheader("Columns")
    st.write(columns)

    # Load into SQLite
    conn = sqlite3.connect("data.db")
    df.to_sql("data", conn, if_exists="replace", index=False)

    st.success("Data loaded into SQLite")

    # Ask question
    st.subheader("Ask your data")
    user_question = st.text_input("Example: Show total sales by region")

    if user_question:
        prompt = f"""
Convert the user's question into SQLite SQL.

Table name: data
Columns: {columns}

Rules:
- Output only SQL
- SQL must start with SELECT
- No explanations

Question: {user_question}
"""

        response = model.generate_content(prompt)
        raw_output = response.text.strip()
        raw_output = raw_output.replace("```sql", "").replace("```", "").strip()

        if "select" in raw_output.lower():
            sql_query = raw_output[raw_output.lower().index("select"):]
        else:
            sql_query = raw_output

        sql_query = sql_query.strip()

        st.subheader("Generated SQL")
        st.code(sql_query)

        try:
            result = pd.read_sql(sql_query, conn)

            st.subheader("Query Result")
            st.dataframe(result)

            # ---------------------------
            # Visualization
            # ---------------------------
            if len(result.columns) >= 2:
                st.subheader("Visualize")

                chart_type = st.selectbox("Choose chart type", ["Bar Chart", "Pie Chart"])

                x_col = result.columns[0]
                y_col = result.columns[1]

                if chart_type == "Bar Chart":
                    st.bar_chart(result.set_index(x_col)[y_col])

                if chart_type == "Pie Chart":
                    st.pyplot(result.set_index(x_col)[y_col].plot.pie(autopct="%1.1f%%").figure)

        except Exception as e:
            st.error("SQL Error: " + str(e))
