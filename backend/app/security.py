"""Password hashing memakai bcrypt langsung (menghindari masalah kompatibilitas passlib)."""
import bcrypt


def _b(password: str) -> bytes:
    return password.encode("utf-8")[:72]  # batas bcrypt


def hash_password(password: str) -> str:
    return bcrypt.hashpw(_b(password), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(_b(password), hashed.encode("utf-8"))
    except ValueError:
        return False