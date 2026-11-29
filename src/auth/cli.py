"""Trusted administrative commands for account bootstrap."""

import argparse
import asyncio

from sqlalchemy import func, select

from src.auth.models import User
from src.database import AsyncSessionLocal, engine


async def bootstrap_admin(email: str) -> None:
    async with AsyncSessionLocal() as db:
        admin_count = await db.scalar(
            select(func.count()).select_from(User).where(User.role == "admin")
        )
        if admin_count:
            raise SystemExit(
                "An administrator already exists; bootstrap is first-admin only."
            )

        user = await db.scalar(select(User).where(User.email == email.lower()))
        if user is None:
            raise SystemExit(f"No account found for {email!r}; register the account first.")
        if not user.is_verified:
            raise SystemExit(
                "The account must be verified before it can become an administrator."
            )

        user.role = "admin"
        await db.commit()
        print(f"Bootstrapped {user.email} as the first administrator.")


async def run(command: str, email: str) -> None:
    try:
        if command == "bootstrap-admin":
            await bootstrap_admin(email)
    finally:
        await engine.dispose()


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m src.auth.cli")
    commands = parser.add_subparsers(dest="command", required=True)
    bootstrap = commands.add_parser("bootstrap-admin", help="Promote the first verified user")
    bootstrap.add_argument("email")
    args = parser.parse_args()
    asyncio.run(run(args.command, args.email))


if __name__ == "__main__":
    main()
