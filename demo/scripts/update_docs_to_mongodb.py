"""
Replaces all PostgreSQL / SQLAlchemy references in docs/ with MongoDB / Motor.
"""
import os
import re

DOC_FILES = [
    "docs/architecture.md",
    "docs/AURO_Revised_DSA_Engine.md",
    "docs/COMPLETE_SPECIFICATION.md",
    "docs/ADDITIONAL_DETAILS.md",
    "docs/database_schema.md",
]

def update_docs():
    for rel_path in DOC_FILES:
        if not os.path.exists(rel_path):
            print(f"File not found: {rel_path}")
            continue

        with open(rel_path, "r", encoding="utf-8") as f:
            content = f.read()

        original = content

        # Specific file adjustments:
        if "ADDITIONAL_DETAILS.md" in rel_path:
            content = re.sub(
                r"PostgreSQL only\s*\(no MongoDB,\s*no SQLite\)",
                "MongoDB only (with Motor async driver, no PostgreSQL)",
                content,
                flags=re.IGNORECASE
            )

        # General replacements
        replacements = [
            ("PostgreSQL 16+", "MongoDB 7.0+"),
            ("PostgreSQL 15+", "MongoDB 7.0+"),
            ("PostgreSQL 14+", "MongoDB 7.0+"),
            ("PostgreSQL", "MongoDB"),
            ("postgresql", "mongodb"),
            ("Postgres", "MongoDB"),
            ("postgres", "mongodb"),
            ("SQLAlchemy 2.0 (asyncio with asyncpg)", "Motor 3.7+ (AsyncIOMotorClient with PyMongo)"),
            ("SQLAlchemy 2.0", "Motor 3.7+"),
            ("SQLAlchemy", "Motor/PyMongo"),
            ("sqlalchemy", "motor"),
            ("asyncpg", "motor"),
            ("psycopg2", "pymongo"),
            ("Alembic migrations", "MongoDB dynamic collection indexes"),
            ("Alembic", "MongoDB Index Manager"),
            ("alembic", "mongodb indexes"),
            ("AsyncSession", "AsyncIOMotorDatabase"),
            ("DATABASE_URL=postgresql+asyncpg://", "MONGODB_URL=mongodb://"),
            ("DATABASE_URL = postgresql://", "MONGODB_URL = mongodb://"),
        ]

        for old, new in replacements:
            content = content.replace(old, new)

        if content != original:
            with open(rel_path, "w", encoding="utf-8") as f:
                f.write(content)
            print(f"Updated: {rel_path}")
        else:
            print(f"No changes needed: {rel_path}")

if __name__ == "__main__":
    update_docs()
