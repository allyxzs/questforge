# Changelog — QuestForge

Todas as mudanças relevantes deste projeto são registradas aqui, em pt-BR.
O formato segue a ideia do [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/)
e o versionamento semântico. Sem datas inventadas: o README não registra a
data de lançamento da versão atual.

## [Não publicado]

### Acessibilidade

- Foco visível ao navegar pelo teclado: contorno de 3 px na cor de destaque
  do projeto (`:focus-visible` em botões, links e campos), para deixar claro
  qual controle está focado.

## [1.0.0]

Versão atual publicada (número no selo do `README.md`). Recursos conforme
descrito no `README.md`:

- Editor de missões e quests para jogos em arquivo único (`index.html`),
  HTML + CSS + JS puro, zero dependências e pt-BR.
- Cada quest tem nome, descrição, NPC que entrega, tipo de objetivo (coletar,
  derrotar, falar, explorar ou entregar), meta, recompensas (XP, ouro, item e
  desbloqueio), pré-requisito, dificuldade e status.
- Status automático (disponível, bloqueada, em andamento ou concluída),
  lista com filtros por status e tipo, e criar/editar/excluir/duplicar quests.
- Cadeia de quests com aviso de ciclo e de quest órfã.
- Modo Jogar / Simulação: avançar o objetivo, completar ao atingir a meta e
  receber a recompensa; quest bloqueada só libera com o pré-requisito concluído.
- 5 personagens (Lia, Yume, Tatsuya, Lari e o Narrador) com retratos
  desenhados por código.
- Vários conjuntos com biblioteca e autosave no navegador (`localStorage`).
- Exportar/importar JSON no formato próprio do QuestForge, com validação
  (JSON inválido ou de outro app é rejeitado sem alterar nada).
- Conjunto de exemplo genérico "A Semente de Elarien", com 3 quests encadeadas
  (não faz parte da história canônica do Lia Adventure).
