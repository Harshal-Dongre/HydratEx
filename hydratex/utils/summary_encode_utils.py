import hashlib
import json
import logging
from dataclasses import dataclass
from pathlib import Path

from hydratex.utils.logging_utils import LoggerInstanceContext

project_root = Path(__file__).resolve().parent.parent


from hydratex.config.system_conditions import SystemConditions
from hydratex.config.system_config import SystemConfig

logger = logging.getLogger(__name__)


@dataclass
class SimulationSummaryContext:
    full_config_hash: str
    short_config_hash: str
    canonical_string: str
    readable_string: str
    full_summary_path: Path
    relative_path: str


def summary_context_generator(
    sys_config: SystemConfig,
    sys_condition: list[SystemConditions],
    logger_context: LoggerInstanceContext
) -> SimulationSummaryContext:
    """Configuration hash generator for a simulation instance.

    Returns: (config_hash, short_hash, canonical_string, readable_string)
    """

    if len(sys_condition) == 1:
        temp_str = f"{sys_condition[0].temperature:.4f}"
    else:
        temp_str = f"{sys_condition[0].temperature:.4f}K_{sys_condition[-1].temperature:.4f}K"

    config_dict = {"components": tuple(sorted(sys_config.all_guests_codes)),
                   "structure_id": sys_config.hyd_structure.value,
                   "eos_instance": sys_config.eos_config.code,
                   "activity_instance": sys_config.acm_config.code,
                   "temperature": temp_str}

    # Canonical string and JSON
    canonical_string = json.dumps(
        config_dict,
        sort_keys=True,
        separators=(",", ":"),
    )

    config_hash = hashlib.sha256(canonical_string.encode("utf-8")).hexdigest()
    short_hash = config_hash[:14]

    readable_string = "|".join(
        [
            ",".join(sys_config.all_guests_codes),
            sys_config.eos_config.code,
            sys_config.acm_config.code,
            temp_str,
        ]
    )

    full_summary_path, relative_path = generate_json_summary_path(file_id = logger_context.file_stem)

    logger.info(f"Simulation metadata created with the name '{logger_context.file_stem}.json'")

    return SimulationSummaryContext(
        full_config_hash=config_hash,
        short_config_hash=short_hash,
        canonical_string=canonical_string,
        readable_string=readable_string,
        full_summary_path=full_summary_path,
        relative_path=relative_path
    )


def generate_json_summary_path(file_id: str) -> tuple[Path, str]:

    file_name = f"{file_id}.json"

    summary_directory = project_root / "outputs" / "json"
    summary_directory.mkdir(parents=True, exist_ok=True)

    json_file = summary_directory / file_name

    # create empty JSON if not exist
    if not json_file.exists():
        json_file.write_text(json.dumps({}, indent=4))

    json_file_rel_path = json_file.resolve().relative_to(project_root).as_posix()

    return json_file, json_file_rel_path
