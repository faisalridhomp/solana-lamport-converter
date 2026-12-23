# solana-lamport-converter

Precise SOL <-> lamport conversion and rent-exempt minimum
estimates. Pure Python, standard library only.

1 SOL = 1,000,000,000 lamports. Conversions use `Decimal`, so
`0.29` SOL is exactly 290,000,000 lamports — no binary
floating-point surprises. Float inputs are rejected by the library
API on purpose, and amounts with more than 9 decimal places are
rejected instead of silently rounded.

Rent-exempt minimum uses Solana's classic formula:

```
(data_len + 128 byte overhead) * 3,480 lamports/byte-year * 2 years
```

## Usage

```bash
python3 solana_converter.py sol-to-lamport 1.5
python3 solana_converter.py lamport-to-sol 2039280
python3 solana_converter.py rent 165
python3 solana_converter.py rent 0
```

Actual output:

```
1.5 SOL = 1,500,000,000 lamports
2,039,280 lamports = 0.00203928 SOL
rent-exempt minimum for 165 bytes: 2,039,280 lamports (0.00203928 SOL)
rent-exempt minimum for 0 bytes: 890,880 lamports (0.00089088 SOL)
```

(165 bytes is an SPL token account; 0 bytes is a plain wallet. Both
match the well-known `getMinimumBalanceForRentExemption` values.)

As a library:

```python
from solana_converter import sol_to_lamports, lamports_to_sol, rent_exempt_lamports

sol_to_lamports("0.29")        # 290000000
lamports_to_sol(890_880)       # Decimal('0.00089088')
rent_exempt_lamports(165)      # 2039280
```

## Tests

```bash
python3 -m unittest -v
```

10 tests: exact conversions, sub-lamport rejection, float
rejection, round-trips, and the known rent-exempt values
(890,880 lamports for 0 bytes; 2,039,280 for 165 bytes).

## Limitations

- The rent figure is an estimate from the classic parameters
  (3,480 lamports/byte-year, 2-year exemption, 128-byte overhead).
  If cluster rent parameters change, the RPC's
  `getMinimumBalanceForRentExemption` answer wins.
- No RPC calls at all — this is offline arithmetic, by design.
