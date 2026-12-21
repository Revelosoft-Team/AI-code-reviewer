
import uuid

import pytest

from database.database import init_db
from database.repository import (
    register_webhook_delivery,
    update_webhook_delivery_status,
)


def unique_delivery_id():
    return f"test-delivery-{uuid.uuid4()}"


@pytest.mark.asyncio
async def test_register_new_webhook_delivery():
    delivery_id = unique_delivery_id()

    result = await register_webhook_delivery(
        delivery_id=delivery_id,
        event_type="pull_request",
        repository="test-owner/test-repo",
    )

    assert result is True


@pytest.mark.asyncio
async def test_duplicate_webhook_delivery_is_rejected():
    delivery_id = unique_delivery_id()

    first_result = await register_webhook_delivery(
        delivery_id=delivery_id,
        event_type="pull_request",
    )

    second_result = await register_webhook_delivery(
        delivery_id=delivery_id,
        event_type="pull_request",
    )

    assert first_result is True
    assert second_result is False


@pytest.mark.asyncio
async def test_webhook_delivery_status_update():
    delivery_id = unique_delivery_id()

    await register_webhook_delivery(
        delivery_id=delivery_id,
        event_type="pull_request",
    )

    result = await update_webhook_delivery_status(
        delivery_id,
        "completed",
    )

    assert result is True


@pytest.mark.asyncio
async def test_invalid_webhook_status_rejected():
    with pytest.raises(ValueError):
        await update_webhook_delivery_status(
            unique_delivery_id(),
            "unknown",
        )
