"""Create local credentials once. Never overwrite an existing .env."""
from secrets import token_hex

with open(".env", "x", encoding="ascii") as out:
    for role in ("ENGINE", "AE", "FDE"):
        print(f"{role}_TOKEN={token_hex(24)}", file=out)
