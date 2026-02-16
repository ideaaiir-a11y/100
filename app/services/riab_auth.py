from cryptography.hazmat.primitives.asymmetric import ed25519
import base64
import os

class RIABAuth:
    """
    Resilient Integrated Authentication Bridge (RIAB) Auth Service.
    Handles Ed25519 token generation and verification.
    """
    def __init__(self):
        # Generate a sample private key for demonstration
        self.private_key = ed25519.Ed25519PrivateKey.generate()
        self.public_key = self.private_key.public_key()

    def generate_token(self, user_id: str) -> str:
        """
        Generates a signed one-time token for a user.
        """
        nonce = os.urandom(16)
        payload = f"{user_id}:{nonce.hex()}".encode()
        signature = self.private_key.sign(payload)

        token = base64.urlsafe_b64encode(payload + signature).decode()
        return token

    def verify_token(self, token: str) -> bool:
        """
        Verifies a RIAB token.
        """
        try:
            decoded = base64.urlsafe_b64decode(token)
            payload = decoded[:-64]
            signature = decoded[-64:]

            self.public_key.verify(signature, payload)
            return True
        except Exception:
            return False

riab_auth = RIABAuth()
