"""Asset CRUD + state transitions."""

from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from orchestrator.db import get_session
from orchestrator.logger import get_logger
from orchestrator.metrics import (
    ASSETS_CREATED,
    TRANSITIONS,
    TRANSITIONS_INVALID,
    TRANSITIONS_NOOP,
)
from orchestrator.models.asset import (
    AssetCreate,
    AssetRead,
    AssetTransition,
    AssetTransitionRecord,
)
from orchestrator.security import require_api_key
from orchestrator.state_machine import AssetState, InvalidTransitionError, assert_transition

router = APIRouter(prefix="/v1/assets", tags=["assets"])
logger = get_logger(__name__)

_ASSET_COLUMNS = """
    id, slug, vertical, state, title, description, schema_version,
    cost_inr, cost_usd, created_at, updated_at
"""

_TRANSITION_COLUMNS = "id, asset_id, from_state, to_state, triggered_by, reason, created_at"


@router.post(
    "",
    response_model=AssetRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_api_key)],
)
async def create_asset(
    payload: AssetCreate,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> AssetRead:
    """Create a new asset in the IDEA state."""
    sql = text(
        f"""
        INSERT INTO assets (vertical, title, description, slug, state)
        VALUES (CAST(:vertical AS vertical_t), :title, :description, :slug, 'idea')
        RETURNING {_ASSET_COLUMNS}
        """
    )
    try:
        result = await session.execute(
            sql,
            {
                "vertical": payload.vertical.value,
                "title": payload.title,
                "description": payload.description,
                "slug": payload.slug,
            },
        )
    except IntegrityError as e:
        # Unique violation on slug — classify as 409, not an opaque 500.
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Asset with slug '{payload.slug}' already exists.",
        ) from e
    row = result.mappings().one()
    ASSETS_CREATED.labels(payload.vertical.value).inc()
    logger.info("asset.created", asset_id=str(row["id"]), vertical=payload.vertical.value)
    return AssetRead.model_validate(dict(row))


@router.get("/{asset_id}", response_model=AssetRead)
async def get_asset(
    asset_id: UUID,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> AssetRead:
    sql = text(f"SELECT {_ASSET_COLUMNS} FROM assets WHERE id = :asset_id")
    result = await session.execute(sql, {"asset_id": asset_id})
    row = result.mappings().one_or_none()
    if row is None:
        raise HTTPException(status_code=404, detail="Asset not found")
    return AssetRead.model_validate(dict(row))


@router.get("", response_model=list[AssetRead])
async def list_assets(
    session: Annotated[AsyncSession, Depends(get_session)],
    limit: int = 50,
    offset: int = 0,
) -> list[AssetRead]:
    if limit < 1 or limit > 200:
        raise HTTPException(status_code=400, detail="limit must be 1..200")
    sql = text(
        f"""
        SELECT {_ASSET_COLUMNS}
        FROM assets
        ORDER BY created_at DESC
        LIMIT :limit OFFSET :offset
        """
    )
    result = await session.execute(sql, {"limit": limit, "offset": offset})
    return [AssetRead.model_validate(dict(r)) for r in result.mappings()]


@router.post(
    "/{asset_id}/transitions",
    response_model=AssetTransitionRecord,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_api_key)],
)
async def transition_asset(
    asset_id: UUID,
    payload: AssetTransition,
    session: Annotated[AsyncSession, Depends(get_session)],
    response: Response,
) -> AssetTransitionRecord:
    """Advance an asset to the next state.

    Validates the transition against the state machine, updates the asset row,
    and writes an audit row to ``asset_state_transitions``.

    Idempotent: if the asset is already in ``target_state`` (e.g. an
    at-least-once queue redelivery), the most recent matching audit row is
    returned with HTTP 200 instead of raising a spurious 409.
    """
    # Lock + read current state.
    current = await session.execute(
        text("SELECT state FROM assets WHERE id = :id FOR UPDATE"),
        {"id": asset_id},
    )
    row = current.mappings().one_or_none()
    if row is None:
        raise HTTPException(status_code=404, detail="Asset not found")

    current_state = AssetState(row["state"])
    target_state = payload.target_state

    # Idempotent replay: already in the target state -> return the prior record.
    if current_state == target_state:
        prior = await session.execute(
            text(
                f"""
                SELECT {_TRANSITION_COLUMNS}
                FROM asset_state_transitions
                WHERE asset_id = :asset_id
                  AND to_state = CAST(:to_state AS asset_state_t)
                ORDER BY created_at DESC
                LIMIT 1
                """
            ),
            {"asset_id": asset_id, "to_state": target_state.value},
        )
        prior_row = prior.mappings().one_or_none()
        if prior_row is not None:
            TRANSITIONS_NOOP.labels(target_state.value).inc()
            logger.info(
                "asset.transition.noop",
                asset_id=str(asset_id),
                state=target_state.value,
            )
            response.status_code = status.HTTP_200_OK
            return AssetTransitionRecord.model_validate(dict(prior_row))
        # No prior audit row (asset was created directly in this state):
        # fall through so the state machine rejects the self-loop cleanly.

    try:
        assert_transition(current_state, target_state)
    except InvalidTransitionError as e:
        TRANSITIONS_INVALID.labels(current_state.value, target_state.value).inc()
        raise HTTPException(status_code=409, detail=str(e)) from e

    await session.execute(
        text("UPDATE assets SET state = CAST(:s AS asset_state_t) WHERE id = :id"),
        {"s": target_state.value, "id": asset_id},
    )

    transition_row = await session.execute(
        text(
            f"""
            INSERT INTO asset_state_transitions
                (asset_id, from_state, to_state, triggered_by, reason)
            VALUES
                (:asset_id, CAST(:from_state AS asset_state_t),
                 CAST(:to_state AS asset_state_t), :triggered_by, :reason)
            RETURNING {_TRANSITION_COLUMNS}
            """
        ),
        {
            "asset_id": asset_id,
            "from_state": current_state.value,
            "to_state": target_state.value,
            "triggered_by": payload.triggered_by,
            "reason": payload.reason,
        },
    )
    record = transition_row.mappings().one()
    TRANSITIONS.labels(current_state.value, target_state.value).inc()
    logger.info(
        "asset.transitioned",
        asset_id=str(asset_id),
        from_state=current_state.value,
        to_state=target_state.value,
        triggered_by=payload.triggered_by,
    )
    return AssetTransitionRecord.model_validate(dict(record))
