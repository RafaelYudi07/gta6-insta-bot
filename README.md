# 🌴 GTA VI Fan Bot: Instagram automatizado com IA

Bot em Python que mantém uma **página de fã (não oficial)** de GTA VI no Instagram:

1. **Coleta notícias** de fontes públicas (RSS e API oficial do Reddit) e **remove duplicadas**.
2. Usa **IA (Claude, da Anthropic)** para escrever a legenda em português, com hashtags.
3. Gera um **card de imagem original** com Pillow (sem arte nem logo da Rockstar).
4. **Publica no horário agendado** pela **API oficial do Instagram (Graph API)**.
5. Um servidor **FastAPI** recebe webhooks e **responde comentários e DMs com IA**, usando uma pequena base de conhecimento (FAQ).

> Somente APIs oficiais: nada de scraping do Instagram nem login automatizado, que violam os termos de uso e derrubam contas.

![Exemplo de card gerado](docs/exemplo-card.jpg)

## Arquitetura

```
             ┌────────────┐   ┌──────────────┐
 RSS ───────►│ collectors │──►│ storage      │  SQLite + dedupe
 Reddit API ►│ (filtro de │   │ (URL + título│  (URL normalizada e
             │  palavras) │   │  parecido)   │   similaridade de título)
             └────────────┘   └──────┬───────┘
                                     │ fila de notícias
                     APScheduler ────▼────────────────┐
                     (10h e 19h)  pipeline.post_next  │
                                     │                │
                       ai.py (Claude, saída estruturada em Pydantic)
                                     │
                       image_card.py (Pillow, 1080x1350 JPEG)
                                     │
                       instagram.py ─► POST /media ─► POST /media_publish

 Instagram ──webhook──► FastAPI /webhook ─► valida assinatura HMAC
                                          ─► faq.py (busca as entradas mais parecidas)
                                          ─► Claude responde ─► /replies ou /messages
```

| Pasta/arquivo | O que faz |
|---|---|
| `src/gta6bot/collectors/` | Coleta RSS (`feedparser`) e Reddit (OAuth "application only") |
| `src/gta6bot/storage.py` | SQLite, deduplicação e idempotência dos webhooks |
| `src/gta6bot/ai.py` | Prompts e chamadas à API do Claude (`messages.parse` com modelo Pydantic) |
| `src/gta6bot/image_card.py` | Gera o card visual |
| `src/gta6bot/instagram.py` | Cliente da Graph API: publicar, responder comentário, enviar DM, renovar token |
| `src/gta6bot/webhook.py` | FastAPI: verificação do webhook, assinatura, respostas em segundo plano, `/media` |
| `src/gta6bot/pipeline.py` | Orquestra coleta → legenda → card → publicação |
| `data/faq.yaml` | Base de conhecimento editável das respostas automáticas |

**Stack:** Python 3.11+, FastAPI, Pydantic, APScheduler, httpx, Pillow, SQLite, Anthropic SDK, pytest, ruff, GitHub Actions, Docker.

## Como rodar localmente

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env               # preencha as chaves
export PYTHONPATH=src              # Windows (PowerShell): $env:PYTHONPATH="src"

python -m gta6bot collect          # busca notícias e enfileira
python -m gta6bot post             # gera legenda + card (com DRY_RUN=true não publica)
python -m gta6bot serve --with-scheduler   # webhook + agendador no mesmo processo
pytest -q                          # 18 testes, sem precisar de chaves
```

Com `DRY_RUN=true` (padrão) o bot só gera o card em `data/cards/` e mostra a legenda no log. Revise alguns posts antes de mudar para `false`.

## Configuração da conta (passos que você faz manualmente)

1. **Conta profissional:** crie um Instagram novo só para a página e mude para **conta profissional** (Configurações → Tipo de conta e ferramentas → Mudar para conta profissional → *Criador de conteúdo*).
2. **Conta de desenvolvedor da Meta:** entre em <https://developers.facebook.com> com seu Facebook e ative a conta de desenvolvedor.
3. **Criar o app:** *Meus apps → Criar app*, caso de uso **"Gerenciar mensagens e conteúdo no Instagram"** (API do Instagram com login do Instagram, que **não exige Página do Facebook**).
4. **Adicionar a conta:** em *API do Instagram → Configuração*, adicione a conta da página como **testadora** (aceite o convite no app do Instagram em Configurações → Apps e sites) e clique em **Gerar token**. Esse é o `IG_ACCESS_TOKEN` (vale 60 dias; renove com `python -m gta6bot refresh-token`).
5. **Permissões usadas:** `instagram_business_basic`, `instagram_business_content_publish`, `instagram_business_manage_comments`, `instagram_business_manage_messages`.
6. **ID da conta:** `curl "https://graph.instagram.com/v23.0/me?fields=user_id,username&access_token=SEU_TOKEN"` e coloque o `user_id` em `IG_USER_ID`.
7. **Webhook:** publique o servidor numa URL **HTTPS** (Render, Railway, Fly.io ou um túnel como ngrok para testar). No painel: URL de callback `https://SEU_DOMINIO/webhook`, token de verificação igual ao `WEBHOOK_VERIFY_TOKEN`, e assine os campos **comments** e **messages**. A **Chave secreta do app** (Configurações → Básico) vai em `META_APP_SECRET`.
8. **DMs:** no app do Instagram, em Configurações → Mensagens, ative **"Permitir acesso às mensagens"** para ferramentas conectadas.
9. **Modo do app:** em modo *Desenvolvimento* o bot só interage com contas testadoras. Para responder ao público, coloque o app em modo *Ativo*; algumas permissões pedem **Análise do app** (App Review) com vídeo mostrando o uso.
10. **Reddit (opcional):** crie um app tipo *script* em <https://www.reddit.com/prefs/apps> e preencha `REDDIT_CLIENT_ID` / `REDDIT_CLIENT_SECRET`.
11. **Claude:** gere uma chave em <https://platform.claude.com> e coloque em `ANTHROPIC_API_KEY`.

> Os nomes de menus da Meta mudam com frequência. Se algo estiver diferente, procure por "Instagram API with Instagram Login" na documentação oficial.

## Deploy

O `Dockerfile` roda servidor + agendador num processo só. A API do Instagram baixa a imagem de `PUBLIC_BASE_URL/media/<arquivo>.jpg`, então esse endereço precisa ser público e HTTPS. Use um disco persistente para `data/` (banco e cards).

## Limites e cuidados

- Instagram: legenda de até 2.200 caracteres e 30 hashtags (o código corta), limite diário de publicações por API, e DM só pode ser respondida até 24h depois da mensagem do usuário.
- A IA recebe ordens para **não inventar fatos** e para recusar vazamentos; mesmo assim, revise o `data/faq.yaml` (entradas com `ATUALIZE` são ignoradas até você preencher).
- **Aviso legal:** página de fã sem vínculo com a Rockstar Games ou a Take-Two. GTA e Grand Theft Auto são marcas dos seus donos. O bot não usa artes, logos, trailers nem conteúdo vazado.

## Próximos passos (ideias)

- Painel web para aprovar posts antes de publicar.
- Carrossel e Reels gerados automaticamente.
- Métricas de alcance via Insights API salvas no banco.
