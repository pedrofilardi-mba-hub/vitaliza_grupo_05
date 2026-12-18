# API da Vitaliza: como outros sistemas usam o modelo

A API entrega a outros sistemas (o CRM, o disparador de WhatsApp, um painel) o mesmo resultado que o app mostra: para cada assinante ativo em 30/09/2026, **o risco de sair, o que fazer e o que dizer**.

Ela não está publicada: roda na máquina de quem a liga. Para publicar, basta subir o mesmo código num servidor (ver o fim deste guia).

## Como as peças se ligam

```
dados/processados/  ──►  src/servico.py  ──►  app/app.py   (pessoas: a tela de consulta)
(nota, régua,            (as regras,     └──►  api/main.py  (sistemas: JSON pela rede)
 personas, textos)        num lugar só)
```

O app e a API chamam o mesmo `src/servico.py`. Por isso, os dois nunca dão respostas diferentes para o mesmo assinante.

## Como testar (para o professor)

São 4 passos, em cerca de 5 minutos, no PowerShell. Não precisa dos dados brutos do case: a tabela que a API lê já vem no repositório.

**1. Baixar e instalar**

```powershell
git clone https://github.com/pedrofilardi-mba-hub/vitaliza_grupo_05.git
cd vitaliza_grupo_05
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
```

**2. Criar a chave de acesso.** A API não atende sem chave. Este comando sorteia uma chave e a grava no `.env`, que fica fora do git:

```powershell
.venv\Scripts\python.exe -c "import secrets; k=secrets.token_urlsafe(32); open('.env','w').write('VITALIZA_API_CHAVE='+k+'\n'); print(k)"
```

Ele também mostra a chave na tela. Copie, porque ela será usada no passo 4.

**3. Ligar a API**

```powershell
.venv\Scripts\uvicorn.exe api.main:app --port 8000
```

**4. Testar.** Abra http://localhost:8000/docs no navegador. Clique em **Authorize**, cole a chave e confirme. Depois, em qualquer endereço, use **Try it out** e **Execute**. Por exemplo, em `GET /assinantes/{user_id}`, use `u_03eea801`.

Para ver a segurança funcionando, pule o Authorize: a resposta será `401`, que significa chave ausente ou inválida.

Pelo PowerShell, sem o navegador:

```powershell
$h = @{ "X-API-Key" = "COLE-A-CHAVE-AQUI" }
Invoke-RestMethod "http://localhost:8000/assinantes?caminho=whatsapp&limite=5" -Headers $h | ConvertTo-Json -Depth 4
```

O único endereço que não funciona sem configuração extra é o que pede texto novo à IA (`POST /mensagem-nova`). Ele precisa de uma chave da Anthropic no `.env` (`ANTHROPIC_API_KEY=...`). Sem ela, responde `503`, e todo o resto funciona.

## Ligar a API (no dia a dia)

Com o `.env` já criado (modelo em `.env.exemplo`), na raiz do projeto:

```powershell
.venv\Scripts\uvicorn.exe api.main:app --port 8000
```

Depois, abra http://localhost:8000/docs. Essa página é gerada sozinha a partir do código: lista cada endereço, o que ele recebe e o que devolve.

O mesmo contrato está em arquivo, no formato padrão OpenAPI: `docs/api_openapi.json`. É esse arquivo que a equipe de outro sistema usa para se conectar.

## Os endereços

| Método e endereço | Para quê | Exemplo de uso |
|---|---|---|
| `GET /saude` | Saber se a API está no ar | Monitoramento |
| `GET /resumo` | Quantos assinantes em cada caminho e persona | Painel da diretoria |
| `GET /assinantes?caminho=whatsapp&limite=100` | Lista por ordem de risco, com filtro | O CRM monta a lista do disparo de WhatsApp |
| `GET /assinantes/{user_id}` | Ficha completa: risco, perfil, ação e mensagem | O atendimento abre o cliente e vê o que fazer |
| `GET /assinantes/{user_id}/mensagem?canal=push` | Só o texto aprovado de um canal | O disparador pega o texto de cada pessoa |
| `POST /assinantes/{user_id}/mensagem-nova` | A IA escreve 2 textos novos, já revisados | Renovar os textos; custa cerca de R$ 0,40 e leva cerca de 1 minuto |

Os caminhos possíveis são `whatsapp`, `push_email`, `nao_acordar`, `recuperacao`, `recuperacao_nao_acordar` e `sai_antes`. As personas são `novato`, `atleta`, `rua_leve`, `casa` e `parados`.

## Exemplo: a ficha de um assinante

```powershell
Invoke-RestMethod http://localhost:8000/assinantes/u_03eea801 -Headers @{ "X-API-Key" = "SUA-CHAVE" } | ConvertTo-Json -Depth 5
```

Resposta (resumida):

```json
{
  "user_id": "u_03eea801",
  "data_base": "2026-09-30",
  "risco": {"nota": 0.7293, "posicao": 3, "total_com_nota": 12503, "nota_corte": 0.2673, "acima_do_corte": true},
  "perfil": {"persona": "atleta", "plano": "mensal", "semanas_de_casa": 12, "tipo_treino_favorito": "corrida"},
  "acao": {"caminho": "whatsapp", "resumo": "Mandar WhatsApp", "decisoes": ["D-069", "D-072"],
           "canais": ["whatsapp", "push", "email"]},
  "mensagem": {"canal": "whatsapp", "origem": "aprovada_rodada_2", "variante": "B",
               "texto": "6 semanas, uma meta de treinos por semana e um plano feito para você, [nome]. ..."}
}
```

Quem está no "não acordar" volta com `"mensagem": null` e `"canais": []`. Se um sistema pedir a mensagem dessa pessoa mesmo assim, a API recusa com o erro 422. É uma trava para que nenhum sistema mande mensagem a quem a régua mandou deixar quieto (D-061).

## Respostas de erro

| Código | Quando |
|---|---|
| 401 | Falta a chave de acesso, ou ela está errada |
| 503 | O servidor está sem `VITALIZA_API_CHAVE` configurada (a API não tem modo aberto) |
| 404 | O `user_id` não está entre os 14.753 ativos de 30/09 |
| 422 | Parâmetro inválido (ex.: `canal=sms`), ou canal que a ação do assinante não usa |
| 503 | Pediram texto novo, mas o servidor está sem a chave da Anthropic |

## Segurança e dados pessoais

A API segue cinco boas práticas de acesso:

| Prática | Como está feito | Por que importa |
|---|---|---|
| Chave obrigatória | Toda chamada, menos `/saude`, precisa do cabeçalho `X-API-Key`. Sem a chave configurada no servidor, a API recusa tudo (`503`): não existe modo aberto | Ninguém consulta o risco de um cliente sem autorização |
| Chave fora do código | A chave fica no `.env`, que não vai para o GitHub. No repositório vai só o modelo, `.env.exemplo`, sem valor | Se o código vazar, a chave não vaza junto |
| Chave forte e sorteada | Gerada com `secrets.token_urlsafe(32)`, ou seja, 43 caracteres aleatórios | Não dá para adivinhar |
| Comparação segura | `secrets.compare_digest`, que leva o mesmo tempo com a chave certa ou errada | Impede descobrir a chave medindo o tempo de resposta |
| `/saude` aberta | Só diz "ok" e a data da base, sem nenhum dado de cliente | O monitoramento checa se a API está no ar sem precisar da chave |

- **Dados pessoais.** A API não devolve e-mail, data de nascimento, idade nem nome. O `[nome]` no texto é preenchido pelo CRM na hora do envio. Um teste automático confere isso.
- **IA.** A IA recebe só a persona, o canal e os nomes dos campos. A nota de risco nunca vai para ela. Pedir texto novo, que custa dinheiro, também exige a chave.
- **Na publicação.** Usar sempre HTTPS, para a chave não viajar aberta, e uma chave diferente para cada sistema que se conecta (CRM, disparador). Assim dá para cortar o acesso de um sem afetar os outros.

## Testes

```powershell
.venv\Scripts\python.exe -m pytest tests
```

São 11 testes, que não chamam a IA (não custam nada). Eles conferem:
- os números da régua: 14.753 assinantes, dos quais 1.500 no WhatsApp;
- a ordem de risco da lista;
- a trava do "não acordar";
- a chave de acesso: sem chave e com chave errada não entra, e sem chave configurada a API não atende;
- a ausência de dados pessoais nas respostas.

## Para publicar (quando o grupo decidir)

1. Subir o repositório num servidor com Python 3.12 (ex.: uma máquina na nuvem ou um serviço como Render ou Railway).
2. Instalar as bibliotecas com `pip install -r requirements.txt`.
3. Definir `VITALIZA_API_CHAVE` e `ANTHROPIC_API_KEY` como variáveis do servidor, nunca no código.
4. Rodar `uvicorn api.main:app --host 0.0.0.0 --port 8000` atrás de HTTPS.
5. Atualizar a base: hoje a API lê o retrato de 30/09/2026. Em produção, um processo diário refaria a nota e a régua antes de a API responder.
