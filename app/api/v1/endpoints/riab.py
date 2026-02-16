from fastapi import APIRouter, Depends, HTTPException
from app.services.riab_auth import riab_auth
from app.services.riab_resilience import riab_resilience
from app.services.riab_privacy import riab_privacy
from app.api.v1.endpoints.auth import get_current_user
from app.models.models import User
from pydantic import BaseModel

router = APIRouter()

class RIABTokenResponse(BaseModel):
    riab_token: str

class ResilienceStatus(BaseModel):
    status: str
    failure_probability: float
    recommended_bypass: str

@router.get("/token", response_model=RIABTokenResponse)
async def get_riab_token(current_user: User = Depends(get_current_user)):
    """
    Generates a resilient Ed25519 token for the authenticated user.
    """
    token = riab_auth.generate_token(str(current_user.id))
    return {"riab_token": token}

@router.get("/status", response_model=ResilienceStatus)
async def get_bridge_status(network_load: float = 0.5):
    """
    Checks the current resilience status of the bridge.
    """
    status = await riab_resilience.analyze_traffic(network_load)
    return status

@router.post("/verify-identity")
async def verify_identity(proof: str):
    """
    Verifies identity via ZK Proof.
    """
    is_valid = await riab_privacy.verify_zk_proof(proof)
    if not is_valid:
        raise HTTPException(status_code=400, detail="Invalid identity proof")
    return {"status": "verified"}
