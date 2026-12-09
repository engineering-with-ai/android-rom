import enum
import logging
import os
from pathlib import Path

import yaml
from pydantic import BaseModel

ROOT = Path(__file__).parent.parent
CFG_PATH = ROOT / "cfg.yml"


class LogLevel(enum.StrEnum):
    """Logging levels for the application."""

    ERROR = "ERROR"
    WARN = "WARN"
    INFO = "INFO"
    DEBUG = "DEBUG"


class RomConfig(BaseModel):
    """The Lineage build: where it lives, which builder and what it builds."""

    dir: Path
    image: str
    branch: str
    target: str
    variant: str
    with_gms: bool
    memory: str
    memory_swap: str
    jobs: int
    pause: list[str]


class KernelConfig(BaseModel):
    """The emulator kernel build."""

    image: str
    manifest_branch: str
    kernel_use: str


class EmulatorConfig(BaseModel):
    """The boot test's emulator."""

    boot_timeout_s: int


class Config(BaseModel):
    """Everything cfg.yml holds for one environment."""

    log_level: LogLevel
    product: str
    rom: RomConfig
    kernel: KernelConfig
    emulator: EmulatorConfig


class _ConfigMap(BaseModel):
    local: Config
    beta: Config


def load_config() -> Config:
    """Load cfg.yml for the ENV environment (default local)."""
    with open(CFG_PATH) as file:
        config_map = _ConfigMap(**yaml.safe_load(file))
    match os.environ.get("ENV", "local"):
        case "beta":
            return config_map.beta
        case _:
            return config_map.local


def setup_logger(config: Config) -> None:
    """Log at the configured level with timestamps."""
    logging.basicConfig(
        level=config.log_level.value,
        format="%(asctime)s  %(levelname)s: %(message)s",
    )
