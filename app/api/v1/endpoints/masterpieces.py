from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.models import Masterpiece, Interaction
from app.schemas.schemas import MasterpieceCreate, MasterpieceOut
import hashlib

router = APIRouter()

@router.post("/", response_model=MasterpieceOut)
async def create_masterpiece(
    data: MasterpieceCreate,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Interaction).where(Interaction.id == data.interaction_id))
    interaction = result.scalar_one_or_none()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")

    masterpiece = Masterpiece(
        user_id=interaction.user_id,
        interaction_id=interaction.id,
        title=data.title,
        description=data.description,
        content_type=interaction.output_type,
        content_hash=hashlib.sha256(interaction.output_text.encode()).hexdigest(),
        value=interaction.net_value or 0.0
    )

    db.add(masterpiece)
    await db.commit()
    await db.refresh(masterpiece)
    return masterpiece
