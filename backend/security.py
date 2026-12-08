
from pwdlib import PasswordHash


# Create the recommended password hashing algorithm
password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """
    Convert a plain password into a secure hash.
    """
    return password_hasher.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:
    """
    Check whether the entered password matches the stored hash.
    """
    return password_hasher.verify(
        plain_password,
        hashed_password
    )
