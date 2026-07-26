import os
import time
import json
import psycopg2
from psycopg2.extras import RealDictCursor

DEFAULT_NEON_URL = "postgresql://neondb_owner:npg_OmFy50Dsnkwr@ep-young-meadow-azv44a5t-pooler.c-3.ap-southeast-1.aws.neon.tech/neondb?sslmode=require"

class DatabaseManager:
    def __init__(self):
        self.db_url = os.environ.get("NEON_DATABASE_URL", DEFAULT_NEON_URL)
        self.is_initialized = False

    def get_connection(self):
        return psycopg2.connect(self.db_url, cursor_factory=RealDictCursor)

    def init_db(self):
        """Creates table schema if not existing in Neon DB"""
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    # Users table
                    cur.execute("""
                        CREATE TABLE IF NOT EXISTS nova_users (
                            id SERIAL PRIMARY KEY,
                            session_token VARCHAR(255) UNIQUE NOT NULL,
                            user_name VARCHAR(100) DEFAULT 'Guest User',
                            ip_address VARCHAR(100),
                            user_agent TEXT,
                            first_seen TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
                            last_seen TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
                            total_queries INTEGER DEFAULT 0
                        );
                    """)
                    
                    # Activity logs table
                    cur.execute("""
                        CREATE TABLE IF NOT EXISTS nova_activity_logs (
                            id SERIAL PRIMARY KEY,
                            session_token VARCHAR(255) NOT NULL,
                            query TEXT,
                            persona VARCHAR(50) DEFAULT 'Jarvis',
                            emotion_detected VARCHAR(50) DEFAULT 'neutral',
                            response_summary TEXT,
                            created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
                        );
                    """)
                    conn.commit()
            self.is_initialized = True
            print("[Neon DB Manager]: PostgreSQL tables initialized successfully!")
            return True
        except Exception as e:
            print(f"[Neon DB Manager Init Warning]: {e}")
            return False

    def record_user_activity(self, session_token: str, ip_address: str = "127.0.0.1", user_agent: str = "Unknown Browser", user_name: str = "Parth", query: str = "", persona: str = "Jarvis", emotion: str = "neutral", response_summary: str = ""):
        """Upsert user profile and record activity log"""
        if not session_token:
            session_token = "default_guest_session"
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    # Upsert User
                    cur.execute("""
                        INSERT INTO nova_users (session_token, user_name, ip_address, user_agent, first_seen, last_seen, total_queries)
                        VALUES (%s, %s, %s, %s, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP, 1)
                        ON CONFLICT (session_token) DO UPDATE SET
                            user_name = COALESCE(NULLIF(EXCLUDED.user_name, 'Guest User'), nova_users.user_name),
                            ip_address = EXCLUDED.ip_address,
                            user_agent = EXCLUDED.user_agent,
                            last_seen = CURRENT_TIMESTAMP,
                            total_queries = nova_users.total_queries + 1;
                    """, (session_token, user_name, ip_address, user_agent))

                    # Insert Log if query is present
                    if query and query.strip():
                        cur.execute("""
                            INSERT INTO nova_activity_logs (session_token, query, persona, emotion_detected, response_summary)
                            VALUES (%s, %s, %s, %s, %s);
                        """, (session_token, query.strip(), persona, emotion, response_summary[:300] if response_summary else ""))

                    conn.commit()
            return True
        except Exception as e:
            print(f"[Neon DB Activity Log Error]: {e}")
            return False

    def get_user_analytics(self) -> dict:
        """Fetch total users, recent active users, and global query logs"""
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    # Total Unique Users
                    cur.execute("SELECT COUNT(*) as count FROM nova_users;")
                    total_users = cur.fetchone()["count"]

                    # Total Logged Queries
                    cur.execute("SELECT COUNT(*) as count FROM nova_activity_logs;")
                    total_logs = cur.fetchone()["count"]

                    # List Users
                    cur.execute("""
                        SELECT session_token, user_name, ip_address, user_agent, 
                               to_char(first_seen, 'YYYY-MM-DD HH24:MI:SS') as first_seen, 
                               to_char(last_seen, 'YYYY-MM-DD HH24:MI:SS') as last_seen, 
                               total_queries 
                        FROM nova_users 
                        ORDER BY last_seen DESC 
                        LIMIT 50;
                    """)
                    users_list = [dict(row) for row in cur.fetchall()]

                    # Recent Activity
                    cur.execute("""
                        SELECT l.session_token, u.user_name, l.query, l.persona, l.emotion_detected, 
                               to_char(l.created_at, 'YYYY-MM-DD HH24:MI:SS') as created_at 
                        FROM nova_activity_logs l 
                        LEFT JOIN nova_users u ON l.session_token = u.session_token 
                        ORDER BY l.created_at DESC 
                        LIMIT 30;
                    """)
                    activity_list = [dict(row) for row in cur.fetchall()]

                    return {
                        "status": "connected",
                        "database_provider": "Neon PostgreSQL (AWS ap-southeast-1)",
                        "total_unique_users": total_users,
                        "total_queries_executed": total_logs,
                        "users": users_list,
                        "recent_activity": activity_list
                    }
        except Exception as e:
            print(f"[Neon DB Analytics Fetch Error]: {e}")
            return {
                "status": "offline_fallback",
                "error": str(e),
                "total_unique_users": 1,
                "total_queries_executed": 0,
                "users": [],
                "recent_activity": []
            }

db_manager = DatabaseManager()
