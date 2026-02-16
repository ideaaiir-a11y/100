from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.models.models import Interaction, User
from app.schemas.schemas import InteractionCreate, InteractionOut
from app.api.v1.endpoints.auth import get_current_user
from app.services.classifier import classify_interaction
from app.services.valuation import calculate_value
import uuid

router = APIRouter()

@router.post("/", response_model=InteractionOut)
async def create_interaction(
    interaction_data: InteractionCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    level = await classify_interaction(interaction_data.input_text)
    # Placeholder for real AI response logic
    output_text = f"Simulated response to: {interaction_data.input_text[:20]}..."

    val = await calculate_value(interaction_data.input_text, output_text, level)

    interaction = Interaction(
        user_id=current_user.id,
        session_id=interaction_data.session_id,
        input_text=interaction_data.input_text,
        input_type=interaction_data.input_type,
        output_text=output_text,
        level=level,
        net_value=val["net_value"],
        ai_gain=val["ai_gain"],
        user_gain=val["user_gain"],
        compute_cost=val["compute_cost"]
    )

    db.add(interaction)
    await db.commit()
    await db.refresh(interaction)
    return interaction
