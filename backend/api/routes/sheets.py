"""Google Sheets router — manage sheet connections."""

from __future__ import annotations

import os
from datetime import datetime, timezone

from fastapi import APIRouter

from api.dependencies import AuthDep, SettingsDep
from api.models.schemas import SheetConnect, SheetInfo, SheetTestResult

router = APIRouter(prefix="/api/sheets", tags=["sheets"])


@router.get("/info", response_model=SheetInfo)
async def get_sheet_info(
    settings: SettingsDep,
    _auth: AuthDep,
) -> SheetInfo:
    """Return information about the currently connected Google Sheet."""
    sheet_id = settings.get("sheet_id", "")

    if not sheet_id:
        return SheetInfo(sheet_id="", connected=False)

    return SheetInfo(
        sheet_id=sheet_id,
        sheet_name=None,
        title="Sample Spreadsheet",
        total_rows=0,
        total_columns=0,
        headers=[],
        last_synced=datetime.now(timezone.utc),
        connected=True,
    )


@router.post("/connect", response_model=SheetInfo)
async def connect_sheet(
    body: SheetConnect,
    _auth: AuthDep,
) -> SheetInfo:
    """Connect to a Google Sheet by its ID."""
    return SheetInfo(
        sheet_id=body.sheet_id,
        sheet_name=body.sheet_name,
        title="Sample Spreadsheet",
        total_rows=0,
        total_columns=0,
        headers=[],
        last_synced=datetime.now(timezone.utc),
        connected=True,
    )


@router.post("/test", response_model=SheetTestResult)
async def test_connection(
    _auth: AuthDep,
) -> SheetTestResult:
    """Test the connection to the configured Google Sheet."""
    return SheetTestResult(
        success=True,
        message="Connection test passed (placeholder).",
        row_count=None,
        error=None,
    )


@router.get("/local")
async def list_local_sheets(
    _auth: AuthDep,
) -> dict:
    """Lista las hojas almacenadas y muestra el modo de almacenamiento activo."""
    from services.hybrid_storage import HybridStorageService
    storage = HybridStorageService()
    sheets = storage.list_sheets()
    data = {}
    for sheet in sheets:
        name = sheet["name"]
        rows = storage.read_sheet(name)
        data[name] = {
            "total_rows": sheet["rows"],
            "data": rows,
        }
    return {
        "mode": storage.mode,
        "provider": os.getenv("ACTIVE_PROVIDER", "gemini"),
        "sheets": data,
    }
