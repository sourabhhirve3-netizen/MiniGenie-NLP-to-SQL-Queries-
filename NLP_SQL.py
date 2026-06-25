import pyodbc
import pandas as pd
import requests

# =========================
# SQL CONNECTION INPUT
# =========================

server = input("Server Name: ")
database = input("Database Name: ")
username = input("Username: ")
password = input("Password: ")

try:

    conn = pyodbc.connect(
        f"""
        DRIVER={{ODBC Driver 17 for SQL Server}};
        SERVER={server};
        DATABASE={database};
        UID={username};
        PWD={password};
        """
    )

    print("\n✅ Connected Successfully")

except Exception as e:
    print(f"\n❌ Connection Failed: {e}")
    exit()

# =========================
# GET TABLES
# =========================

tables_query = """
SELECT TABLE_SCHEMA, TABLE_NAME
FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_TYPE='BASE TABLE'
ORDER BY TABLE_SCHEMA, TABLE_NAME
"""

tables_df = pd.read_sql(tables_query, conn)

print("\nAvailable Tables:")
print("-" * 60)

for idx, row in tables_df.iterrows():
    print(f"{idx + 1}. {row['TABLE_SCHEMA']}.{row['TABLE_NAME']}")

table_choice = int(input("\nSelect Table Number: "))

selected_schema = tables_df.iloc[table_choice - 1]["TABLE_SCHEMA"]
selected_table = tables_df.iloc[table_choice - 1]["TABLE_NAME"]

full_table_name = f"{selected_schema}.{selected_table}"

# =========================
# GET COLUMN DETAILS
# =========================

columns_query = f"""
SELECT
    COLUMN_NAME,
    DATA_TYPE
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_SCHEMA='{selected_schema}'
AND TABLE_NAME='{selected_table}'
ORDER BY ORDINAL_POSITION
"""

columns_df = pd.read_sql(columns_query, conn)

schema_text = f"Table: {full_table_name}\n\nColumns:\n"

for _, row in columns_df.iterrows():
    schema_text += f"{row['COLUMN_NAME']} ({row['DATA_TYPE']})\n"

print("\nSelected Table Schema:")
print("-" * 60)
print(schema_text)

print("\n" + "=" * 60)
print("Mini Genie")
print("Type 'exit' to quit")
print("=" * 60)

# =========================
# CHAT LOOP
# =========================

while True:

    question = input("\nWhat is the Question: ").strip()

    if question.lower() in ["exit", "quit", "bye"]:
        break

    prompt = f"""
You are an expert SQL Server developer.

Database Schema:

{schema_text}

Rules:
1. Return ONLY SQL.
2. No explanation.
3. No markdown.
4. No ```sql blocks.
5. Only SELECT statements.
6. Use SQL Server syntax.
7. Always use table {full_table_name}.
8. Use TOP instead of LIMIT.

Question:
{question}
"""

    try:

        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama3",
                "prompt": prompt,
                "stream": False
            },
            timeout=120
        )

        response.raise_for_status()

        sql_query = response.json()["response"].strip()

        sql_query = sql_query.replace("```sql", "")
        sql_query = sql_query.replace("```", "")
        sql_query = sql_query.strip()

        print("\nGenerated SQL:")
        print("-" * 60)
        print(sql_query)
        print("-" * 60)

        if not sql_query.upper().startswith("SELECT"):
            print("❌ Only SELECT statements are allowed")
            continue

        df = pd.read_sql(sql_query, conn)

        print(f"\n✅ Rows Returned: {len(df)}")

        if len(df) > 0:
            print(df.head(20))
        else:
            print("No records found")

    except Exception as e:
        print(f"\n❌ Error: {e}")

conn.close()