from dataclasses import dataclass
@dataclass
class AgentConfig:
    max_steps: int = 5
    max_retries: int = 2
    retry_delay_seconds: float = 0.1
    log_file: str = "logs/agent_events.jsonl"
