"""
MySQL database helper functions for the Street Light Fault Reporting System.

Beginner-friendly approach:
- Uses mysql-connector-python
- Stores passwords as SHA256 hashes (still not "secure" for real apps)
- Provides simple CRUD functions used by the Tkinter GUI
"""

from __future__ import annotations

import hashlib
import os
from typing import Any, Dict, List, Optional, Tuple

import mysql.connector


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _db_config() -> Dict[str, Any]:
    """
    Reads DB config from environment variables (preferred) and falls back to defaults.

    Set these in PowerShell before running:
      $env:DB_HOST="localhost"
      $env:DB_USER="root"
      $env:DB_PASSWORD="sudha"
      $env:DB_NAME="streetlight_db"
      $env:DB_PORT="3306"
    """
    return {
        "host": os.environ.get("DB_HOST", "localhost"),
        "user": os.environ.get("DB_USER", "root"),
        "password": "sudha",  # ← your actual MySQL password
        "database": os.environ.get("DB_NAME", "streetlight_db"),
        "port": int(os.environ.get("DB_PORT", "3306")),
    }


def get_connection(with_db: bool = True):
    cfg = _db_config()
    if not with_db:
        cfg = {k: v for k, v in cfg.items() if k != "database"}
    return mysql.connector.connect(**cfg)


def create_db_and_tables() -> None:
    """
    Creates database and tables if they do not exist.
    """
    cfg = _db_config()
    db_name = cfg["database"]

    # 1) Create database (connect without db first)
    conn = get_connection(with_db=False)
    try:
        cur = conn.cursor()
        cur.execute(f"CREATE DATABASE IF NOT EXISTS {db_name} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
        conn.commit()
    finally:
        conn.close()

    # 2) Create tables (connect with db)
    conn = get_connection(with_db=True)
    try:
        cur = conn.cursor()

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
              id INT AUTO_INCREMENT PRIMARY KEY,
              name VARCHAR(100) NOT NULL,
              email VARCHAR(120) NOT NULL UNIQUE,
              password VARCHAR(255) NOT NULL
            ) ENGINE=InnoDB;
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS admins (
              id INT AUTO_INCREMENT PRIMARY KEY,
              name VARCHAR(100) NOT NULL,
              email VARCHAR(120) NOT NULL UNIQUE,
              password VARCHAR(255) NOT NULL
            ) ENGINE=InnoDB;
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS complaints (
              id INT AUTO_INCREMENT PRIMARY KEY,
              user_id INT NOT NULL,
              issue_type VARCHAR(100) NOT NULL,
              location VARCHAR(255) NOT NULL,
              description TEXT NOT NULL,
              status VARCHAR(20) NOT NULL DEFAULT 'Pending',
              created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
              CONSTRAINT fk_complaints_user
                FOREIGN KEY (user_id) REFERENCES users(id)
                ON DELETE CASCADE,
              INDEX idx_complaints_user_id (user_id),
              INDEX idx_complaints_status (status),
              INDEX idx_complaints_location (location)
            ) ENGINE=InnoDB;
            """
        )

        # Useful indexes for analytics / lookups
        # (Indexes created within the CREATE TABLE statement above)


        conn.commit()
    finally:
        conn.close()


def _seed_if_empty() -> None:
    conn = get_connection(with_db=True)
    try:
        cur = conn.cursor(dictionary=True)

        cur.execute("SELECT COUNT(*) AS c FROM users;")
        users_count = int(cur.fetchone()["c"])

        cur.execute("SELECT COUNT(*) AS c FROM admins;")
        admins_count = int(cur.fetchone()["c"])

        # Seed demo user/admin if tables are empty
        if users_count == 0:
            cur.execute(
                """
                INSERT INTO users (name, email, password)
                VALUES (%s, %s, %s)
                """,
                ("Demo User", "demo.user@example.com", _sha256("demo123")),
            )

        if admins_count == 0:
            cur.execute(
                """
                INSERT INTO admins (name, email, password)
                VALUES (%s, %s, %s)
                """,
                ("Demo Admin", "admin@example.com", _sha256("admin123")),
            )

        conn.commit()

        # Seed complaints if none exist
        cur.execute("SELECT COUNT(*) AS c FROM complaints;")
        complaints_count = int(cur.fetchone()["c"])
        if complaints_count == 0:
            cur.execute("SELECT id FROM users WHERE email=%s;", ("demo.user@example.com",))
            user_id = cur.fetchone()["id"]

            sample = [
                (user_id, "Not working", "Main Street (Near Park)", "Light is completely off."),
                (user_id, "Flickering", "Main Street (Opposite School)", "Flickering intermittently at night."),
                (user_id, "Damaged", "Station Road", "Pole appears damaged after an accident."),
            ]
            for user_id_i, issue_type, location, description in sample:
                cur.execute(
                    """
                    INSERT INTO complaints (user_id, issue_type, location, description, status)
                    VALUES (%s, %s, %s, %s, 'Pending')
                    """,
                    (user_id_i, issue_type, location, description),
                )

            conn.commit()
    finally:
        conn.close()


def ensure_seed_data() -> None:
    """
    Creates tables (if needed) and seeds dummy data if empty.
    """
    create_db_and_tables()
    _seed_if_empty()


def register_user(name: str, email: str, password: str) -> int:
    conn = get_connection(with_db=True)
    try:
        cur = conn.cursor()
        hashed = _sha256(password)
        cur.execute(
            "INSERT INTO users (name, email, password) VALUES (%s, %s, %s);",
            (name, email, hashed),
        )
        conn.commit()
        return int(cur.lastrowid)
    finally:
        conn.close()


def register_admin(name: str, email: str, password: str) -> int:
    conn = get_connection(with_db=True)
    try:
        cur = conn.cursor()
        hashed = _sha256(password)
        cur.execute(
            "INSERT INTO admins (name, email, password) VALUES (%s, %s, %s);",
            (name, email, hashed),
        )
        conn.commit()
        return int(cur.lastrowid)
    finally:
        conn.close()


def login_user(email: str, password: str) -> Optional[Dict[str, Any]]:
    conn = get_connection(with_db=True)
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT id, name, email, password FROM users WHERE email=%s;", (email,))
        row = cur.fetchone()
        if not row:
            return None
        if row["password"] != _sha256(password):
            return None
        return {"id": row["id"], "name": row["name"], "email": row["email"], "role": "user"}
    finally:
        conn.close()


def login_admin(email: str, password: str) -> Optional[Dict[str, Any]]:
    conn = get_connection(with_db=True)
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT id, name, email, password FROM admins WHERE email=%s;", (email,))
        row = cur.fetchone()
        if not row:
            return None
        if row["password"] != _sha256(password):
            return None
        return {"id": row["id"], "name": row["name"], "email": row["email"], "role": "admin"}
    finally:
        conn.close()


def add_complaint(user_id: int, issue_type: str, location: str, description: str) -> int:
    conn = get_connection(with_db=True)
    try:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO complaints (user_id, issue_type, location, description, status)
            VALUES (%s, %s, %s, %s, 'Pending');
            """,
            (user_id, issue_type, location, description),
        )
        conn.commit()
        return int(cur.lastrowid)
    finally:
        conn.close()


def get_user_complaints(user_id: int) -> List[Dict[str, Any]]:
    conn = get_connection(with_db=True)
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT id, issue_type, location, description, status, created_at
            FROM complaints
            WHERE user_id=%s
            ORDER BY created_at DESC;
            """,
            (user_id,),
        )
        return list(cur.fetchall())
    finally:
        conn.close()


def get_all_complaints() -> List[Dict[str, Any]]:
    conn = get_connection(with_db=True)
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT
              c.id,
              c.user_id,
              u.name AS user_name,
              c.issue_type,
              c.location,
              c.description,
              c.status,
              c.created_at
            FROM complaints c
            JOIN users u ON c.user_id = u.id
            ORDER BY c.created_at DESC;
            """
        )
        return list(cur.fetchall())
    finally:
        conn.close()


def update_complaint_status(complaint_id: int, new_status: str) -> None:
    conn = get_connection(with_db=True)
    try:
        cur = conn.cursor()
        cur.execute(
            """
            UPDATE complaints
            SET status=%s
            WHERE id=%s;
            """,
            (new_status, complaint_id),
        )
        conn.commit()
    finally:
        conn.close()


def get_status_distribution() -> Dict[str, int]:
    conn = get_connection(with_db=True)
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT status, COUNT(*) AS c FROM complaints GROUP BY status;")
        rows = cur.fetchall()
        out: Dict[str, int] = {}
        for r in rows:
            out[str(r["status"])] = int(r["c"])
        return out
    finally:
        conn.close()


def get_complaints_per_location(limit: int = 20) -> List[Tuple[str, int]]:
    conn = get_connection(with_db=True)
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT location, COUNT(*) AS c
            FROM complaints
            GROUP BY location
            ORDER BY c DESC
            LIMIT %s;
            """,
            (limit,),
        )
        rows = cur.fetchall()
        return [(str(r["location"]), int(r["c"])) for r in rows]
    finally:
        conn.close()

