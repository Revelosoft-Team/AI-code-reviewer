
import asyncio
from sqlalchemy import text
from database.database import engine


async def migrate():
    async with engine.begin() as connection:

        result = await connection.run_sync(
            lambda conn: conn.exec_driver_sql(
                "PRAGMA table_info(review_findings)"
            ).fetchall()
        )

        columns = [column[1] for column in result]

        if "owasp_category" not in columns:
            await connection.execute(
                text(
                    "ALTER TABLE review_findings "
                    "ADD COLUMN owasp_category VARCHAR"
                )
            )
            print("Added owasp_category column")

        if "owasp_description" not in columns:
            await connection.execute(
                text(
                    "ALTER TABLE review_findings "
                    "ADD COLUMN owasp_description TEXT"
                )
            )
            print("Added owasp_description column")

        print("OWASP database migration successful")


if __name__ == "__main__":
    asyncio.run(migrate())
