"""scripts/setup_dev_env.py: refusals and the seed safety check. No network, works in a temp folder."""

import importlib.util
import re
from pathlib import Path

import pytest

from launchkit import config, run_all

REPO = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("setup_dev_env", REPO / "scripts" / "setup_dev_env.py")
setup_dev_env = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(setup_dev_env)

EXAMPLE = (REPO / ".env.example").read_text(encoding="utf-8")


def _folder(tmp_path, readme="# LaunchKit\n\nNo agents here.\n"):
    (tmp_path / ".env.example").write_text(EXAMPLE, encoding="utf-8")
    (tmp_path / "README.md").write_text(readme, encoding="utf-8")
    return tmp_path


def _answers(*values):
    it = iter(values)
    return lambda prompt: next(it, "")


def test_addresses_reuse_run_all_and_match_the_readme(monkeypatch):
    seeds = {name: f"test-seed-{i}" for i, name in enumerate(setup_dev_env.SEED_NAMES)}
    addresses = setup_dev_env.addresses_for(seeds)
    assert list(addresses) == list(config.PORTS)
    for name, value in seeds.items():
        monkeypatch.setenv(name, value)
    assert addresses == run_all.addresses()  # same code as `run_all --addresses`
    readme = f"| `brand` | x | `{addresses['brand']}` |\nhttps://agentverse.ai/agents/details/agent1qzzz/profile"
    assert setup_dev_env.matches(addresses, readme) == [("brand", addresses["brand"])]
    assert setup_dev_env.matches(addresses, "| `brand` | no address |") == []


def test_addresses_for_leaves_the_environment_alone(monkeypatch):
    monkeypatch.delenv("BRAND_SEED", raising=False)
    setup_dev_env.addresses_for({name: "x" for name in setup_dev_env.SEED_NAMES})
    assert "BRAND_SEED" not in __import__("os").environ


def test_refuses_an_existing_env(tmp_path):
    folder = _folder(tmp_path)
    (folder / ".env").write_text("KEEP=me\n", encoding="utf-8")
    with pytest.raises(SystemExit) as exc:
        setup_dev_env.setup(folder, ask=_answers(), say=lambda *a: None)
    assert exc.value.code and "--force" in exc.value.message
    assert (folder / ".env").read_text(encoding="utf-8") == "KEEP=me\n"
    assert not (folder / ".env.bak").exists()


def test_force_backs_up_first(tmp_path):
    folder = _folder(tmp_path)
    (folder / ".env").write_text("KEEP=me\n", encoding="utf-8")
    setup_dev_env.setup(folder, force=True, ask=_answers(), say=lambda *a: None)
    assert (folder / ".env.bak").read_text(encoding="utf-8") == "KEEP=me\n"
    assert "LIVE_MODE=false" in (folder / ".env").read_text(encoding="utf-8")


def test_refuses_a_live_stripe_key_and_never_prints_values(tmp_path):
    folder = _folder(tmp_path)
    said = []
    live, test_secret, publishable = "sk_live_" + "a" * 24, "sk_test_" + "b" * 24, "pk_test_" + "c" * 24
    # ASI1 key, then a live secret key (refused, asked again), then a test one, then the publishable key.
    setup_dev_env.setup(folder, ask=_answers("asi-key-123", live, test_secret, publishable, "", ""),
                        say=lambda *a: said.append(" ".join(map(str, a))))
    env = (folder / ".env").read_text(encoding="utf-8")
    assert f"STRIPE_SECRET_KEY={test_secret}" in env and live not in env
    assert any("Only Stripe TEST keys" in line for line in said)
    output = "\n".join(said)
    for value in ("asi-key-123", live, test_secret, publishable):
        assert value not in output


def test_writes_fresh_seeds_keeps_comments_and_forces_test_mode(tmp_path):
    folder = _folder(tmp_path)
    example = EXAMPLE.replace("LIVE_MODE=false", "LIVE_MODE=true")
    (folder / ".env.example").write_text(example, encoding="utf-8")
    said = []
    setup_dev_env.setup(folder, ask=_answers(), say=lambda *a: said.append(" ".join(map(str, a))))
    env = (folder / ".env").read_text(encoding="utf-8")
    assert "LIVE_MODE=false" in env and "LIVE_MODE=true" not in env
    seeds = re.findall(r"^[A-Z_]+_SEED=([0-9a-f]{64})$", env, re.M)
    assert len(seeds) == 8 and len(set(seeds)) == 8
    assert all(seed not in "\n".join(said) for seed in seeds)
    assert [l for l in env.splitlines() if l.startswith("#")] == [l for l in example.splitlines() if l.startswith("#")]


def test_deletes_env_when_a_seed_is_a_submission_seed(tmp_path):
    fixed = "f" * 64
    taken = setup_dev_env.addresses_for({name: fixed for name in setup_dev_env.SEED_NAMES})["orchestrator"]
    folder = _folder(tmp_path, readme=f"## Agents\n| `orchestrator` | `{taken}` |\n")
    with pytest.raises(SystemExit) as exc:
        setup_dev_env.setup(folder, ask=_answers(), say=lambda *a: None, make_seed=lambda: fixed)
    assert exc.value.code
    assert "orchestrator" in exc.value.message and setup_dev_env.REFUSAL in exc.value.message
    assert not (folder / ".env").exists()


def test_real_readme_lists_the_eight_submitted_agents():
    assert len(setup_dev_env.submission_addresses((REPO / "README.md").read_text(encoding="utf-8"))) == 8
