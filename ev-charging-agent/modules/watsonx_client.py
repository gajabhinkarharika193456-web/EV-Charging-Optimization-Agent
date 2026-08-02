"""
IBM watsonx.ai Client Module
Uses direct REST API calls — no ibm_watson_machine_learning SDK required.
This avoids the pandas/numpy binary incompatibility on system Python installs.
"""

import os
import json
import requests
from modules.agent_instructions import get_system_prompt

# ── IBM IAM token cache ───────────────────────────────────────────────────────
_iam_token_cache: dict = {"token": None, "expires_at": 0}


def _get_iam_token() -> str:
    """
    Fetch (or return cached) an IBM Cloud IAM bearer token.
    Tokens are valid for ~3600 s; we refresh 5 min early.
    """
    import time

    now = time.time()
    if _iam_token_cache["token"] and now < _iam_token_cache["expires_at"]:
        return _iam_token_cache["token"]

    api_key = os.getenv("IBM_API_KEY", "")
    resp = requests.post(
        "https://iam.cloud.ibm.com/identity/token",
        data={
            "grant_type": "urn:ibm:params:oauth:grant-type:apikey",
            "apikey": api_key,
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        timeout=30,
    )
    resp.raise_for_status()
    data = resp.json()

    _iam_token_cache["token"]      = data["access_token"]
    _iam_token_cache["expires_at"] = now + data.get("expires_in", 3600) - 300
    return _iam_token_cache["token"]


def _build_prompt(system_prompt: str, messages: list) -> str:
    """
    Build a Granite-compatible prompt string from conversation history.
    Format: <|system|> … <|user|> … <|assistant|>
    """
    parts = [f"<|system|>\n{system_prompt}\n"]

    for msg in messages:
        role    = msg.get("role", "user")
        content = msg.get("content", "")
        if role == "user":
            parts.append(f"<|user|>\n{content}\n")
        elif role == "assistant":
            parts.append(f"<|assistant|>\n{content}\n")

    parts.append("<|assistant|>\n")
    return "".join(parts)


def _call_watsonx(prompt: str, model_id: str = "ibm/granite-13b-instruct-v2") -> str:
    """
    POST to the watsonx.ai text generation REST endpoint.
    Returns the generated text string.
    """
    base_url   = os.getenv("IBM_WATSONX_URL", "https://us-south.ml.cloud.ibm.com")
    project_id = os.getenv("IBM_PROJECT_ID", "")
    token      = _get_iam_token()

    url = f"{base_url}/ml/v1/text/generation?version=2023-05-29"

    payload = {
        "model_id":   model_id,
        "project_id": project_id,
        "input":      prompt,
        "parameters": {
            "max_new_tokens":      1024,
            "temperature":         0.7,
            "top_p":               0.9,
            "top_k":               50,
            "repetition_penalty":  1.1,
            "decoding_method":     "sample",
            "stop_sequences":      ["<|user|>", "<|system|>"],
        },
    }

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type":  "application/json",
        "Accept":        "application/json",
    }

    resp = requests.post(url, headers=headers, json=payload, timeout=120)
    resp.raise_for_status()

    result = resp.json()
    generated = (
        result.get("results", [{}])[0]
        .get("generated_text", "")
        .strip()
    )

    # Strip any Granite role tags that leak into output
    for tag in ("<|assistant|>", "<|user|>", "<|system|>"):
        if tag in generated:
            generated = generated.split(tag)[-1].strip()

    return generated or "I'm sorry, I couldn't generate a response. Please try again."


# ── Public API ────────────────────────────────────────────────────────────────

def chat_with_agent(
    user_message: str,
    conversation_history: list,
    user_profile: dict = None,
    model_id: str = "ibm/granite-13b-instruct-v2",
) -> dict:
    """
    Send a chat message to watsonx.ai and return the AI response.

    Args:
        user_message:          The user's input text.
        conversation_history:  List of prior {"role": ..., "content": ...} dicts.
        user_profile:          Optional profile dict for personalised context.
        model_id:              Granite model to use.

    Returns:
        dict with keys: success (bool), response (str), history (list),
        and on failure: error (str).
    """
    try:
        system_prompt = get_system_prompt(user_profile)

        # Cap history at last 20 turns to stay within context window
        trimmed = conversation_history[-20:]
        trimmed.append({"role": "user", "content": user_message})

        prompt   = _build_prompt(system_prompt, trimmed)
        response = _call_watsonx(prompt, model_id)

        updated_history = list(conversation_history)
        updated_history.append({"role": "user",      "content": user_message})
        updated_history.append({"role": "assistant", "content": response})

        return {"success": True, "response": response, "history": updated_history}

    except requests.HTTPError as exc:
        status = exc.response.status_code if exc.response is not None else "?"
        if status == 401:
            msg = "Authentication failed. Please check your IBM_API_KEY in the .env file."
        elif status == 403:
            msg = "Access denied. Verify your IBM_PROJECT_ID and watsonx.ai permissions."
        elif status == 429:
            msg = "Rate limit reached. Please wait a moment and try again."
        else:
            msg = f"watsonx.ai API error (HTTP {status}). Please try again shortly."
        return {"success": False, "response": msg, "error": str(exc), "history": conversation_history}

    except requests.ConnectionError:
        msg = "Cannot reach IBM watsonx.ai. Please check your internet connection."
        return {"success": False, "response": msg, "error": "ConnectionError", "history": conversation_history}

    except Exception as exc:
        msg = "An unexpected error occurred. Please verify your credentials and try again."
        return {"success": False, "response": msg, "error": str(exc), "history": conversation_history}


def generate_charging_schedule(params: dict, user_profile: dict = None) -> dict:
    """Generate an AI-optimised charging schedule from the given parameters."""
    prompt_msg = f"""Generate a detailed EV charging schedule based on these parameters:
- Current Battery Level: {params.get('current_soc', 50)}%
- Target Battery Level: {params.get('target_soc', 80)}%
- Departure Time: {params.get('departure_time', '08:00 AM')}
- Vehicle: {params.get('vehicle', 'Electric Vehicle')}
- Battery Capacity: {params.get('battery_capacity', 75)} kWh
- Charger Type: {params.get('charger_type', 'Level 2 (7.2 kW)')}
- Electricity Rate: ${params.get('electricity_rate', 0.12)}/kWh
- Preferred Charging Window: {params.get('charging_window', 'Off-peak (10 PM - 6 AM)')}

Provide: recommended start time, end time, estimated charging duration, estimated cost,
energy needed (kWh), and 3 specific optimisation tips. Format clearly."""
    return chat_with_agent(prompt_msg, [], user_profile)


def analyze_battery_health(data: dict, user_profile: dict = None) -> dict:
    """AI battery health assessment from the given metrics."""
    prompt_msg = f"""Analyse this EV battery health data and provide a detailed assessment:
- Current SoC: {data.get('soc', 75)}%
- Estimated Range: {data.get('range', 200)} miles
- Battery Temperature: {data.get('temperature', 25)}°C
- Charge Cycles: {data.get('cycles', 150)}
- Health Percentage: {data.get('health', 92)}%
- Last Full Charge: {data.get('last_charge', '2 days ago')}
- Fast Charge Sessions (last 30 days): {data.get('fast_charges', 5)}

Provide: health rating, degradation trend, specific recommendations to improve battery
longevity, and any warnings if metrics are concerning."""
    return chat_with_agent(prompt_msg, [], user_profile)


def estimate_charging_cost(params: dict) -> dict:
    """Compare charging cost across all options for the given scenario."""
    prompt_msg = f"""Calculate and explain the charging cost for this scenario:
- Energy Needed: {params.get('energy_kwh', 30)} kWh
- Home Rate: ${params.get('home_rate', 0.12)}/kWh
- Public Level 2 Rate: ${params.get('public_l2_rate', 0.25)}/kWh
- DC Fast Charge Rate: ${params.get('dcfc_rate', 0.35)}/kWh
- Off-Peak Home Rate: ${params.get('offpeak_rate', 0.08)}/kWh

Compare all four options with total costs and recommend the best strategy for savings."""
    return chat_with_agent(prompt_msg, [])
