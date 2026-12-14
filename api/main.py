"""API da Vitaliza: o mesmo sistema do app, para outros sistemas (CRM, disparador).

Rodar, da raiz do projeto (fica só na máquina; não está publicada):
    .venv\\Scripts\\uvicorn.exe api.main:app --port 8000
Documentação interativa, gerada sozinha: http://localhost:8000/docs
Contrato em arquivo (OpenAPI): docs/api_openapi.json. Guia: docs/api.md.

Segurança: toda chamada (menos /saude) precisa do cabeçalho X-API-Key com a
chave definida em VITALIZA_API_CHAVE, no .env (fora do git; modelo em .env.exemplo).
Sem a chave configurada, a API não atende: não existe modo aberto.
"""
import os
import secrets
import sys
from pathlib import Path
from typing import Literal, Optional

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Query, Security
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, Field

RAIZ = Path(__file__).resolve().parents[1]
load_dotenv(RAIZ / ".env")
sys.path.insert(0, str(RAIZ / "src"))
import servico  # noqa: E402

Canal = Literal["whatsapp", "push", "email"]
Caminho = Literal["whatsapp", "push_email", "nao_acordar", "recuperacao", "recuperacao_nao_acordar", "sai_antes"]
Persona = Literal["novato", "atleta", "rua_leve", "casa", "parados"]


# ---------- formatos de resposta (viram o contrato em /docs) ----------

class Risco(BaseModel):
    nota: Optional[float] = Field(None, description="Chance de desligar a renovação em 60 dias (0 a 1). Vazio para quem já desligou.", examples=[0.7293])
    posicao: Optional[int] = Field(None, description="Posição no ranking de risco (1 = maior).", examples=[3])
    total_com_nota: int = Field(description="Quantos assinantes têm nota.", examples=[12503])
    nota_corte: float = Field(description="Nota a partir da qual entra no WhatsApp (D-069).", examples=[0.2673])
    acima_do_corte: Optional[bool] = None
    explicacao: str


class Perfil(BaseModel):
    persona: Optional[Persona] = None
    persona_nome: str
    plano: Literal["mensal", "anual"]
    semanas_de_casa: Optional[int] = None
    tipo_treino_favorito: Optional[str] = Field(None, description="Mais frequente nos 90 dias até o corte.")
    treinos_ultimas_4_semanas: Optional[int] = None
    treinos_4_semanas_antes: Optional[int] = None
    dias_desde_ultimo_treino: Optional[int] = Field(None, description="Vazio se nunca treinou.")


class Acao(BaseModel):
    caminho: Caminho
    titulo: str
    resumo: str = Field(description="A ação em poucas palavras, para listas e painéis.")
    motivo: str
    decisoes: list[str] = Field(description="Decisões do grupo que sustentam a regra (DECISOES.md).")
    nivel: Literal["alto", "medio", "nao_contatar", "recuperacao", "nenhuma"]
    canais: list[Canal] = Field(description="Canais em que recebe a mensagem do desafio. Vazio: sem mensagem.")


class Mensagem(BaseModel):
    canal: Canal
    origem: Literal["aprovada_rodada_2", "texto_fixo_crm"]
    variante: Optional[str] = Field(None, description="A ou B; sempre a mesma para a mesma pessoa.")
    titulo: Optional[str] = Field(None, description="Título do push ou assunto do e-mail.")
    texto: Optional[str] = None
    angulo: Optional[str] = None
    observacao: str


class Ficha(BaseModel):
    user_id: str = Field(examples=["u_03eea801"])
    data_base: str = Field(examples=["2026-09-30"])
    risco: Risco
    perfil: Perfil
    acao: Acao
    mensagem: Optional[Mensagem] = Field(None, description="Mensagem no primeiro canal da ação. Vazio se não recebe mensagem.")


class ItemLista(BaseModel):
    user_id: str
    nota: Optional[float] = None
    posicao: Optional[int] = None
    persona: Optional[Persona] = None
    plano: str
    caminho: Caminho


class Lista(BaseModel):
    total: int
    pagina: int
    limite: int
    itens: list[ItemLista]


class Resumo(BaseModel):
    data_base: str
    assinantes: int
    nota_corte: float
    por_caminho: dict[str, int]
    por_persona: dict[str, int]


class VarianteNova(BaseModel):
    variante: str
    aprovada: bool = Field(description="Aprovada pelo revisor automático. Reprovada não vai ao cliente.")
    titulo: Optional[str] = None
    texto: str
    angulo: Optional[str] = None
    notas: dict[str, Optional[int]] = Field(description="Notas do revisor de 1 a 5.")
    problemas: list[str]
    alertas_automaticos: list[str]


class MensagemNova(BaseModel):
    user_id: str
    canal: Canal
    custo_reais: float
    variantes: list[VarianteNova]
    observacao: str


class PedidoMensagemNova(BaseModel):
    canal: Optional[Canal] = Field(None, description="Se vazio, usa o primeiro canal da ação.")


# ---------- segurança ----------

_cabecalho = APIKeyHeader(name="X-API-Key", auto_error=False, description="Chave definida em VITALIZA_API_CHAVE.")


def checar_chave(chave: Optional[str] = Security(_cabecalho)):
    """Boa prática: a chave fica fora do código (no .env), é comparada em tempo constante
    e a API não tem modo aberto. Sem chave configurada no servidor, nada é atendido."""
    esperada = os.environ.get("VITALIZA_API_CHAVE")
    if not esperada:
        raise HTTPException(503, "O servidor está sem VITALIZA_API_CHAVE no .env: a API não atende sem chave. Veja docs/api.md.")
    if not (chave and secrets.compare_digest(chave.encode(), esperada.encode())):
        raise HTTPException(401, "Chave ausente ou inválida no cabeçalho X-API-Key.", headers={"WWW-Authenticate": "APIKey"})


# ---------- a API ----------

app = FastAPI(
    title="API Vitaliza · risco, ação e mensagem",
    version="1.0.0",
    description=(
        "Para cada assinante pagante ativo em 30/09/2026: a **nota de risco** do modelo de churn, "
        "a **ação** da régua e a **mensagem** para a persona. É o mesmo sistema do app (`app/app.py`), "
        "pelo mesmo código (`src/servico.py`).\n\n"
        "Uso típico: o CRM chama `GET /assinantes?caminho=whatsapp` para montar a lista do disparo e "
        "`GET /assinantes/{user_id}` para pegar o texto de cada pessoa.\n\n"
        "**Acesso:** toda chamada, menos `/saude`, precisa do cabeçalho `X-API-Key`. Nesta página, clique em **Authorize** e cole a chave.\n\n"
        "**Dados pessoais:** a API não devolve e-mail, data de nascimento nem nome. O `[nome]` é inserido pelo CRM no disparo."),
)

protegida = [Depends(checar_chave)]


def _assinante(user_id):
    try:
        return servico.consultar(user_id)
    except servico.NaoEncontrado:
        raise HTTPException(404, f"{user_id} não está entre os pagantes ativos de 30/09/2026.")


@app.get("/saude", tags=["sistema"], summary="A API está no ar?")
def saude():
    return {"status": "ok", "data_base": servico.DATA_BASE}


@app.get("/resumo", dependencies=protegida, response_model=Resumo, tags=["base"], summary="Quantos assinantes em cada caminho e persona")
def resumo():
    return servico.resumo()


@app.get("/assinantes", dependencies=protegida, response_model=Lista, tags=["base"], summary="Lista de assinantes por ordem de risco")
def listar(caminho: Optional[Caminho] = Query(None, description="Filtra por caminho da régua."),
           persona: Optional[Persona] = Query(None),
           limite: int = Query(50, ge=1, le=1000), pagina: int = Query(1, ge=1)):
    return servico.listar(caminho, persona, limite, pagina)


@app.get("/assinantes/{user_id}", dependencies=protegida, response_model=Ficha, tags=["assinante"],
         summary="Ficha de um assinante: risco, perfil, ação e mensagem")
def ficha(user_id: str):
    return _assinante(user_id)


@app.get("/assinantes/{user_id}/mensagem", dependencies=protegida, response_model=Mensagem, tags=["assinante"],
         summary="Mensagem aprovada para um canal")
def mensagem(user_id: str, canal: Optional[Canal] = Query(None, description="Se vazio, o primeiro canal da ação.")):
    _assinante(user_id)
    try:
        return servico.mensagem(user_id, canal)
    except servico.SemMensagem as e:
        raise HTTPException(422, f"Sem mensagem: {e}.")


@app.post("/assinantes/{user_id}/mensagem-nova", dependencies=protegida, response_model=MensagemNova, tags=["assinante"],
          summary="Pede à IA 2 textos novos, já revisados (custa cerca de R$ 0,40)",
          description="Redator e revisor Claude Opus 5.5 (D-074). Leva cerca de 1 minuto. "
                      "A IA recebe só a persona, o canal e os nomes dos campos; nunca a nota, o e-mail, a idade ou dado de saúde. "
                      "Precisa de ANTHROPIC_API_KEY no servidor.")
def mensagem_nova(user_id: str, pedido: PedidoMensagemNova = PedidoMensagemNova()):
    _assinante(user_id)
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise HTTPException(503, "O servidor está sem ANTHROPIC_API_KEY: não dá para gerar texto novo.")
    try:
        return servico.gerar_mensagem(user_id, pedido.canal)
    except servico.SemMensagem as e:
        raise HTTPException(422, f"Sem mensagem: {e}.")
