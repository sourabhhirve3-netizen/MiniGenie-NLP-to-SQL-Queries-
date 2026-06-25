import pyodbc
import pandas as pd

conn = pyodbc.connect(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=c3itepmdevopssrv.database.windows.net;"
    "DATABASE=PROD_c3itepmdevopsdb;"
    "UID=c3itadmin;"
    "PWD=KidP2p#=955;"
)

print("Connected Successfully")

query = """
SELECT TOP 5 *
FROM DIM.EmployeeOfficeDetails
"""

df = pd.read_sql(query, conn)

print(df)
print("\nColumns:")
print(df.columns.tolist())