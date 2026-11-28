
import mysql.connector

def get_db_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="YOUR_MYSQL_PASSWORD",
        database="adaptive_learning"
    )

    return connection


if __name__ == "__main__":
    try:
        conn = get_db_connection()
        print("MySQL Database Connected Successfully!")

        cursor = conn.cursor()
        cursor.execute("SHOW TABLES")

        for table in cursor.fetchall():
            print(table[0])

        cursor.close()
        conn.close()

    except mysql.connector.Error as error:
        print("Database connection failed:", error)
