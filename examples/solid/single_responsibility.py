import logging
import re
import sqlite3
import smtplib
import uuid
from email.mime.text import MIMEText


class UserService:
    def __init__(self, db_path="users.db"):
        self.db_path = db_path
        self.logger = logging.getLogger("user_service")

    def register_user(self, email: str, password: str):
        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            raise ValueError("Invalid email format")
        if len(password) < 6:
            raise ValueError("Password too short")

        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO users (email, password) VALUES (?, ?)",
            (email, password),
        )
        conn.commit()
        user_id = cur.lastrowid
        conn.close()

        token = str(uuid.uuid4())

        msg = MIMEText(f"Welcome! Your activation token: {token}")
        msg["Subject"] = "Activate your account"
        msg["From"] = "noreply@example.com"
        msg["To"] = email

        with smtplib.SMTP("localhost") as smtp:
            smtp.send_message(msg)

        # 5. Логирование
        self.logger.info(f"New user registered: {email}, id={user_id}")

        return {"id": user_id, "email": email, "token": token}
