from fastapi import APIRouter, Request, HTTPException, Query
from app.config import settings
from app.whatsapp.handler import handle_incoming_message

router = APIRouter(prefix="/webhook", tags=["WhatsApp Webhook"])


@router.get("")
async def verify_webhook(
    hub_mode: str = Query(None, alias="hub.mode"),
    hub_verify_token: str = Query(None, alias="hub.verify_token"),
    hub_challenge: str = Query(None, alias="hub.challenge"),
):
    if hub_mode == "subscribe" and hub_verify_token == settings.WHATSAPP_VERIFY_TOKEN:
        return int(hub_challenge)
    raise HTTPException(status_code=403, detail="Forbidden")


@router.post("")
async def receive_message(request: Request):
    body = await request.json()
    await handle_incoming_message(body)
    return {"status": "ok"}
