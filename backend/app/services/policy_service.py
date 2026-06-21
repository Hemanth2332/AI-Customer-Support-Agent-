from pathlib import Path

from app.config import get_settings


class PolicyService:
    def __init__(self) -> None:
        self.settings = get_settings()

    def load_policy(self) -> str:
        path = Path(self.settings.policy_path)
        return path.read_text(encoding="utf-8")

    def extract_rules(self) -> list[str]:
        lines = self.load_policy().splitlines()
        return [line[2:].strip() for line in lines if line.startswith("- ")]
