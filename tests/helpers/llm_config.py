"""L5 LLM 配置框架。

定义 LLM 测试的配置接口，支持：
- model 选择
- sample_rate 抽样率
- cache 缓存策略
- cost control 成本控制
"""

import json
import os
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional, Dict, List, Any
from enum import Enum
import hashlib


class LLMProvider(Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    DEEPSEEK = "deepseek"
    LOCAL = "local"


@dataclass
class LLMConfig:
    """LLM 配置"""
    provider: LLMProvider = LLMProvider.OPENAI
    model: str = "gpt-4o-mini"
    api_key_env: str = "OPENAI_API_KEY"
    base_url: Optional[str] = None
    max_tokens: int = 1000
    temperature: float = 0.0
    
    @property
    def api_key(self) -> Optional[str]:
        return os.environ.get(self.api_key_env)
    
    def is_available(self) -> bool:
        """检查 API 是否可用"""
        return self.api_key is not None


@dataclass
class L5TestConfig:
    """L5 知识质量测试配置"""
    
    # LLM 配置
    llm: LLMConfig = field(default_factory=LLMConfig)
    
    # 测试控制
    sample_rate: float = 0.1  # 抽样率 10%
    max_pages_per_run: int = 5  # 每次最多测试 5 页
    max_claims_per_page: int = 3  # 每页最多测试 3 个断言
    
    # 成本控制
    max_tokens_per_run: int = 50000  # 每次运行最大 token
    estimated_cost_limit: float = 0.10  # 成本上限 $0.10
    
    # 缓存
    cache_enabled: bool = True
    cache_dir: str = "tests/data/cache"
    cache_ttl_days: int = 7
    
    # 触发条件
    trigger: str = "weekly"  # 'weekly' | 'release' | 'manual'
    
    # 黄金 QA
    golden_qa_min_entries: int = 15
    golden_qa_accuracy_threshold: float = 0.8
    
    @classmethod
    def from_file(cls, config_path: Path) -> "L5TestConfig":
        """从配置文件加载"""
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
    
    def to_file(self, config_path: Path):
        """保存到配置文件"""
        data = {
            "llm": {
                "provider": self.llm.provider.value,
                "model": self.llm.model,
                "api_key_env": self.llm.api_key_env,
                "base_url": self.llm.base_url,
                "max_tokens": self.llm.max_tokens,
                "temperature": self.llm.temperature,
            },
            "sample_rate": self.sample_rate,
            "max_pages_per_run": self.max_pages_per_run,
            "max_claims_per_page": self.max_claims_per_page,
            "max_tokens_per_run": self.max_tokens_per_run,
            "estimated_cost_limit": self.estimated_cost_limit,
            "cache_enabled": self.cache_enabled,
            "cache_dir": self.cache_dir,
            "cache_ttl_days": self.cache_ttl_days,
            "trigger": self.trigger,
            "golden_qa_min_entries": self.golden_qa_min_entries,
            "golden_qa_accuracy_threshold": self.golden_qa_accuracy_threshold,
        }
        
        config_path.write_text(json.dumps(data, indent=2))


class ClaimCache:
    """断言验证缓存"""
    
    def __init__(self, cache_dir: Path, ttl_days: int = 7):
        self.cache_dir = cache_dir
        self.ttl_days = ttl_days
        self.cache_dir.mkdir(parents=True, exist_ok=True)
    
    def _get_cache_key(self, claim: str, context: str) -> str:
        """生成缓存 key"""
        content = f"{claim}:{context}"
        return hashlib.sha256(content.encode()).hexdigest()[:16]
    
    def get(self, claim: str, context: str) -> Optional[Dict]:
        """获取缓存结果"""
        key = self._get_cache_key(claim, context)
        cache_file = self.cache_dir / f"{key}.json"
        
        if not cache_file.exists():
            return None
        
        try:
            data = json.loads(cache_file.read_text())
            
            # 检查 TTL
            from datetime import datetime, timedelta
            cached_time = datetime.fromisoformat(data.get("timestamp", ""))
            if datetime.now() - cached_time > timedelta(days=self.ttl_days):
                return None
            
            return data.get("result")
        except (json.JSONDecodeError, ValueError):
            return None
    
    def set(self, claim: str, context: str, result: Dict):
        """设置缓存"""
        from datetime import datetime
        
        key = self._get_cache_key(claim, context)
        cache_file = self.cache_dir / f"{key}.json"
        
        data = {
            "claim": claim,
            "context": context[:100],  # 只保留前 100 字符
            "result": result,
            "timestamp": datetime.now().isoformat(),
        }
        
        cache_file.write_text(json.dumps(data, indent=2))


class LLMVerifier:
    """LLM 验证器接口"""
    
    def __init__(self, config: L5TestConfig):
        self.config = config
        self.cache = ClaimCache(
            Path(config.cache_dir),
            config.cache_ttl_days
        ) if config.cache_enabled else None
    
    def verify_claim(self, claim: str, context: str) -> Dict:
        """验证断言"""
        # 检查缓存
        if self.cache:
            cached = self.cache.get(claim, context)
            if cached:
                return cached
        
        # 检查 LLM 是否可用
        if not self.config.llm.is_available():
            return {
                "verified": None,
                "reason": "LLM API key not available",
                "model": self.config.llm.model,
            }
        
        # TODO: 实际调用 LLM API
        # 这里是占位实现，返回未验证状态
        result = {
            "verified": None,
            "reason": "LLM verification not implemented (deferred)",
            "model": self.config.llm.model,
            "claim": claim,
        }
        
        # 缓存结果
        if self.cache:
            self.cache.set(claim, context, result)
        
        return result
    
    def detect_contradiction(self, page_a: str, page_b: str, topic: str) -> Dict:
        """检测页面间矛盾"""
        if not self.config.llm.is_available():
            return {
                "has_contradiction": None,
                "reason": "LLM API key not available",
            }
        
        # TODO: 实际调用 LLM API
        return {
            "has_contradiction": None,
            "reason": "Contradiction detection not implemented (deferred)",
            "pages": [page_a, page_b],
            "topic": topic,
        }
    
    def evaluate_answer(self, question: str, expected: str, actual: str) -> Dict:
        """评估答案"""
        if not self.config.llm.is_available():
            return {
                "passed": None,
                "reason": "LLM API key not available",
            }
        
        # TODO: 实际调用 LLM API
        return {
            "passed": None,
            "reason": "Answer evaluation not implemented (deferred)",
            "question": question,
        }


def sample_pages(pages: List[Path], config: L5TestConfig) -> List[Path]:
    """抽样页面"""
    import random
    
    n = min(config.max_pages_per_run, int(len(pages) * config.sample_rate))
    return random.sample(pages, n) if n < len(pages) else pages[:n]


def extract_claims(content: str, max_claims: int = 3) -> List[str]:
    """提取页面中的关键断言"""
    claims = []
    
    # 提取带置信度标注的断言
    pattern = re.compile(r'([^。\n]+)\s*\((EXTRACTED|INFERRED|AMBIGUOUS)(?:,\s*[\d.]+)?\)')
    
    for match in pattern.finditer(content):
        claim = match.group(1).strip()
        if len(claim) > 10:  # 忽略太短的断言
            claims.append(claim)
    
    return claims[:max_claims]


# 预定义配置模板
DEFAULT_CONFIG = L5TestConfig()

LOW_COST_CONFIG = L5TestConfig(
    llm=LLMConfig(model="gpt-4o-mini"),
    sample_rate=0.05,
    max_pages_per_run=3,
    max_claims_per_page=2,
    max_tokens_per_run=20000,
    estimated_cost_limit=0.03,
)

COMPREHENSIVE_CONFIG = L5TestConfig(
    llm=LLMConfig(model="gpt-4o-mini"),
    sample_rate=0.2,
    max_pages_per_run=10,
    max_claims_per_page=5,
    max_tokens_per_run=100000,
    estimated_cost_limit=0.20,
)


import re