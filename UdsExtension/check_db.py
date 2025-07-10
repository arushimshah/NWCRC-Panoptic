import sqlite3

# Connect to the database
conn = sqlite3.connect('instance/temp_storage.db')
cursor = conn.cursor()

# Get a list of tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()

print("Tables in the database:")
for table in tables:
    print(f"- {table[0]}")

# Close the connection
conn.close()
