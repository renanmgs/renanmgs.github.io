# Regras deste repositório

Site e blog (Design Notes) publicados pelo GitHub Pages a partir da `main`. Tudo que é commitado
fica público.

## Blog

- Como escrever e publicar um post: `tools/blog/README.md`.
- Rascunhos ficam em `blog/posts/rascunhos/`, que não vai para o Git.

## Animações dos artigos

Toda análise de jogo usa animações no mesmo formato simples: círculos com um rosto desenhado no
meio, em loop, com uma legenda curta por passo. O visual tem que ser igual em todos os artigos.

- Siga a seção "Animações" de `tools/blog/README.md`.
- Use as cores, os personagens e a classe `Scene` de `tools/blog/art.py`. Não copie nem redesenhe
  essas peças em outro lugar. Personagem novo entra em `art.py`, no mesmo traço.
- Exemplo completo: `tools/blog/make_poe2_monk_art.py`.
- As animações são feitas depois que o texto está aprovado e traduzido.
