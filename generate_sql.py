import pyodbc
import pandas as pd
import requests

# =========================
# SQL CONNECTION
# =========================

conn = pyodbc.connect(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=c3itepmdevopssrv.database.windows.net;"
    "DATABASE=PROD_c3itepmdevopsdb;"
    "UID=c3itadmin;"
    "PWD=KidP2p#=955;"
)

# =========================
# TABLE SCHEMA
# =========================

schema = """
Table: DIM.EmployeeOfficeDetails

Columns:
EmployeeID
EmployeeName
DateOfJoining
EmailAddress
IsActive
GenderValue
IsManagerAndAbove
IsTechnical
NatureOfDuties
ValueID
DateOfSeparation
ModifiedOn
CreatedOn
"""

print("=" * 60)
print("Mini Genie (Ollama + Azure SQL)")
print("Type 'exit' to quit")
print("=" * 60)

# =========================
# CHAT LOOP
# =========================

while True:

    question = input("\nAsk a question: ").strip()

    if question.lower() in ["exit", "quit", "bye"]:
        print("\nGoodbye!")
        break

    prompt = f"""
You are a SQL Server expert.

Database Schema:

{schema}

Rules:
1. Return ONLY SQL.
2. No explanation.
3. No markdown.
4. No ```sql blocks.
5. Only SELECT statements.
6. Use SQL Server syntax.
7. Table name is DIM.EmployeeOfficeDetails.

Question:
{question}
"""

    try:

        # =========================
        # OLLAMA CALL
        # =========================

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

        # Remove markdown if Llama returns it
        sql_query = sql_query.replace("```sql", "")
        sql_query = sql_query.replace("```", "")
        sql_query = sql_query.strip()

        print("\nGenerated SQL:")
        print("-" * 60)
        print(sql_query)
        print("-" * 60)

        # =========================
        # SAFETY CHECK
        # =========================

        first_word = sql_query.split()[0].upper()

        if first_word != "SELECT":
            print("\n❌ Unsafe SQL detected.")
            print("Only SELECT statements are allowed.")
            continue

        # =========================
        # EXECUTE SQL
        # =========================

        df = pd.read_sql(sql_query, conn)

        print(f"\n✅ Rows Returned: {len(df)}")

        if len(df) > 0:
            print("\nResults:")
            print(df.head(20))
        else:
            print("\nNo records found.")

    except Exception as e:
        print(f"\n❌ Error: {e}")

# =========================
# CLOSE CONNECTION
# =========================

conn.close()