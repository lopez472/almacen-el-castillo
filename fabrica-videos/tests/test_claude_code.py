"""Prueba del conector ClaudeCode con un ejecutable `claude` simulado."""
from __future__ import annotations

import json
import os
import stat
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fabrica.config import ErrorFabrica, cargar_config  # noqa: E402
from fabrica.llm import Claude, ClaudeCode, crear_claude  # noqa: E402

SIMULADOR = r'''#!/usr/bin/env python3
import json, os, sys
args = sys.argv[1:]
open(os.environ["REGISTRO"], "a").write(json.dumps({"args": args, "api": os.environ.get("ANTHROPIC_API_KEY"), "cwd": os.getcwd()}) + "\n")
if "--json-schema" in args:
    print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "result": "",
                      "structured_output": {"ok": True}, "total_cost_usd": 0.01,
                      "usage": {"input_tokens": 10, "output_tokens": 5}}))
else:
    print(json.dumps({"type": "result", "is_error": False, "result": "hola desde claude"}))
'''


@pytest.fixture
def simulador(tmp_path, monkeypatch):
    b = tmp_path / "bin"
    b.mkdir()
    exe = b / "claude"
    exe.write_text(SIMULADOR)
    exe.chmod(exe.stat().st_mode | stat.S_IEXEC)
    monkeypatch.setenv("PATH", f"{b}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setenv("CLAUDE_CODE_OAUTH_TOKEN", "token-de-prueba")
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    reg = tmp_path / "registro.jsonl"
    monkeypatch.setenv("REGISTRO", str(reg))
    return reg


def test_json_con_esquema_e_imagenes(simulador):
    cc = ClaudeCode("opus")
    esquema = {"type": "object", "properties": {"ok": {"type": "boolean"}}, "required": ["ok"],
               "additionalProperties": False}
    assert cc.json("sistema", "mensaje", esquema, imagenes=[("image/png", b"\x89PNG....")]) == {"ok": True}
    llamada = json.loads(simulador.read_text().splitlines()[-1])
    a = llamada["args"]
    assert a[0] == "-p" and "--output-format" in a and a[a.index("--output-format") + 1] == "json"
    assert json.loads(a[a.index("--json-schema") + 1]) == esquema
    assert a[a.index("--model") + 1] == "opus"
    assert a[a.index("--allowedTools") + 1] == "Read"
    assert "portada_1.png" in a[1] and Path(llamada["cwd"], "portada_1.png").exists()
    assert cc.uso["llamadas"] == 1 and cc.uso["input_tokens"] == 10


def test_texto_y_api_key_no_se_filtra(simulador, monkeypatch):
    cc = ClaudeCode()
    monkeypatch.setenv("ANTHROPIC_API_KEY", "")
    assert cc.texto("hola") == "hola desde claude"
    assert json.loads(simulador.read_text().splitlines()[-1])["api"] is None


def test_elegir_motor(simulador, monkeypatch):
    cfg = cargar_config()
    assert isinstance(crear_claude(cfg), ClaudeCode)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-prueba")
    assert isinstance(crear_claude(cfg), Claude)
    monkeypatch.delenv("ANTHROPIC_API_KEY")
    monkeypatch.delenv("CLAUDE_CODE_OAUTH_TOKEN")
    with pytest.raises(ErrorFabrica):
        crear_claude(cfg)
