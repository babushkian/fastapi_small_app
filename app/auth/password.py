from pwdlib import PasswordHash

psassword_hash = PasswordHash.recommended()

def hash_password(password: str) -> str:
    return psassword_hash.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return psassword_hash.verify(plain_password, hashed_password)