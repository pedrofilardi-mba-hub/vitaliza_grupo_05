"""Testes da API (sem chamar a IA, que custa). Rodar: .venv\\Scripts\\python.exe -m pytest tests"""
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from api.main import app  # noqa: E402

CHAVE = "chave-de-teste"
cli = TestClient(app, headers={"X-API-Key": CHAVE})  # o cliente de teste manda a chave em toda chamada
anonimo = TestClient(app)
PROIBIDOS = {"email", "e_mail", "data_nascimento", "nascimento", "nome", "idade"}


@pytest.fixture(autouse=True)
def chave_no_servidor(monkeypatch):
    monkeypatch.setenv("VITALIZA_API_CHAVE", CHAVE)


def chaves(d):
    """Todos os nomes de campo de uma resposta, em qualquer nível."""
    if isinstance(d, dict):
        for k, v in d.items():
            yield k
            yield from chaves(v)
    elif isinstance(d, list):
        for v in d:
            yield from chaves(v)


def test_saude():
    assert cli.get("/saude").json()["status"] == "ok"


def test_resumo_bate_com_a_regua():
    r = cli.get("/resumo").json()
    assert r["assinantes"] == 14753
    assert r["por_caminho"]["whatsapp"] == 1500
    assert sum(r["por_caminho"].values()) == 14753


def test_ficha_de_quem_recebe_whatsapp():
    f = cli.get("/assinantes/u_03eea801").json()
    assert f["acao"]["caminho"] == "whatsapp"
    assert f["risco"]["acima_do_corte"] is True
    assert f["mensagem"]["canal"] == "whatsapp"
    assert "{" not in f["mensagem"]["texto"]  # todos os campos preenchidos
    assert not PROIBIDOS & set(chaves(f))  # nenhum dado pessoal sai pela API


def test_lista_em_ordem_de_risco():
    itens = cli.get("/assinantes", params={"caminho": "whatsapp", "limite": 20}).json()["itens"]
    notas = [i["nota"] for i in itens]
    assert notas == sorted(notas, reverse=True) and len(itens) == 20


def test_quem_nao_deve_ser_acordado_nao_tem_mensagem():
    uid = cli.get("/assinantes", params={"caminho": "nao_acordar", "limite": 1}).json()["itens"][0]["user_id"]
    assert cli.get(f"/assinantes/{uid}").json()["mensagem"] is None
    assert cli.get(f"/assinantes/{uid}/mensagem").status_code == 422


def test_push_email_nao_tem_whatsapp():
    uid = cli.get("/assinantes", params={"caminho": "push_email", "limite": 1}).json()["itens"][0]["user_id"]
    assert cli.get(f"/assinantes/{uid}/mensagem", params={"canal": "push"}).status_code == 200
    assert cli.get(f"/assinantes/{uid}/mensagem", params={"canal": "whatsapp"}).status_code == 422


def test_assinante_inexistente():
    assert cli.get("/assinantes/u_nao_existe").status_code == 404


def test_canal_invalido():
    assert cli.get("/assinantes/u_03eea801/mensagem", params={"canal": "sms"}).status_code == 422


def test_sem_chave_ou_com_chave_errada_nao_entra():
    assert anonimo.get("/assinantes/u_03eea801").status_code == 401
    assert anonimo.get("/assinantes/u_03eea801", headers={"X-API-Key": "errada"}).status_code == 401
    assert anonimo.post("/assinantes/u_03eea801/mensagem-nova").status_code == 401  # a IA, que custa, também fica fechada


def test_saude_fica_aberta_para_monitoramento():
    assert anonimo.get("/saude").status_code == 200


def test_servidor_sem_chave_configurada_nao_atende(monkeypatch):
    monkeypatch.delenv("VITALIZA_API_CHAVE")
    assert cli.get("/resumo").status_code == 503  # não existe modo aberto
