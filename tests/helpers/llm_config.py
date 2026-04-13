"""L5 LLM 配置框架。

定义 LLM 测试的配置接口，支持：
- model 选择
- sample_rate 抽样率
- cache 缓存策略
- cost control 成本控制
- Agent 内置 LLM（无需配置 API key）
"""

import json
import os
import re
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional, Dict, List, Callable
from enum import Enum
from datetime import datetime, timedelta
import hashlib


class LLMProvider(Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    DEEPSEEK = "deepseek"
    LOCAL = "local"
    AGENT_BUILTIN = "agent_builtin"


@dataclass
class LLMConfig:
    provider: LLMProvider = LLMProvider.OPENAI
    model: str = "gpt-4o-mini"
    api_key_env: str = "OPENAI_API_KEY"
    base_url: Optional[str] = None
    max_tokens: int = 1000
    temperature: float = 0.0

    @property
    def api_key(self) -> Optional[str]:
        if self.provider == LLMProvider.AGENT_BUILTIN:
            return "builtin"
        return os.environ.get(self.api_key_env)

    def is_available(self) -> bool:
        if self.provider == LLMProvider.AGENT_BUILTIN:
            return True
        return self.api_key is not None


@dataclass
class L5TestConfig:
    llm: LLMConfig = field(default_factory=LLMConfig)
    sample_rate: float = 0.1
    max_pages_per_run: int = 5
    max_claims_per_page: int = 3
    max_tokens_per_run: int = 50000
    estimated_cost_limit: float = 0.10
    cache_enabled: bool = True
    cache_dir: str = "tests/data/cache"
    cache_ttl_days: int = 7
    trigger: str = "weekly"
    golden_qa_min_entries: int = 15
    golden_qa_accuracy_threshold: float = 0.8

    @classmethod
    def from_file(cls, config_path: Path) -> "L5TestConfig":
        if not config_path.exists():
            return cls()

        data = json.loads(config_path.read_text())
        llm_data = data.get("llm", {})
        llm_config = LLMConfig(
            provider=LLMProvider(llm_data.get("provider", "openai")),
            model=llm_data.get("model", "gpt-4o-mini"),
            api_key_env=llm_data.get("api_key_env", "OPENAI_API_KEY"),
            base_url=llm_data.get("base_url"),
            max_tokens=llm_data.get("max_tokens", 1000),
            temperature=llm_data.get("temperature", 0.0),
        )

        return cls(
            llm=llm_config,
            sample_rate=data.get("sample_rate", 0.1),
            max_pages_per_run=data.get("max_pages_per_run", 5),
            max_claims_per_page=data.get("max_claims_per_page", 3),
            max_tokens_per_run=data.get("max_tokens_per_run", 50000),
            estimated_cost_limit=data.get("estimated_cost_limit", 0.10),
            cache_enabled=data.get("cache_enabled", True),
            cache_dir=data.get("cache_dir", "tests/data/cache"),
            cache_ttl_days=data.get("cache_ttl_days", 7),
            trigger=data.get("trigger", "weekly"),
            golden_qa_min_entries=data.get("golden_qa_min_entries", 15),
            golden_qa_accuracy_threshold=data.get("golden_qa_accuracy_threshold", 0.8),
        )


class ClaimCache:
    def __init__(self, cache_dir: Path, ttl_days: int = 7):
        self.cache_dir = cache_dir
        self.ttl_days = ttl_days
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _get_cache_key(self, claim: str, context: str) -> str:
        content = f"{claim}:{context}"
        return hashlib.sha256(content.encode()).hexdigest()[:16]

    def get(self, claim: str, context: str) -> Optional[Dict]:
        key = self._get_cache_key(claim, context)
        cache_file = self.cache_dir / f"{key}.json"

        if not cache_file.exists():
            return None

        try:
            data = json.loads(cache_file.read_text())
            cached_time = datetime.fromisoformat(data.get("timestamp", ""))
            if datetime.now() - cached_time > timedelta(days=self.ttl_days):
                return None
            return data.get("result")
        except (json.JSONDecodeError, ValueError):
            return None

    def set(self, claim: str, context: str, result: Dict):
        key = self._get_cache_key(claim, context)
        cache_file = self.cache_dir / f"{key}.json"

        data = {
            "claim": claim,
            "context": context[:100],
            "result": result,
            "timestamp": datetime.now().isoformat(),
        }
        cache_file.write_text(json.dumps(data, indent=2))


class LLMVerifier:
    """LLM 验证器

    支持两种模式：
    1. 独立模式：配置 API key
    2. Agent 模式：传入 llm_call 函数，使用 agent 内置 LLM
    """

    def __init__(self, config: L5TestConfig, llm_call: Optional[Callable] = None):
        self.config = config
        self.llm_call = llm_call
        self.cache = (
            ClaimCache(Path(config.cache_dir), config.cache_ttl_days)
            if config.cache_enabled
            else None
        )

    def is_available(self) -> bool:
        if self.llm_call is not None:
            return True
        return self.config.llm.is_available()

    def verify_claim(self, claim: str, context: str) -> Dict:
        if self.cache:
            cached = self.cache.get(claim, context)
            if cached:
                return cached

        if not self.is_available():
            return {
                "verified": None,
                "reason": "LLM not available",
                "model": self.config.llm.model,
            }

        if self.llm_call:
            prompt = f"""验证断言是否正确：

断言：{claim}

上下文：{context}

判断：断言是否与上下文一致且准确？

回答格式：
verified: true/false
reason: 简短说明"""
            try:
                response = self.llm_call(prompt)
                result = {
                    "verified": "true" in response.lower() if response else None,
                    "reason": response or "No response",
                    "model": "agent_builtin",
                }
                if self.cache:
                    self.cache.set(claim, context, result)
                return result
            except Exception as e:
                return {
                    "verified": None,
                    "reason": f"LLM call failed: {e}",
                    "model": "agent_builtin",
                }

        return {
            "verified": None,
            "reason": "LLM verification deferred",
            "model": self.config.llm.model,
        }

    def detect_contradiction(self, page_a: str, page_b: str, topic: str) -> Dict:
        if not self.is_available():
            return {"has_contradiction": None, "reason": "LLM not available"}

        if self.llm_call:
            prompt = f"""检测页面间矛盾：

主题：{topic}

页面A：{page_a[:500]}

页面B：{page_b[:500]}

判断：是否存在矛盾？

回答格式：
has_contradiction: true/false
description: 简短说明"""
            try:
                response = self.llm_call(prompt)
                return {
                    "has_contradiction": "true" in response.lower()
                    if response
                    else None,
                    "description": response or "No response",
                    "topic": topic,
                }
            except Exception as e:
                return {"has_contradiction": None, "reason": f"LLM call failed: {e}"}

        return {"has_contradiction": None, "reason": "Contradiction detection deferred"}

    def evaluate_answer(self, question: str, expected: str, actual: str) -> Dict:
        if not self.is_available():
            return {"passed": None, "reason": "LLM not available"}

        if self.llm_call:
            prompt = f"""评估答案：

问题：{question}

期望：{expected}

实际：{actual}

判断：实际答案是否与期望语义一致？

回答格式：
passed: true/false
reason: 简短说明"""
            try:
                response = self.llm_call(prompt)
                return {
                    "passed": "true" in response.lower() if response else None,
                    "reason": response or "No response",
                }
            except Exception as e:
                return {"passed": None, "reason": f"LLM call failed: {e}"}

        return {"passed": None, "reason": "Answer evaluation deferred"}


def sample_pages(pages: List[Path], config: L5TestConfig) -> List[Path]:
    import random

    n = min(config.max_pages_per_run, int(len(pages) * config.sample_rate))
    return random.sample(pages, n) if n < len(pages) else pages[:n]


def extract_claims(content: str, max_claims: int = 3) -> List[str]:
    claims = []
    pattern = re.compile(
        r"([^。\n]+)\s*\((EXTRACTED|INFERRED|AMBIGUOUS)(?:,\s*[\d.]+)?\)"
    )
    for match in pattern.finditer(content):
        claim = match.group(1).strip()
        if len(claim) > 10:
            claims.append(claim)
    return claims[:max_claims]


DEFAULT_CONFIG = L5TestConfig()

AGENT_BUILTIN_CONFIG = L5TestConfig(
    llm=LLMConfig(provider=LLMProvider.AGENT_BUILTIN, model="agent_builtin"),
    sample_rate=0.15,
    max_pages_per_run=5,
)


def create_verifier_for_agent(llm_call: Callable) -> LLMVerifier:
    """为 agent 创建验证器（使用 agent 内置 LLM）

    Args:
        llm_call: Agent 的 LLM 调用函数，接受 prompt 返回 response

    Example:
        verifier = create_verifier_for_agent(my_llm_function)
        result = verifier.verify_claim("ecutwfc 默认值是 50 Ry", context)
    """
    return LLMVerifier(AGENT_BUILTIN_CONFIG, llm_call=llm_call)
