
import asyncio

from sqlalchemy import text

from database.database import engine, Base
from database import models  # Register all SQLAlchemy models


async def migrate():
    async with engine.begin() as connection:

        # Preserve existing review_findings migration.
        result = await connection.run_sync(
            lambda conn: conn.exec_driver_sql(
                "PRAGMA table_info(review_findings)"
            ).fetchall()
        )

        columns = [column[1] for column in result]

        if "status" not in columns:
            await connection.execute(
                text(
                    "ALTER TABLE review_findings "
                    "ADD COLUMN status VARCHAR NOT NULL DEFAULT 'open'"
                )
            )
            print("Added status column")

        if "resolved_at" not in columns:
            await connection.execute(
                text(
                    "ALTER TABLE review_findings "
                    "ADD COLUMN resolved_at DATETIME"
                )
            )
            print("Added resolved_at column")

        # Create missing tables without recreating existing tables.
        await connection.run_sync(
            Base.metadata.create_all
        )

        print("Finding verification table migration successful")


if __name__ == "__main__":
    asyncio.run(migrate())
