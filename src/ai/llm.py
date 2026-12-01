import litellm
from langchain_litellm import ChatLiteLLMRouter
from litellm.router import Router

from src.ai.metrics import LLMMetricsLogger
from src.ai.schema import Analysis, SemanticEvaluation, WritingTask
from src.config import settings

# Silently drop parameters not supported by the model (e.g. reasoning_effort on
# non-reasoning models, or a temperature other than 1 on reasoning models).
litellm.drop_params = True

if not any(isinstance(cb, LLMMetricsLogger) for cb in litellm.callbacks):
    litellm.callbacks.append(LLMMetricsLogger())


def _normalize_model(model: str, default_provider: str = "openai") -> str:
    cleaned = model.strip("'\"")
    return cleaned if "/" in cleaned else f"{default_provider}/{cleaned}"


def _deployment(name: str, model: str) -> dict:
    # Temperature 1 is the only value a reasoning model accepts while reasoning.
    return {
        "model_name": name,
        "litellm_params": {
            "model": _normalize_model(model),
            "temperature": 1.0,
            "reasoning_effort": settings.LLM_REASONING_EFFORT,
        },
    }


llm_router = Router(
    model_list=[
        _deployment("generator", settings.OPENAI_LLM_MODEL),
        _deployment("critic", settings.CRITIC_LLM_MODEL),
    ]
)

generator_llm = ChatLiteLLMRouter(
    router=llm_router,
    model="generator",
)
critic_llm = ChatLiteLLMRouter(router=llm_router, model="critic")

structured_generator_llm = generator_llm.with_structured_output(Analysis)
structured_critic_llm = critic_llm.with_structured_output(SemanticEvaluation)
structured_writing_task_llm = generator_llm.with_structured_output(WritingTask)
