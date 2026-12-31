"""Tests for local Tuya status refresh behavior."""

import asyncio
import base64
import json
import time
from types import SimpleNamespace
from typing import Any
from unittest.mock import AsyncMock
from unittest.mock import MagicMock
from unittest.mock import patch

import pytest

from custom_components.robovac.tuyalocalapi import (
    ConnectionTimeoutException,
    INITIAL_BACKOFF,
    INITIAL_QUEUE_TIME,
    Message,
    TuyaDevice,
)
from custom_components.robovac.vacuums.base import RobovacCommand


@pytest.mark.asyncio
async def test_legacy_async_get_connects_before_waiting_for_response() -> None:
    """Test legacy GET status refresh waits only after connection is established."""
    device = TuyaDevice.__new__(TuyaDevice)
    device.version = (3, 3)
    device.gateway_id = "test-device"
    device.device_id = "test-device"
    device._queue = []
    device._listeners = {}
    device._connected = False
    device._backoff = False

    async def connect() -> None:
        device._connected = True

    async def receive(message: Message) -> None:
        assert device._connected is True
        assert device._queue == [message]

    device.async_connect = AsyncMock(side_effect=connect)
    device.async_receive = AsyncMock(side_effect=receive)

    await device.async_get()

    device.async_connect.assert_awaited_once()
    device.async_receive.assert_awaited_once()
    assert device._queue[0].command == Message.GET_COMMAND


@pytest.mark.asyncio
async def test_legacy_async_get_skips_status_request_during_backoff() -> None:
    """Test legacy GET status refresh does not wait while queue is backing off."""
    device = TuyaDevice.__new__(TuyaDevice)
    device.version = (3, 3)
    device._queue = []
    device._listeners = {}
    device._backoff = True

    device.async_connect = AsyncMock()
    device.async_receive = AsyncMock()

    await device.async_get()

    device.async_connect.assert_not_awaited()
    device.async_receive.assert_not_awaited()
    assert device._queue == []
    assert device._listeners == {}


@pytest.mark.asyncio
async def test_protocol_35_async_get_requests_status_with_get_command_new() -> None:
    """Opted-in protocol 3.5 models send DP_QUERY_NEW with an empty object."""
    device = TuyaDevice.__new__(TuyaDevice)
    device.model_details = SimpleNamespace(protocol_35_empty_dps_query=True)
    device.version = (3, 5)
    device.gateway_id = "test-device"
    device.device_id = "test-device"
    device._queue = []
    device._listeners = {}
    device._backoff = False

    device.async_connect = AsyncMock()
    device.async_receive = AsyncMock()

    await device.async_get()

    device.async_connect.assert_awaited_once()
    device.async_receive.assert_not_awaited()
    assert len(device._queue) == 1
    message = device._queue[0]
    assert message.command == Message.GET_COMMAND_NEW
    assert json.loads(message.payload.decode("utf-8")) == {}
    assert message.encrypt is True
    assert message.expect_response is False


@pytest.mark.asyncio
async def test_protocol_35_async_get_without_opt_in_only_connects() -> None:
    """Protocol 3.5 models do not inherit T2276 status queries by default."""
    device = TuyaDevice.__new__(TuyaDevice)
    device.model_details = SimpleNamespace()
    device.version = (3, 5)
    device._queue = []
    device._listeners = {}
    device._backoff = False

    device.async_connect = AsyncMock()
    device.async_receive = AsyncMock()

    await device.async_get()

    device.async_connect.assert_awaited_once()
    device.async_receive.assert_not_awaited()
    assert device._queue == []


@pytest.mark.asyncio
async def test_protocol_35_ping_queues_map_data_keepalive() -> None:
    """Opted-in protocol 3.5 models mirror the mobile app keepalive request."""
    device = TuyaDevice.__new__(TuyaDevice)
    device.model_details = SimpleNamespace(protocol_35_map_data_keepalive=True)
    device.version = (3, 5)
    device.device_id = "test-device"
    device._queue = []
    device._backoff = False
    device._enabled = True
    device._LOGGER = MagicMock()
    device.ping_interval = 55

    def close_scheduled_ping(coro: object) -> MagicMock:
        close = getattr(coro, "close", None)
        if close is not None:
            close()
        return MagicMock()

    with patch("custom_components.robovac.tuyalocalapi.time.time", return_value=1234.5):
        with patch("custom_components.robovac.tuyalocalapi.asyncio.sleep", new=AsyncMock()):
            with patch(
                "custom_components.robovac.tuyalocalapi.asyncio.create_task",
                side_effect=close_scheduled_ping,
            ):
                await device.async_ping(55)

    assert len(device._queue) == 1
    message = device._queue[0]
    assert message.command == Message.SET_COMMAND_NEW
    assert message.encrypt is True
    assert message.expect_response is False

    payload = json.loads(message.payload.decode("utf-8"))
    assert payload["protocol"] == 5
    assert payload["t"] == 1234
    map_data = json.loads(base64.b64decode(payload["data"]["dps"]["121"]))
    assert map_data == {
        "type": "mapData",
        "id": "test-device",
        "timestamp": 1234500,
    }


@pytest.mark.asyncio
async def test_protocol_35_ping_without_opt_in_does_not_write_dps_121() -> None:
    """Protocol 3.5 models do not inherit T2276 map-data writes by default."""
    device = TuyaDevice.__new__(TuyaDevice)
    device.model_details = SimpleNamespace()
    device.version = (3, 5)
    device.device_id = "test-device"
    device._queue = []
    device._backoff = False
    device._enabled = True
    device._LOGGER = MagicMock()
    device.ping_interval = 55

    def close_scheduled_ping(coro: object) -> MagicMock:
        close = getattr(coro, "close", None)
        if close is not None:
            close()
        return MagicMock()

    with patch("custom_components.robovac.tuyalocalapi.asyncio.sleep", new=AsyncMock()):
        with patch(
            "custom_components.robovac.tuyalocalapi.asyncio.create_task",
            side_effect=close_scheduled_ping,
        ):
            await device.async_ping(55)

    assert device._queue == []


@pytest.mark.asyncio
async def test_async_connect_records_connection_failure_on_error_dps_code() -> None:
    """Test connection timeouts update the error DPS without using dict keys."""
    device = TuyaDevice.__new__(TuyaDevice)
    device.model_details = SimpleNamespace(
        commands={RobovacCommand.ERROR: {"code": 177}}
    )
    device.device_id = "test-device"
    device.host = "192.0.2.10"
    device.port = 6668
    device.timeout = 0.1
    device.version = (3, 5)
    device._connected = False
    device._enabled = True
    device._last_connect_attempt = 0.0
    device._dps = {}
    device._LOGGER = MagicMock()

    with patch(
        "custom_components.robovac.tuyalocalapi.asyncio.open_connection",
        new=AsyncMock(side_effect=asyncio.TimeoutError),
    ):
        with pytest.raises(ConnectionTimeoutException):
            await device.async_connect()

    assert device._dps["177"] == "CONNECTION_FAILED"


@pytest.mark.asyncio
async def test_async_disconnect_ignores_reset_while_closing() -> None:
    """Test a reset raised again by wait_closed does not fail the disconnect."""
    device = TuyaDevice.__new__(TuyaDevice)
    device.device_id = "test-device"
    device.host = "192.0.2.10"
    device.port = 6668
    device._connected = True
    device._LOGGER = MagicMock()
    device.writer = MagicMock()
    device.writer.wait_closed = AsyncMock(side_effect=ConnectionResetError)
    device.reader = None

    await device.async_disconnect()

    assert device._connected is False
    device.writer.close.assert_called_once()


def _device_after_outage() -> TuyaDevice:
    """Return a protocol 3.3 device that has failed several times."""
    device = TuyaDevice.__new__(TuyaDevice)
    device.model_details = SimpleNamespace(
        commands={RobovacCommand.ERROR: {"code": 106}}
    )
    device.device_id = "test-device"
    device.gateway_id = "test-device"
    device.host = "192.0.2.10"
    device.port = 6668
    device.timeout = 0.5
    device.ping_interval = 60
    device.version = (3, 3)
    device._connected = False
    device._enabled = True
    device._ping_task = MagicMock()
    device._dps = {"15": "Charging", "106": "CONNECTION_FAILED"}
    device._queue = []
    device._listeners = {}
    device._failures = 8
    device._backoff = False
    device._queue_interval = 30
    device._queue_wakeup = asyncio.Event()
    device._async_handle_message = AsyncMock()
    device._LOGGER = MagicMock()
    return device


@pytest.mark.asyncio
async def test_connect_after_outage_resets_backoff_and_error_marker() -> None:
    """Test a new connection forgets the backoff and the connection error."""
    device = _device_after_outage()

    with patch(
        "custom_components.robovac.tuyalocalapi.asyncio.open_connection",
        new=AsyncMock(return_value=(MagicMock(), MagicMock())),
    ):
        await device.async_connect()

    assert device._failures == 8
    assert device._backoff is False
    assert device._queue_interval < 1
    assert device._dps == {"15": "Charging"}


@pytest.mark.asyncio
async def test_queue_does_not_wait_for_backoff_after_reconnect() -> None:
    """Test a status request is sent before it expires when the device is back."""
    device = _device_after_outage()
    sent = asyncio.Event()

    async def send(message: Message, retries: int = 2) -> None:
        sent.set()

    device._async_send = AsyncMock(side_effect=send)
    queue = asyncio.create_task(device.process_queue())
    await asyncio.sleep(0)  # the queue is empty and now waits 30 seconds

    with patch(
        "custom_components.robovac.tuyalocalapi.asyncio.open_connection",
        new=AsyncMock(return_value=(MagicMock(), MagicMock())),
    ):
        request = asyncio.create_task(device.async_get())
        await asyncio.wait_for(sent.wait(), 2)

    # Let the self-rescheduling queue task see that the device is disabled.
    device._enabled = False
    device._queue_wakeup.set()
    request.cancel()
    await asyncio.gather(queue, request, return_exceptions=True)
    await asyncio.sleep(0.05)


@pytest.mark.asyncio
async def test_failed_writes_after_reconnect_still_back_off() -> None:
    """Test a device that accepts connections but resets every write."""
    device = _device_after_outage()
    device._failures = 0
    device._queue_interval = INITIAL_QUEUE_TIME
    waits: list[float] = []

    async def connect_then_fail() -> None:
        device._connected = False
        await device.async_connect()
        raise ConnectionResetError

    real_wait_for = asyncio.wait_for

    async def record_wait(waiter: Any, timeout: float) -> Any:
        # async_connect() uses wait_for too, only record the waits of the queue.
        if timeout == device.timeout:
            return await real_wait_for(waiter, timeout)
        waits.append(0 if device._queue_wakeup.is_set() else timeout)
        waiter.close()

    with (
        patch(
            "custom_components.robovac.tuyalocalapi.asyncio.open_connection",
            new=AsyncMock(return_value=(MagicMock(), MagicMock())),
        ),
        patch(
            "custom_components.robovac.tuyalocalapi.asyncio.wait_for",
            new=record_wait,
        ),
        patch("custom_components.robovac.tuyalocalapi.asyncio.create_task",
              new=lambda coro: coro.close()),
    ):
        for _ in range(6):
            message = MagicMock()
            message.expiry = time.time() + 60
            message.async_send = connect_then_fail
            device._queue = [message]
            await device.process_queue()

    assert device._failures == 6
    # No wait is cut short and from the fourth failure on the backoff grows.
    assert waits[3] == INITIAL_BACKOFF
    assert waits[3] < waits[4] < waits[5]
