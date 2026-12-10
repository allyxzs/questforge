# 🗺️ QuestForge — Editor de missões e quests para jogos

![CI](https://github.com/allyxzs/questforge/actions/workflows/ci.yml/badge.svg) ![HTML](https://img.shields.io/badge/HTML-5-orange) ![CSS](https://img.shields.io/badge/CSS-3-blue) ![JS](https://img.shields.io/badge/JS-puro-yellow) ![zero dependências](https://img.shields.io/badge/dependências-zero-brightgreen) ![pt-BR](https://img.shields.io/badge/idioma-pt--BR-green) ![arquivo único](https://img.shields.io/badge/arquivo_único-index.html-blueviolet) ![versão](https://img.shields.io/badge/versão-1.0.0-blue) ![MIT](https://img.shields.io/badge/licença-MIT-green)

Crie as missões do seu jogo direto no navegador — quests com objetivos, recompensas e pré-requisitos em cadeia — e simule o progresso na hora, como se estivesse jogando. Sem instalar nada, sem servidor.

![Demonstração](assets/demo.gif)

## ✨ O que ele faz

- **Editor de quests** — cada quest tem nome, descrição, quem entrega (NPC), tipo de objetivo (coletar item, derrotar inimigos, falar com NPC, explorar lugar, entregar item), quantidade/meta, recompensas (XP, ouro, item e desbloqueio), pré-requisito, dificuldade e status.
- **Status automático** — disponível, bloqueada (pré-requisito não concluído), em andamento ou concluída, calculado a partir da cadeia e do progresso da simulação.
- **Lista com filtros** — filtre as quests por status e por tipo; crie, edite, exclua e duplique quests.
- **Cadeia de quests** — veja qual quest desbloqueia qual, com aviso de **ciclo** (A desbloqueia B que desbloqueia A) e de **quest órfã** (sem entregador ou com pré-requisito inalcançável).
- **Modo Jogar / Simulação** — escolha uma quest disponível, avance o objetivo com o botão ＋1 ou clicando na barra de progresso, complete ao atingir a meta e receba a recompensa (XP e ouro acumulados, itens ganhos). Quest bloqueada só libera quando o pré-requisito é concluído.
- **5 personagens** — Lia, Yume, Tatsuya, Lari e o Narrador, com retratos desenhados por código no estilo pixel art da Lia.
- **Vários conjuntos** — salve quantas listas de quests quiser com nome, duplique ou exclua; tudo com autosave no navegador.
- **Biblioteca de conjuntos** — guarde conjuntos com nome e carregue quando quiser.
- **Exportar / importar** — JSON no formato próprio do QuestForge (`{app, version, name, quests}`) com validação: JSON inválido ou de outro app é rejeitado sem alterar nada.
- **Conjunto de exemplo** — "A Semente de Elarien": 3 quests genéricas encadeadas (colher sementes → afastar besouros → entregar a semente), só para mostrar como a cadeia funciona. É um exemplo genérico, não faz parte da história canônica do Lia Adventure.

## 🚀 Como usar

1. Abra o site (ou o `index.html` direto no navegador — não precisa de servidor)
2. O conjunto de exemplo já abre pronto — clique em **▶ Jogar / Simular** e avance a primeira quest
3. No editor, clique numa quest para editar nome, NPC, objetivo, meta, recompensas e pré-requisito; crie novas com **＋ Nova quest**
4. Salve o conjunto na biblioteca e exporte em JSON quando quiser guardar

![Editor com o conjunto de exemplo](assets/print-editor.png)
![Modo Jogar com o progresso da quest](assets/print-jogar.png)

## ⌨️ Atalhos

| Tecla / ação | O que faz |
|---|---|
| Clique em ＋1 progresso | Avançar o objetivo em 1 |
| Clique na barra de progresso | Avançar o objetivo em 1 |
| Clique numa quest (simulação) | Selecionar a quest para simular |
| Clique numa quest (editor) | Selecionar a quest para editar |

## 🛠️ Como funciona

- **Arquivo único** (`index.html`), HTML + CSS + JS puro, **zero dependências**
- Cada conjunto é uma lista de quests: `nome`, `desc`, `npc`, `type` (coletar/derrotar/falar/explorar/entregar), `goal` (meta), `xp`, `gold`, `item`, `unlock`, `prereq` (id da quest anterior ou `null`) e `diff` (fácil/média/difícil/épica)
- O status é derivado: concluída se o progresso chegou à meta e foi completada; bloqueada se o pré-requisito não foi concluído; em andamento se já tem progresso; disponível se não tem nada disso
- O ciclo é detectado seguindo a cadeia de pré-requisitos; a quest órfã é a que tem NPC inválido, pré-requisito inexistente ou cadeia que nunca chega numa quest inicial
- O JSON exportado tem o formato próprio do QuestForge: `{app, version, name, counter, quests, progress, totals}`
- Os retratos são desenhados por código num canvas 16×16 (base de rosto por personagem); a Lia usa o mesmo mapa 16×16 do PaletteForge/PixelForge
- Conjuntos, biblioteca e autosave vivem em `localStorage` (`questforge_sets_v1`, `questforge_current_v1` e `questforge_library_v1`)
- Nada é enviado para servidor nenhum — tudo acontece no seu navegador

## ✅ Verificação

Testado com Playwright + headless Chromium, **35/35 verificações, zero erros de JS**:

- conjunto de exemplo abre com 3 quests (q1 disponível, q2 e q3 bloqueadas) e estatísticas certas;
- mascote Lia desenhado (166 pixels opacos) e galeria com os 5 personagens;
- criar/editar/excluir/duplicar quest; filtros por status e por tipo;
- cadeia mostra quem desbloqueia quem; ciclo detectado e avisado, e some ao remover o pré-requisito; quest órfã avisada;
- simulação: quest bloqueada não abre; progresso avança com o botão e com o clique na barra; completar soma a recompensa (50 XP + 20 ouro) e desbloqueia a próxima quest; reiniciar progresso zera tudo;
- export JSON válido (download real); JSON de outro app e texto que não é JSON rejeitados sem alterar nada; import de JSON válido cria o conjunto;
- biblioteca salva e sobrevive a reload; autosave sobrevive a reload; novo conjunto criado;
- layout sem overflow horizontal em 390 px de largura.

Prints e GIF acima são capturas reais do app rodando.

## ⚠️ Limites honestos

- O JSON é o **formato próprio do QuestForge** — não é o formato de uma engine específica (Godot, Unity, RPG Maker); para usar numa engine é preciso converter.
- Os dados vivem **só nesse navegador** (localStorage) — trocar de navegador ou limpar os dados apaga tudo. Use o JSON para guardar.
- O grafo de cadeia é uma **visualização simples em lista**, não um editor visual de nós — os pré-requisitos são escolhidos num menu.
- A simulação é **local e de um jogador só**: sem multiplayer, sem servidor e sem salvar o progresso na nuvem.
- Os retratos são **desenhos em código**, não os sprites originais da Lia — servem para visualizar a quest, não para usar no jogo.
- O conjunto de exemplo é genérico e não faz parte da história canônica do Lia Adventure.

## 💜 Feito com

QuestForge é parte da família Forge — feito para o fluxo de pixel art e música do Lia Adventure, junto com o [BeatForge](https://allyxzs.github.io/beatforge/) (beat maker), o [PixelForge](https://allyxzs.github.io/pixelforge/) (editor de pixel art), o [PaletteForge](https://allyxzs.github.io/paletteforge/) (extrator de paletas), o [TileForge](https://allyxzs.github.io/tileforge/) (mapas em tiles), o [SfxForge](https://allyxzs.github.io/sfxforge/) (efeitos sonoros), o [StoryForge](https://allyxzs.github.io/storyforge/) (diálogos e histórias) e o [AnimForge](https://allyxzs.github.io/animforge/) (animações de sprites).

Feito com ♥ e JavaScript puro — suas quests nunca saem do seu navegador.
