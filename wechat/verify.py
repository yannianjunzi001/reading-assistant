import hashlib
from config import Config


def verify_signature(signature: str, timestamp: str, nonce: str) -> bool:
    params = sorted([Config.WECHAT_TOKEN, timestamp, nonce])
    hash_str = "".join(params).encode("utf-8")
    return hashlib.sha1(hash_str).hexdigest() == signature
