"""Trusted administrative commands: the first admin, and Invites without one."""

import argparse
import asyncio

from sqlalchemy import func, select

from src.auth.models import User
from src.auth.service import create_invite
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
            raise SystemExit(
                f"No account found for {email!r}; register the account first."
            )
        if not user.is_verified:
            raise SystemExit(
                "The account must be verified before it can become an administrator."
            )

        user.role = "admin"
        await db.commit()
        print(f"Bootstrapped {user.email} as the first administrator.")


async def invite(email: str, expires_in_days: int) -> None:
    # Registration needs an Invite, and before the first admin exists only
    # this shell can make one.
    async with AsyncSessionLocal() as db:
        stored, _, link = await create_invite(
            db, email, created_by=None, expires_in_days=expires_in_days
        )
    print(
        f"Invite for {stored.email}, valid until {stored.expires_at:%Y-%m-%d %H:%M} UTC."
    )
    print("Send this sign-up link; it is shown only once:")
    print(link)


async def run(args: argparse.Namespace) -> None:
    try:
        if args.command == "bootstrap-admin":
            await bootstrap_admin(args.email)
        elif args.command == "create-invite":
            await invite(args.email, args.days)
    finally:
        await engine.dispose()


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m src.auth.cli")
    commands = parser.add_subparsers(dest="command", required=True)
    bootstrap = commands.add_parser(
        "bootstrap-admin", help="Promote the first verified user"
    )
    bootstrap.add_argument("email")
    create = commands.add_parser(
        "create-invite", help="Print a sign-up link for one email address"
    )
    create.add_argument("email")
    create.add_argument(
        "--days", type=int, default=7, choices=range(1, 31), metavar="1-30"
    )
    asyncio.run(run(parser.parse_args()))


if __name__ == "__main__":
    main()
