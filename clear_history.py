import sqlite3

conn = sqlite3.connect("plagiarism.db")
cursor = conn.cursor()

cursor.execute("DELETE FROM results")

conn.commit()
conn.close()

print("All plagiarism history records deleted.")