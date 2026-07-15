"""Configuration router — manage application settings."""

from __future__ import annotations

from fastapi import APIRouter

from api.dependencies import AuthDep, SettingsDep
from api.models.schemas import ConfigResponse, ConfigUpdate, ProviderInfo
from api.store import get_config

router = APIRouter(prefix="/api/config", tags=["config"])

# Usa el store compartido (visible también desde chat.py)
_config_store = get_config()

# Available providers list
_AVAILABLE_PROVIDERS: list[ProviderInfo] = [
    ProviderInfo(id="gemini", name="Gemini (Google)", models=["gemini-2.0-flash", "gemini-2.0-pro"], enabled=True),
    ProviderInfo(id="openai", name="OpenAI", models=["gpt-4o-mini", "gpt-4o"], enabled=True),
    ProviderInfo(id="claude", name="Claude (Anthropic)", models=["claude-sonnet-4-20250514", "claude-haiku-3-5"], enabled=True),
    ProviderInfo(id="deepseek", name="DeepSeek", models=["deepseek-chat"], enabled=True),
]


@router.get("", response_model=ConfigResponse)
async def get_config(
    settings: SettingsDep,
    _auth: AuthDep,
) -> ConfigResponse:
    """Return the current application configuration."""
    return ConfigResponse(
        provider=_config_store.get("provider", "gemini"),
        apiKey="••••••••" if _config_store.get("apiKey") else "",
        sheetId=_config_store.get("sheetId") or None,
        model=_config_store.get("model", "gemini-2.0-flash"),
        temperature=float(_config_store.get("temperature", 0.7)),
        max_tokens=int(_config_store.get("max_tokens", 4096)),
        sheet_name=None,
        language=_config_store.get("language", "es"),
    )


@router.put("", response_model=ConfigResponse)
async def update_config(
    body: ConfigUpdate,
    _auth: AuthDep,
) -> ConfigResponse:
    """Update configuration values (in-memory for now)."""
    if body.provider is not None:
        _config_store["provider"] = body.provider
    if body.apiKey is not None:
        _config_store["apiKey"] = body.apiKey.strip()
    if body.sheetId is not None:
        _config_store["sheetId"] = body.sheetId
    if body.model is not None:
        _config_store["model"] = body.model
    if body.temperature is not None:
        _config_store["temperature"] = str(body.temperature)
    if body.max_tokens is not None:
        _config_store["max_tokens"] = str(body.max_tokens)
    if body.language is not None:
        _config_store["language"] = body.language

    return ConfigResponse(
        provider=_config_store.get("provider", "gemini"),
        apiKey="••••••••" if _config_store.get("apiKey") else "",
        sheetId=_config_store.get("sheetId") or None,
        model=_config_store.get("model", "gemini-2.0-flash"),
        temperature=float(_config_store.get("temperature", 0.7)),
        max_tokens=int(_config_store.get("max_tokens", 4096)),
        sheet_name=None,
        language=_config_store.get("language", "es"),
    )


@router.get("/providers", response_model=list[ProviderInfo])
async def list_providers(
    _auth: AuthDep,
) -> list[ProviderInfo]:
    """Return the list of available AI providers and their models."""
    return _AVAILABLE_PROVIDERS


@router.post("/test-key")
async def test_api_key(
    _auth: AuthDep,
) -> dict:
    """Test the stored API key against the selected provider."""
    provider_name = _config_store.get("provider", "gemini")
    api_key = _config_store.get("apiKey")

    if not api_key:
        return {"ok": False, "message": "No hay API Key configurada. Ve a Configuración ⚙️ e ingresa tu clave."}

    try:
        from providers import get_provider
        provider = get_provider(provider_name, api_key)
        result = provider.generate_response(
            messages=[{"role": "user", "content": "Responde solo OK"}]
        )
        return {"ok": True, "message": f"✅ Conexión exitosa con {provider_name}. Respuesta: {result[:100]}"}
    except Exception as exc:
        error_str = str(exc)
        if "API_KEY_INVALID" in error_str or "API key not valid" in error_str:
            return {
                "ok": False,
                "message": (
                    "🔑 **API Key inválida.**\n\n"
                    "Si tienes facturación en Google Cloud, asegúrate de:\n"
                    "1. Ir a https://console.cloud.google.com/apis/credentials\n"
                    "2. Crear una API Key desde Google Cloud Console (NO desde aistudio.google.com)\n"
                    "3. Restringir la API Key a 'Generative Language API'\n"
                    "4. Copiar ESA clave, no la de AI Studio\n\n"
                    "Las claves de AI Studio tienen cuota limitada aunque tengas facturación."
                ),
            }
        elif "429" in error_str or "RESOURCE_EXHAUSTED" in error_str:
            return {
                "ok": False,
                "message": (
                    "⚠️ **Cuota agotada.**\n\n"
                    "Pasos para resolverlo:\n"
                    "1. Ve a https://console.cloud.google.com/apis/library/generativelanguage.googleapis.com\n"
                    "   y verifica que la API esté HABILITADA\n"
                    "2. Ve a https://console.cloud.google.com/apis/credentials\n"
                    "   y crea una nueva API Key\n"
                    "3. En la configuración de la API Key, restringe a 'Generative Language API'\n"
                    "4. Usa ESA nueva clave en el proyecto"
                ),
            }
        return {"ok": False, "message": f"❌ Error: {error_str[:300]}"}
