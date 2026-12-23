"""Precise SOL <-> lamport conversion and rent-exempt estimates.

1 SOL = 1,000,000,000 lamports. Conversions use ``Decimal`` so values
like 0.1 SOL never pick up binary floating-point error, and inputs
with more than 9 decimal places are rejected instead of rounded.

Rent-exempt minimum (Solana's classic formula):
    (account_data_len + 128 bytes overhead)
    * 3,480 lamports per byte-year
    * 2 years
This matches ``getMinimumBalanceForRentExemption`` for the standard
rent parameters; if the cluster's rent parameters ever change, the
on-chain RPC answer wins over this estimate.
"""

import argparse
import sys
from decimal import Decimal, InvalidOperation

LAMPORTS_PER_SOL = 1_000_000_000
LAMPORTS_PER_BYTE_YEAR = 3_480
RENT_EXEMPTION_YEARS = 2
ACCOUNT_STORAGE_OVERHEAD_BYTES = 128


def sol_to_lamports(sol: str | Decimal | int) -> int:
    """Convert a SOL amount to lamports, exactly.

    Accepts str/Decimal/int. Floats are rejected on purpose: a float
    like 0.29 is already not exactly 0.29 before it reaches us.
    """
    if isinstance(sol, float):
        raise ValueError("pass SOL as str or Decimal, not float (precision)")
    try:
        amount = Decimal(sol)
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError(f"invalid SOL amount: {sol!r}") from None
    if not amount.is_finite():
        raise ValueError(f"invalid SOL amount: {sol!r}")
    if amount < 0:
        raise ValueError("SOL amount cannot be negative")
    lamports = amount * LAMPORTS_PER_SOL
    if lamports != lamports.to_integral_value():
        raise ValueError(
            f"{sol} SOL has more than 9 decimal places; "
            "the smallest unit is 1 lamport (0.000000001 SOL)"
        )
    return int(lamports)


def lamports_to_sol(lamports: int) -> Decimal:
    """Convert lamports to an exact Decimal SOL amount."""
    if isinstance(lamports, bool) or not isinstance(lamports, int):
        raise ValueError(f"lamports must be an int, got {lamports!r}")
    if lamports < 0:
        raise ValueError("lamports cannot be negative")
    return (Decimal(lamports) / LAMPORTS_PER_SOL).normalize()


def format_sol(lamports: int) -> str:
    """Human-readable SOL string without exponent notation."""
    return format(lamports_to_sol(lamports), "f")


def rent_exempt_lamports(data_len: int) -> int:
    """Minimum lamports for an account of ``data_len`` bytes to be
    rent-exempt under the classic rent parameters."""
    if isinstance(data_len, bool) or not isinstance(data_len, int):
        raise ValueError(f"data_len must be an int, got {data_len!r}")
    if data_len < 0:
        raise ValueError("data_len cannot be negative")
    return (
        (data_len + ACCOUNT_STORAGE_OVERHEAD_BYTES)
        * LAMPORTS_PER_BYTE_YEAR
        * RENT_EXEMPTION_YEARS
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Convert SOL/lamports and estimate rent-exempt minimums."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("sol-to-lamport", help="SOL amount -> lamports")
    p.add_argument("sol", help='e.g. "1.5"')

    p = sub.add_parser("lamport-to-sol", help="lamports -> SOL")
    p.add_argument("lamports", type=int)

    p = sub.add_parser("rent", help="rent-exempt minimum for an account size")
    p.add_argument("data_len", type=int, help="account data length in bytes")

    args = parser.parse_args(argv)
    try:
        if args.command == "sol-to-lamport":
            print(f"{args.sol} SOL = {sol_to_lamports(args.sol):,} lamports")
        elif args.command == "lamport-to-sol":
            print(f"{args.lamports:,} lamports = {format_sol(args.lamports)} SOL")
        elif args.command == "rent":
            lamports = rent_exempt_lamports(args.data_len)
            print(
                f"rent-exempt minimum for {args.data_len} bytes: "
                f"{lamports:,} lamports ({format_sol(lamports)} SOL)"
            )
        return 0
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
