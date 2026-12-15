import os
import psycopg
from psycopg.rows import dict_row

DATABASE_URL = os.environ["DATABASE_URL"]

def connect():
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)

def init_db():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS licenses (
                id BIGSERIAL PRIMARY KEY,
                discord_user_id BIGINT UNIQUE NOT NULL,
                license_key TEXT UNIQUE NOT NULL,
                device_id TEXT,
                active BOOLEAN NOT NULL DEFAULT TRUE,
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                expires_at TIMESTAMPTZ
            )
        """)
        conn.execute("""
            CREATE INDEX IF NOT EXISTS licenses_key_idx
            ON licenses (license_key)
        """)

def get_license_by_user(user_id):
    with connect() as conn:
        return conn.execute(
            "SELECT * FROM licenses WHERE discord_user_id = %s",
            (user_id,)
        ).fetchone()

def get_license_by_key(key):
    with connect() as conn:
        return conn.execute(
            "SELECT * FROM licenses WHERE license_key = %s",
            (key,)
        ).fetchone()

def create_or_replace_license(user_id, key):
    with connect() as conn:
        conn.execute("""
            INSERT INTO licenses (discord_user_id, license_key, device_id, active, expires_at)
            VALUES (%s, %s, NULL, TRUE, NULL)
            ON CONFLICT (discord_user_id) DO UPDATE SET
                license_key = EXCLUDED.license_key,
                device_id = NULL,
                active = TRUE,
                created_at = NOW(),
                expires_at = NULL
        """, (user_id, key))

def reset_device(user_id):
    with connect() as conn:
        cur = conn.execute("""
            UPDATE licenses SET device_id = NULL
            WHERE discord_user_id = %s AND active = TRUE
        """, (user_id,))
        return cur.rowcount > 0

def revoke_key(key):
    with connect() as conn:
        cur = conn.execute(
            "UPDATE licenses SET active = FALSE WHERE license_key = %s",
            (key,)
        )
        return cur.rowcount > 0

def verify_and_bind(key, device_id):
    with connect() as conn:
        row = conn.execute("""
            SELECT * FROM licenses
            WHERE license_key = %s AND active = TRUE
              AND (expires_at IS NULL OR expires_at > NOW())
            FOR UPDATE
        """, (key,)).fetchone()

        if not row:
            return False, "Invalid, revoked, or expired key."

        if not row["device_id"]:
            conn.execute(
                "UPDATE licenses SET device_id = %s WHERE id = %s",
                (device_id, row["id"])
            )
            return True, "Key authorized and device bound."

        if row["device_id"] != device_id:
            return False, "This key is already bound to another device."

        return True, "Key authorized."
