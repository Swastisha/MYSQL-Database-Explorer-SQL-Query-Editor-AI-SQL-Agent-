# 🗄️ MySQL Database Explorer, SQL Query Editor & AI SQL Assistant

A Streamlit app to explore a MySQL server, run read-only SQL queries, and ask questions in plain English. Google Gemini converts each question into a MySQL query, which the app then runs and displays.



## ✨ Features

### 1. Database Explorer
- Connects to a MySQL server and lists all available databases
- Select a database and a table from dropdowns
- Preview the first 5 records of the selected table
- See the active database, active table and total column count at a glance

### 2. Schema and Metadata
- View column names, data types, keys and defaults for the selected table

### 3. Manual SQL Query Editor
- Write your own SQL and view the results in an interactive table
- Download results as a CSV file
- Only read-only queries (`SELECT`, `WITH`, `DESCRIBE`, `SHOW`) are allowed

### 4. AI SQL Assistant (Text-to-SQL)
- Ask a question about the selected table in plain English
- The app sends the table schema and your question to Gemini, which returns a MySQL query
- The generated SQL is shown first, then validated and executed
- Supports filtering, aggregations, DISTINCT, duplicate and missing-record checks, regex lookups, and window functions such as `ROW_NUMBER()`, `RANK()` and running totals

## 🛠️ Tech Stack
| Layer | Tools |
|---|---|
| Frontend | Streamlit |
| Database | MySQL |
| Database connectivity | SQLAlchemy, PyMySQL |
| Data handling | Pandas |
| AI | Google Gemini API (`google-genai`) |

## 🧠 How the AI Assistant Works
1. The user types a question in plain English
2. The app runs `DESCRIBE` on the selected table to get its schema
3. The schema and question are sent to Gemini with strict rules to return only a read-only MySQL query
4. The returned query is checked against a keyword blocklist
5. If it passes, the query runs on MySQL and the result is shown as a table

## 🔒 Safety Measures
- Queries must start with an allowed read-only keyword
- Queries containing `DROP`, `DELETE`, `INSERT`, `UPDATE`, `TRUNCATE` or `ALTER` are blocked
- The AI prompt restricts Gemini to read-only queries on the selected table
- Database credentials and the API key are stored in Streamlit secrets, not in the code

> **Note:** Keyword filtering is only a basic safeguard. For real protection, connect using a MySQL user that has **read-only (SELECT) privileges**.

## 🚀 Getting Started

### Prerequisites
- Python 3.14 (the version this app was developed and tested on)
- A running MySQL server
- A Google Gemini API key

### Installation
```bash
git clone https://github.com/Swastisha/MYSQL-Database-Explorer-SQL-Query-Editor-AI-SQL-Agent-.git
cd MYSQL-Database-Explorer-SQL-Query-Editor-AI-SQL-Agent-
pip install -r requirements.txt
```
pip install -r requirements.txt
```

### Configuration
Create a file at `.streamlit/secrets.toml`:
```toml
GEMINI_API_KEY = "your_gemini_api_key"

[mysql]
url = "mysql+pymysql://user:password@host"
```

### Run the app
```bash
streamlit run app.py
```
Then open the local URL shown in the terminal (usually `http://localhost:8501`).

## 📁 Project Structure
```
├── app.py                  # Streamlit app (explorer, SQL editor, AI assistant)
├── requirements.txt        # Python dependencies
├── screenshots/            # App screenshots
└── .streamlit/
    └── secrets.toml        # Credentials (not committed)
```

## 💡 Example Questions
- "How many rows are in this table?"
- "Show duplicate records based on email"
- "What are the top 10 customers by total amount?"
- "Rank products by sales within each category"
- "Show distinct values in the city column"

## ⚠️ Limitations
- The AI assistant works on **one selected table at a time** and does not join across tables
- AI-generated SQL can be wrong for ambiguous questions; use the Manual SQL Editor to refine it
- Tested with MySQL only

## 🔮 Future Improvements
- Multi-table and join support using the full database schema
- CSV download and charts for AI query results
- Query history
- Conversation memory for follow-up questions

## 👩‍💻 Author
**Swastisha Mukherjee**
[GitHub](https://github.com/Swastisha)
