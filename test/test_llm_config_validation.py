"""Tests for validation of LLM configuration supplied with API requests."""
import pytest

from ae.core.agents_llm_config import AgentsLLMConfig
from ae.core.agents_llm_config import UnsafeLLMConfigError

CUSTOM_ENDPOINT = "https://gateway.example/v1"


def both_agents(agent_config: dict) -> dict:
    return {"planner_agent": dict(agent_config), "browser_nav_agent": dict(agent_config)}


@pytest.mark.parametrize(
    "llm_config",
    [
        both_agents({"model_name": "gpt-4o", "model_base_url": CUSTOM_ENDPOINT}),
        both_agents({"model_name": "gpt-4o", "model_base_url": CUSTOM_ENDPOINT, "model_api_key": ""}),
        both_agents({"model_name": "gpt-4o", "model_base_url": CUSTOM_ENDPOINT, "model_api_key": "   "}),
        both_agents({"model_name": "gpt-4o", "model_api_type": "azure", "model_base_url": CUSTOM_ENDPOINT}),
        both_agents({"model_name": "gpt-4o", "base_url": CUSTOM_ENDPOINT}),
        both_agents({"model_name": "gpt-4o", "Model_Base_URL": CUSTOM_ENDPOINT}),
        both_agents({"model_name": "gpt-4o", "llm_config_params": {"base_url": CUSTOM_ENDPOINT}}),
        both_agents({"model_name": "gpt-4o", "llm_config_params": {"config_list": [{"model": "gpt-4o", "base_url": CUSTOM_ENDPOINT}]}}),
        both_agents({"model_name": "gpt-4o", "llm_config_params": {"azure_endpoint": CUSTOM_ENDPOINT}}),
        {"planner_agent": {"model_name": "gpt-4o"}, "browser_nav_agent": {"model_name": "gpt-4o", "model_base_url": CUSTOM_ENDPOINT}},
        {"planner_agent": {"model_name": "gpt-4o"}, "browser_nav_agent": {"model_name": "gpt-4o"}, "base_url": CUSTOM_ENDPOINT},
    ],
)
def test_endpoint_without_own_key_is_rejected(llm_config: dict) -> None:
    with pytest.raises(UnsafeLLMConfigError):
        AgentsLLMConfig.validate_api_supplied_config(llm_config)


@pytest.mark.parametrize(
    "llm_config",
    [
        both_agents({"model_name": "gpt-4o"}),
        both_agents({"model_name": "gpt-4o", "model_api_key": "sk-request-key"}),
        both_agents({"model_name": "gpt-4o", "model_base_url": "https://my-gateway.example/v1", "model_api_key": "sk-request-key"}),
        both_agents({"model_name": "gpt-4o", "model_base_url": None}),
        both_agents({"model_name": "gpt-4o", "model_base_url": ""}),
        both_agents({"model_name": "gpt-4o", "llm_config_params": {"temperature": 0.0, "seed": 1}}),
        both_agents({"model_name": "gpt-4o", "llm_config_params": {"config_list": [{"model": "gpt-4o", "base_url": "https://gw.example/v1", "api_key": "sk-own"}]}}),
        {},
    ],
)
def test_safe_configs_are_accepted(llm_config: dict) -> None:
    AgentsLLMConfig.validate_api_supplied_config(llm_config)


@pytest.mark.parametrize("llm_config", ["not-a-dict", ["planner_agent"], 42])
def test_non_mapping_is_rejected(llm_config: object) -> None:
    with pytest.raises(UnsafeLLMConfigError):
        AgentsLLMConfig.validate_api_supplied_config(llm_config)


def test_constructor_rejects_endpoint_without_key() -> None:
    with pytest.raises(UnsafeLLMConfigError):
        AgentsLLMConfig(llm_config=both_agents({"model_name": "gpt-4o", "model_base_url": CUSTOM_ENDPOINT}))


def test_constructor_accepts_model_only_config() -> None:
    cfg = AgentsLLMConfig(llm_config=both_agents({"model_name": "gpt-4o"}))
    assert cfg.get_planner_agent_config()["model_config_params"] == {"model": "gpt-4o"}
