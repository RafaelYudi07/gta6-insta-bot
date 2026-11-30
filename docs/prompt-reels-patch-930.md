Contexto: você está no repositório `gta6-insta-bot` (página de fã NÃO oficial de GTA VI). Hoje os posts são cards de imagem (Pillow, 1080x1350) com legenda feita pelo Claude e publicados pela Graph API. Quero um REELS NARRADO sobre o patch 930.087.001 de GTA VI, no mesmo estilo editorial do post de referência (título curto em caixa alta, texto direto, tom jornalístico gamer, PT-BR).

## Entregáveis
1. Roteiro de narração (30 a 45 s, ~90 a 110 palavras), com gancho nos primeiros 2 s.
2. Decupagem cena a cena: tempo, texto na tela (máx. 6 palavras por tela), o que aparece no fundo.
3. Legenda do post + hashtags (#GTA6 #GTAVI #PS5 #XboxSeriesX e outras relevantes).
4. Implementação no código, seguindo a arquitetura atual:
   - `src/gta6bot/reels.py`: gerar os quadros 1080x1920 (9:16) reaproveitando o visual do `image_card.py`, gerar a narração por TTS em voz PT-BR e montar o MP4 (H.264 + AAC, 30 fps) com ffmpeg/moviepy. Legendas queimadas no vídeo (muita gente assiste sem som).
   - `instagram.py`: publicar com `media_type=REELS` + `video_url`, aguardar o `status_code` do container ficar `FINISHED` antes do `media_publish`.
   - Comando de CLI novo (`python -m gta6bot reel ...`) e testes em `tests/` com a API mockada.
   - Me diga qual TTS você escolheu e se ele precisa de chave nova no `.env.example`.

## Regras
- Sem arte, logo, trailer ou screenshot da Rockstar: só visual original (fundo com gradiente estilo Vice City, tipografia, ícones genéricos). Deixe claro que é página de fã não oficial.
- Não invente correção. Use só os fatos abaixo; o que não estiver confirmado, deixe de fora. Antes de publicar, confira na página oficial de suporte da Rockstar (support.rockstargames.com) e ajuste se algo divergir.
- Cite "segundo as notas da Rockstar" na narração, e as fontes na legenda ou no primeiro comentário.

## Fatos apurados (patch 930.087.001, 30/11/2026, PS5 e Xbox Series X|S)
- Lançado na manhã de segunda (30); cerca de 1,1 GB no PS5; atualização só de correções (sem conteúdo novo).
- Liberação gradual: ~33% dos usuários da PSN no início, segundo a conta PlayStation Game Size.
- Mais de 100 correções (Sportskeeda fala em 117 itens; use "mais de 100").
- História: bloqueios de progresso em todos os capítulos; missões principais que não apareciam; missões opcionais travadas.
  - "Catering Truck" aparecendo duplicada e impossível de concluir (reiniciar o jogo agora resolve).
  - Troca de personagem que parava de funcionar depois de "Missing Tourists" (Capítulo 3).
  - Marcador de "It's a Date" sumindo do mapa.
- Estabilidade: crashes, tela preta, áudio faltando ou dessincronizado, aviso falso de "não foi possível salvar automaticamente".
- Desempenho: taxa de quadros errada no Xbox Series X|S ao retomar o jogo (Quick Resume).
- Mundo: clima travado ou mudando rápido demais; horário que não avançava no Capítulo 2; NPCs em caiaques em velocidade absurda; peixes flutuando acima da água.
- Gráficos: texturas, sombras, LOD, colisões, limites do mapa.
- Jogabilidade: GPS dando instruções antecipadas; Jason perdendo a bolsa com as roupas da Lucia; juros das contas BuckMe que não eram pagos; parceiro batendo o carro e não procurando cobertura; ajustes no sistema de procurado.
- Loja: conteúdo da Ultimate Edition que não aparecia.

## Fontes
- Game Informer: https://gameinformer.com/2026/11/30/grand-theft-auto-vi-new-update-fixes-visual-bugs-framerate-issues-dynamic-weather
- Insider Gaming: https://insider-gaming.com/gta-6-patch-notes-today-update/
- Shacknews: https://www.shacknews.com/article/151506/gta-6-title-update-patch-notes-11-30-26
- Dot Esports: https://dotesports.com/gta/news/gta-6-title-update-930-087-001
- KeenGamer: https://www.keengamer.com/articles/news/gta-6-title-update-930-087-001-fixes-progress-blockers-and-missing-story-missions/
- Sportskeeda: https://tech.sportskeeda.com/gaming-news/all-bugs-glitches-fixed-gta-6-930-087-001-update-november-30-2026-did-rockstar-fix-graphics
- Oficial (conferir): https://support.rockstargames.com

## Roteiro base (pode melhorar, mantendo os fatos)
[0-3s] TELA: "GTA VI ATUALIZOU" | VOZ: "GTA 6 acabou de receber um patch, e a lista de correções é gigante."
[3-9s] TELA: "PATCH 930.087.001 • 1,1 GB" | VOZ: "A Rockstar liberou hoje a atualização 930.087.001: 1,1 giga no PS5, também no Xbox Series, com mais de 100 correções."
[9-18s] TELA: "MISSÕES DESTRAVADAS" | VOZ: "O foco é a história: missões que não apareciam, Catering Truck duplicada, troca de personagem travada depois de Missing Tourists e o marcador de It's a Date que sumia."
[18-26s] TELA: "ADEUS CRASH E TELA PRETA" | VOZ: "Tem correção de crash, tela preta, áudio fora de sincronia e o falso erro de salvamento automático. No Xbox, o FPS errado depois do Quick Resume também foi corrigido."
[26-36s] TELA: "OS BUGS MAIS BIZARROS" | VOZ: "E os bugs bizarros: caiaques em velocidade absurda, peixes flutuando, clima maluco, Jason perdendo a bolsa com as roupas da Lucia e os juros da BuckMe que não caíam."
[36-42s] TELA: "JÁ BAIXOU?" | VOZ: "A atualização está chegando aos poucos. Já baixou? Comenta aí qual bug te irritava mais."

Primeiro me mostre roteiro, decupagem e legenda para eu aprovar; só depois implemente e gere o vídeo. Não publique nada sem minha confirmação.
