"""NIST P-256 (secp256r1) instantiation."""
from .ec import Curve, Point

P = 0xffffffff00000001000000000000000000000000ffffffffffffffffffffffff
A = 0xffffffff00000001000000000000000000000000fffffffffffffffffffffffc
B = 0x5ac635d8aa3a93e7b3ebbd55769886bc651d06b0cc53b0f63bce3c3e27d2604b
N = 0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551
GX = 0x6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296
GY = 0x4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5

CURVE = Curve(p=P, a=A, b=B, n=N)
G = Point(CURVE, GX, GY)

FIELD_BITS = 256
# Dual_EC_DRBG for P-256 outputs (FIELD_BITS - 16) low bits per block.
DEFAULT_TRUNC = 16
