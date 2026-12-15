"""SP 800-90A alternatives used as throughput baselines: HMAC-DRBG and CTR-DRBG.

These have no algebraic trapdoor structure; they are included only to compare
generation cost against Dual_EC and to motivate the recommendation.
"""
from __future__ import annotations
import hmac
import hashlib
from Crypto.Cipher import AES


class HmacDRBG:
    def __init__(self, seed: bytes, nonce: bytes = b""):
        self.K = b"\x00" * 32
        self.V = b"\x01" * 32
        self._update(seed + nonce)

    def _hmac(self, key, data):
        return hmac.new(key, data, hashlib.sha256).digest()

    def _update(self, data: bytes = b""):
        self.K = self._hmac(self.K, self.V + b"\x00" + data)
        self.V = self._hmac(self.K, self.V)
        if data:
            self.K = self._hmac(self.K, self.V + b"\x01" + data)
            self.V = self._hmac(self.K, self.V)

    def generate(self, nbytes: int) -> bytes:
        out = b""
        while len(out) < nbytes:
            self.V = self._hmac(self.K, self.V)
            out += self.V
        self._update()
        return out[:nbytes]


class CtrDRBG:
    """AES-256 CTR_DRBG (simplified, no derivation function)."""
    def __init__(self, seed: bytes):
        material = (seed + b"\x00" * 48)[:48]
        self.key = material[:32]
        self.V = int.from_bytes(material[32:48], "big")

    def _block(self) -> bytes:
        self.V = (self.V + 1) % (1 << 128)
        c = AES.new(self.key, AES.MODE_ECB)
        return c.encrypt(self.V.to_bytes(16, "big"))

    def generate(self, nbytes: int) -> bytes:
        out = b""
        while len(out) < nbytes:
            out += self._block()
        self.key = AES.new(self.key, AES.MODE_ECB).encrypt(b"\x00" * 16) + self.key[16:]
        return out[:nbytes]
