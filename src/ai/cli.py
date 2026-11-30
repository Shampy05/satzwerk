"""Scheduled maintenance commands for stored Drafts."""

import argparse
import asyncio

from src.ai.drafts import DraftService
from src.config import settings
from src.database import AsyncSessionLocal, engine


async def purge_drafts(retention_days: int) -> None:
    async with AsyncSessionLocal() as db:
        purged = await DraftService.purge_expired(db, retention_days)
    print(
        f"Deleted {purged.drafts} draft(s) and {purged.writing_tasks} unanswered "
        f"writing task(s) older than {retention_days} days."
    )


async def run(command: str, retention_days: int) -> None:
    try:
        if command == "purge-drafts":
            await purge_drafts(retention_days)
    finally:
        await engine.dispose()


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m src.ai.cli")
    commands = parser.add_subparsers(dest="command", required=True)
    purge = commands.add_parser(
        "purge-drafts",
        help=(
            "Delete Drafts whose last Submission is older than the retention "
            "period, and Writing Tasks past it that no remaining Draft answers"
        ),
    )
    purge.add_argument(
        "--retention-days", type=int, default=settings.DRAFT_RETENTION_DAYS
    )
    args = parser.parse_args()
    asyncio.run(run(args.command, args.retention_days))


if __name__ == "__main__":
    main()
