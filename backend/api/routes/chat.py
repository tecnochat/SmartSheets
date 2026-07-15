"""Chat router — procesa mensajes usando el Agent Runtime.
Soporta endpoints normales, streaming (SSE) y gestión de conversaciones."""

from __future__ import annotations

import asyncio
import json
import os
from datetime import datetime, timezone

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from api.dependencies import AuthDep
from api.models.schemas import ChatRequest, ChatResponse
from agent.core.agent import AgentRuntime
from agent.validation.validator import ResponseValidator
from services.memory_service import MemoryService
from services.hybrid_storage import HybridStorageService
from tools import tool_registry as _tool_registry
from providers import get_provider
from schema_manager.manager import SchemaManager

router = APIRouter(prefix="/api/chat", tags=["chat"])

_memory_service = MemoryService()
_validator = ResponseValidator()
_runtime: AgentRuntime | None = None


def _build_runtime() -> AgentRuntime | None:
    provider_name = os.getenv("ACTIVE_PROVIDER", "gemini")
    api_key = _get_api_key(provider_name)
    if not api_key:
        return None
    try:
        provider = get_provider(provider_name, api_key)
    except ValueError:
        return None
    storage = HybridStorageService()
    _tool_registry.set_sheets_service(storage)
    schema_mgr = SchemaManager(storage)
    return AgentRuntime(provider=provider, tool_registry=_tool_registry, memory_manager=_memory_service, validator=_validator, schema_manager=schema_mgr)


def _get_api_key(provider: str) -> str | None:
    key_map = {"gemini": "GEMINI_API_KEY", "openai": "OPENAI_API_KEY", "claude": "ANTHROPIC_API_KEY", "deepseek": "DEEPSEEK_API_KEY"}
    env_var = key_map.get(provider)
    return os.getenv(env_var, "").strip() or None if env_var else None


@router.post("", response_model=ChatResponse)
async def send_message(body: ChatRequest, _auth: AuthDep) -> ChatResponse:
    """Procesa un mensaje del usuario (sin streaming, con tool calling completo)."""
    global _runtime
    _runtime = _build_runtime()
    if _runtime is None:
        return ChatResponse(response=f"📋 **Mensaje recibido:** \"{body.message}\"\n\n⚠️ **Modo demostración.** Ve a Configuración ⚙️ e ingresa tu API Key.", timestamp=datetime.now(timezone.utc))
    try:
        conv_id = body.conversation_id or f"conv_{datetime.now(timezone.utc).timestamp()}"
        result = _runtime.process_message(user_message=body.message, conversation_id=conv_id)
        return ChatResponse(response=result.message, timestamp=datetime.now(timezone.utc))
    except Exception as exc:
        return ChatResponse(response=_format_error(str(exc)), timestamp=datetime.now(timezone.utc))


@router.post("/stream")
async def stream_message(body: ChatRequest, _auth: AuthDep) -> StreamingResponse:
    """Procesa un mensaje y streamea la respuesta usando AgentRuntime internamente."""
    global _runtime
    _runtime = _build_runtime()

    async def event_stream():
        if _runtime is None:
            yield f"data: {json.dumps({'type': 'demo'})}\n\n"
            yield "data: [DONE]\n\n"
            return

        conv_id = body.conversation_id or f"conv_{datetime.now(timezone.utc).timestamp()}"

        try:
            # Ejecutar AgentRuntime completo (con tool calling) en un thread separado
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                lambda: _runtime.process_message(user_message=body.message, conversation_id=conv_id)
            )

            text = result.message or "Listo."
            # Streamear el resultado en chunks pequeños
            for i in range(0, len(text), 4):
                chunk = text[i:i+4]
                yield f"data: {json.dumps({'type': 'chunk', 'text': chunk})}\n\n"
                await asyncio.sleep(0.015)

            yield f"data: {json.dumps({'type': 'done', 'conv_id': conv_id})}\n\n"

        except Exception as exc:
            yield f"data: {json.dumps({'type': 'chunk', 'text': _format_error(str(exc))})}\n\n"
            yield f"data: {json.dumps({'type': 'done', 'conv_id': conv_id})}\n\n"

        yield "data: [DONE]\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream", headers={"Cache-Control": "no-cache", "Connection": "keep-alive", "X-Accel-Buffering": "no"})


def _format_error(error_str: str) -> str:
    if "API_KEY_INVALID" in error_str or "API key not valid" in error_str:
        return "🔑 **API Key inválida.**"
    if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str or "quota" in error_str.lower():
        return "⚠️ **Cuota de API agotada.**"
    return f"❌ **Error:** {error_str[:300]}"


@router.get("/history")
async def get_history(_auth: AuthDep) -> list[dict]:
    return _memory_service.get_history("default") or []


@router.get("/conversations")
async def list_conversations(_auth: AuthDep) -> list[dict]:
    return _memory_service.list_conversations()


@router.get("/conversations/{conv_id}")
async def get_conversation(conv_id: str, _auth: AuthDep) -> list[dict]:
    history = _memory_service.get_history(conv_id)
    return history or []


@router.delete("/conversations/{conv_id}")
async def delete_conversation(conv_id: str, _auth: AuthDep) -> dict[str, str]:
    _memory_service.delete_conversation(conv_id)
    return {"status": "ok", "message": f"Conversacion {conv_id} eliminada"}


@router.delete("/history")
async def clear_history(_auth: AuthDep) -> dict[str, str]:
    _memory_service.clear_all()
    return {"status": "ok", "message": "Historial limpiado"}
