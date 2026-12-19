import streamlit as st 
st.set_page_config(page_title="MySQL Database Explorer", layout="wide")
import pandas as pd
from google import genai
import pymysql
from sqlalchemy import create_engine, text
st.title("MYSQL DATABASE EXPLORER")
engine = create_engine(st.secrets["mysql"]["url"])
with engine.connect() as conn:
    result = conn.execute(text("SHOW DATABASES"))
    databases = [row[0] for row in result]
    with st.sidebar:
        st.header("Navigation and Status")
        st.success("Connected to MYSQL Server")
        st.info(f"Available Databases: {len(databases)}")
    db_col, table_col = st.columns(2)
    with db_col:
        selected_database = st.selectbox("1. SELECT A DATABASE", databases)
    if selected_database:
        with engine.connect() as conn:
            result = conn.execute(text(f"SHOW TABLES FROM`{selected_database}`"))
            tables = [row[0] for row in result]
        with table_col:
            selected_tables_from_selected_databases = st.selectbox(
                "2. SELECT A TABLE", tables
            )
    if selected_tables_from_selected_databases:
        query_1 = f"SELECT * FROM `{selected_database}`.`{selected_tables_from_selected_databases}` LIMIT 5"
        df = pd.read_sql(query_1, con= engine)
        with st.expander("Preview First 5 Records", expanded = False):
            st.dataframe(df.head(5), hide_index= True)
        metadata_query = f"DESCRIBE `{selected_database}`.`{selected_tables_from_selected_databases}`"
        metadata_df = pd.read_sql(metadata_query,con= engine)
        schema_context_for_gemini_llm = metadata_df.to_string(index= False)
        col1, col2, col3 = st.columns(3)
        col1.metric("Active Database",selected_database)
        col2.metric("Active Table", selected_tables_from_selected_databases)
        col3.metric("Total Columns", len(metadata_df))
        tab1, tab2, tab3 = st.tabs([
            "Schema and Metadata",
            "Manual SQL Query Editor",
            "AI SQL Assistant"
        ])
        with tab1:
            with st.expander("View Table Columns, Datatypes and Metadata", expanded= False):
                st.write(f"**Total Columns:**{len(metadata_df)}")
                st.dataframe(metadata_df,hide_index=True)
        with tab2:
            st.subheader("MANUAL SQL QUERY EDITOR")
            custom_sql_by_user = st.text_area(
                "Write a SQL query:",
                placeholder = f"SELECT * FROM `{selected_database}`.`{selected_tables_from_selected_databases}` LIMIT 5;"
            )
            if st.button("Run Custom SQL") and custom_sql_by_user.strip():
                forbidden_keywords = ["DROP", "DELETE", "INSERT", "TRUNCATE", "UPDATE", 'ALTER']
                upper_custom = custom_sql_by_user.strip().upper()
                if not upper_custom.startswith(("SELECT", "WITH", "DESCRIBE","SHOW")) or any (word in upper_custom for word in forbidden_keywords):
                    st.error("Blocked: Only read-only SELECT, WITH, DESCRIBE or SHOW queries are permitted. ")
                else:
                    try:
                        custom_df = pd.read_sql(custom_sql_by_user, con= engine)
                        if custom_df.empty:
                            st.info("Query executed successfully but returned 0 rows. ")
                        else:
                            st.dataframe(custom_df, hide_index=True)
                            st.download_button(
                                label="Download Result as CSV",
                                data = custom_df.to_csv(index=False).encode("utf-8"),
                                file_name = "table_output_from_manual_sql_query.csv",
                                mime = "text/csv"
                            )
                    except Exception as e:
                        st.error(f"SQL Error {e}")
                
            
        with tab3:
            st.subheader("ASK YOUR SQL AGENT QUESTIONS ABOUT THE DATA IN THE TABLES OF THE DATABASES")
            user_question = st.text_input("Ask a question about any table:")
            client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
            if st.button("Generate queries and run SQL") and user_question:
                    prompt = f"""
                    You are an expert and trained MYSQL Database Assistant.
                    Write a valid SQL Query to answer the user's questions.
                    Database Name: `{selected_database}`
                    Table Name: `{selected_tables_from_selected_databases}`
                    Table Schema: (columns and datatypes):
                    {schema_context_for_gemini_llm}
                    User question: {user_question}
                    Strict rules:
                    1. whenever a user asks a question about data in the tables of the databases, return only raw SQL queries that work on MYSQL databases. Do not generate queries that work on Oracle, PostGRESQL or any other SQL servers
                    Remember: Always and only return SQL queries that work on MYSQL databases. Return queries that are optimized and do not use extra memory space than it needs to.
                    2. Do not return any statements except SQL queries. No comments using ticks, hashtags and markdown formatting should be returned
                    3. Always reference the table and the database the table belongs to as `{selected_database}`.`{selected_tables_from_selected_databases}`
                    4. If a user clicks a database that has no tables, return a MYSQL query SELECT 'Empty database - no tables found' AS Status;
                    5. Only generate read-only SQL queries including SELECT FROM WHERE GROUP BY HAVING, CTES, Window Functions and Row Level Security whenever applicable. 
                    6. Do not give user permission to use DROP, DELETE, TRUNCATE, INSERT, CHANGE DATATYPES SUCH AS STR_TO_DATE, VARCHAR TO INTEGER, INTEGER TO CHAR OR VARCHAR. If a user attempts any of these commands then return SELECT 'Permission blocked to edit schema' AS error_message;
                    7. If a user uses wildcard expressions or regular expressions in the searchbox to find an ID, a name or any other value, give permission to the user to lookup values using regex
                    8. If a user searches for distinct and unique records by using the word DISTINCT, return DISTINCT values from the tables of databases as `{selected_database}`.`{selected_tables_from_selected_databases}`. generate the sql query that uses DISTINCT as the key word for such searches.
                    9. If a user checks the datatype of a table of a selected database as `{selected_database}`.`{selected_tables_from_selected_databases}` RETURN the exact MYSQL query that uses DESCRIBE
                    10. If a user checks whether two or more tables can be joined to check certain records or a UNION can be achieved do return the relevant MYSQL queries.
                    11. Write relevant MYSQL query  when a user searches for missing records of `{selected_database}`.`{selected_tables_from_selected_databases}` 
                    12. Write relevant MYSQL query when user searches for duplicate records of `{selected_database}`.`{selected_tables_from_selected_databases}`.
                    13. If a user searches for aggregations on integers, return relevant MYSQL queries for the same of `{selected_database}`.`{selected_tables_from_selected_databases}`
                    14. You may use MySQL 8.0 window functions (such as ROW_NUMBER(), RANK(), DENSE_RANK(), and running totals with OVER()) whenever the user asks for rankings, top-N per category, or running totals.
                    15. queries must strictly stay scoped to the single selected database  (`{selected_database}`). Never access system schemas (mysql, information_schema, sys, performance_schema), and only execute read-only SELECT statements"""
                    with st.spinner("Generating SQL Query ..."):
                        response = client.models.generate_content(
                            model= "gemini-2.5-flash",
                            contents= prompt
                        )                               
                    sql_query = response.text.strip().replace("```sql","").replace("```","").strip()
                    st.subheader("Generated SQL Query")
                    st.code(sql_query, language= "sql")
                    forbidden_keywords = ["DROP", "DELETE", "TRUNCATE", "INSERT", "UPDATE", "ALTER"]
                    upper_sql = sql_query.upper()
                    if not upper_sql.startswith(("SELECT", "WITH", "DESCRIBE")) or any(word in upper_sql for word in forbidden_keywords):
                        st.error("Blocked: Only read-only SELECT, WITH or DESCRIBE queries are permitted. ")
                    else:
                        try:
                            result_df = pd.read_sql(sql_query, con= engine)
                            st.subheader("Query Result")
                            if result_df.empty:
                                st.info("No matching records found. ")
                            else:
                                st.dataframe(result_df, hide_index= True)
                        except Exception as e:
                            st.error(f"SQL Execution Error: {e}")


                    



                    
                
