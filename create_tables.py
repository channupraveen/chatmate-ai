"""
Run this script to create all database tables directly.
Usage: python create_tables.py
"""
from app.database import database_backend, init_database
from app.models import User, Conversation, Reminder, UserMemory

print("Creating all database tables...")
init_database()
print("All tables created successfully.")
print(f"Database backend: {database_backend()}")
print("Tables: users, conversations, reminders, user_memory")
