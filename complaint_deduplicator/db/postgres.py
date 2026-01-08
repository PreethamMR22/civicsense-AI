import os
import psycopg2
from psycopg2.extras import RealDictCursor

class PostgresDB:
    def __init__(self):
        self.conn = psycopg2.connect(
            os.getenv("DATABASE_URL"),
            sslmode="require"
        )
        self.conn.autocommit = True

    def get_citizen_by_email(self, email):
        with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                "SELECT * FROM citizens WHERE email = %s",
                (email,)
            )
            return cur.fetchone()

    def create_citizen(self, name, email, contact, ward_no, address):
        with self.conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO citizens (name, email, contact, ward_no, address)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING citizen_id
                """,
                (name, email, contact, ward_no, address)
            )
            return cur.fetchone()[0]

    def create_complaint(self, citizen_id, description, latitude, longitude, address, source):
        with self.conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO complaints 
                (citizen_id, description, latitude, longitude, address, status, source, created_at)
                VALUES (%s, %s, %s, %s, %s, 'pending', %s, NOW())
                RETURNING complaint_id
                """,
                (citizen_id, description, latitude, longitude, address, source)
            )
            return cur.fetchone()[0]