"""Run the optional upstream environment checker against both original layouts."""

import sys
from importlib import import_module
from pathlib import Path

from synapse.simulation.env.gym_adapter import make

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".runtime/install/gym-check"))
check_env = import_module("gymnasium.utils.env_checker").check_env

for name in ("switchyard", "foundry"):
    env = make(ROOT, name)
    check_env(env, skip_render_check=True)
    env.close()
    print(name, "passed Gymnasium checks")
