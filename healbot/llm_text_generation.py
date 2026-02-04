import json
import requests
from time import sleep

from healbot.data_models import ModelPayload
from healbot.utils import clean_json
from healbot.config import get_config


def _get_headers() -> dict:
    """Get authorization headers for API requests."""
    config = get_config()
    return {"Authorization": config.relevance_authorization_token}


def _get_base_url() -> str:
    """Get the base URL for API requests."""
    return get_config().relevance_base_url


def get_agent_response(agent_id: str, prompt: str, max_retries: int = 60) -> str:
    """
    Get text response from Relevance.ai agent.

    Args:
        agent_id: The ID of the agent to query
        prompt: The prompt to send to the agent
        max_retries: Maximum number of polling attempts (default 60 = ~60 seconds)

    Returns:
        The agent's response content

    Raises:
        TimeoutError: If the agent doesn't respond within max_retries attempts
        requests.RequestException: If API requests fail
    """
    base_url = _get_base_url()
    headers = _get_headers()

    # Start conversation with agent
    trigger_response = requests.post(
        base_url + "/agents/trigger",
        headers=headers,
        json={"message": {"role": "user", "content": prompt}, "agent_id": agent_id},
        timeout=30,
    )
    trigger_response.raise_for_status()

    job = trigger_response.json()
    conversation_id = job["conversation_id"]

    role = None
    content = None
    retries = 0

    while (role != "agent" or content is None) and retries < max_retries:
        sleep(1)
        retries += 1

        config = get_config()
        if config.debug_mode:
            print(f"Waiting for agent message (attempt {retries}/{max_retries})")

        response = requests.post(
            base_url + "/knowledge/list",
            headers=headers,
            json={
                "knowledge_set": conversation_id,
                "filters": [],
                "sort": [{"insert_date_": "desc"}],
            },
            timeout=30,
        )
        response.raise_for_status()

        conversation_messages = response.json().get("results", [])
        if not conversation_messages:
            continue

        message = conversation_messages[0].get("data", {}).get("message", {})
        role = message.get("role")
        content = message.get("content")

    if content is None:
        raise TimeoutError(f"Agent did not respond within {max_retries} seconds")

    return content


def generate_recovery_plan_info(model_pload: dict, agent_id: str) -> dict:
    """
    Generate information for a new daily recovery plan.
    """

    # print(f"RECEIVED MODEL PAYLOAD:\n{json.dumps(model_pload, indent=2)}")

    # data validation
    payload = ModelPayload(**model_pload).model_dump()

    prompt = json.dumps(payload, indent=2)

    output_str = get_agent_response(agent_id, prompt)

    output_json = clean_json(output_str)

    return output_json


if __name__ == "__main__":

    # testing

    # agent_id = "a4dcef11-857a-48aa-ba91-95a3df092226"
    # prompt = "Hello! I hurt my left brain"

    # ans = get_agent_response(agent_id, prompt)
    # print(ans)

    model_pload = {
        "surgery_type": "Brain Surgery",
        "surgery_name": "Left Brain Surgery",
        "surgery_date": "2022-01-01",
        "days_since_surgery": 5,
        "biomarkers": {
            "previous_day_activity_steps": 5000,
            "previous_day_activity_energy_burned": 200.5,
            "sleep_in_bed_duration": 8.0,
        },
        "bod_checkup": {
            "current_mental_wellness": 8,
            "current_physical_wellness": 7,
            "current_pain_level": 3,
        },
        "previous_day_feedback": None,
    }

    agent_id = "a4dcef11-857a-48aa-ba91-95a3df092226"

    # response = generate_recovery_plan_info(model_pload, agent_id)

    response = generate_recovery_plan_info(model_pload, agent_id)

    print(response)
