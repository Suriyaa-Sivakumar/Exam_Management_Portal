from database import initialize_database, get_db_connection


# Initialize the database
initialize_database()

print("Database initialized successfully!")

# Connect to the database
connection = get_db_connection()

# Get all table names
tables = connection.execute(
    "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
).fetchall()

print("\nDatabase tables:")

for table in tables:
    print(table["name"])

connection.close()