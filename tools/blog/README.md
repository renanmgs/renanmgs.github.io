# Design Notes: como escrever um post

O blog fica em `/blog/`. Cada post é um arquivo Markdown em `blog/posts/`, e um script
transforma tudo em páginas HTML no estilo do site. Não precisa instalar nada além do Python.

## Publicar um post novo

1. Crie `blog/posts/AAAA-MM-DD-titulo-curto.md` (o nome vira o link: `blog/titulo-curto/`).
2. Escreva o cabeçalho e o texto (modelo abaixo).
3. Rode na raiz do repositório:

   ```powershell
   python tools/blog/build_blog.py
   ```

4. Abra o site local e confira. Depois faça o commit de `blog/`, `index.html` e das imagens novas.

Para revisar um post antes de publicar, coloque `draft: true` no cabeçalho e rode com
`--drafts`. Rascunho não entra no build normal. **Rode sem `--drafts` antes do commit.**

## Modelo

```markdown
---
title: Título do post
date: 2026-12-11
project: morning-star            # ou pulse-hero, game-analysis (projetos novos: PROJECTS em build_blog.py)
topics: [Game Design, Level Design]
summary: Uma ou duas frases. Aparece no card, na busca e no link compartilhado.
cover: assets/images/projects/imagem.jpg
cover_alt: Descrição da imagem
cover_caption: Legenda opcional da capa.
decision: A decisão, em uma frase.
why: Por que, em uma ou duas frases.
cost: O que custou ou o que ficou de fora.
draft: false
---

Texto do post...
```

`decision`, `why` e `cost` viram o quadro de destaque no topo do post. Os tópicos viram os
filtros da lista: use sempre a mesma grafia (por exemplo `Game Design`, `Systems Design`,
`Level Design`, `Combat Design`, `Art Direction`, `Production`, `Engineering`).

## O Markdown que funciona

- `## Seção` e `### Subseção` (cada `##` entra no índice "In this post" ao lado do texto)
- `**negrito**`, `*itálico*`, `` `código` ``, `[link](https://...)`
- Listas com `-` ou `1.`
- Citação, com autor na última linha começando com `—`:

  ```markdown
  > O que eu disse na época.
  > — Minha nota, 4 de agosto de 2026
  ```

- Imagem sozinha numa linha vira figura; uma linha logo abaixo entre `*` vira a legenda:

  ```markdown
  ![Descrição](assets/images/projects/imagem.jpg)
  *Legenda da imagem.*
  ```

- Caixas de destaque:

  ```markdown
  :::rule Título opcional
  Texto da regra de design.
  :::
  ```

  Tipos: `rule` (regra de design), `number` (números), `cost` (o que custou),
  `lesson` (lição), `note` (observação).

Caminhos de imagem são escritos a partir da raiz do site (`assets/...`); o script ajusta.

## Animações

As análises de jogo explicam as mecânicas com animações simples, sempre no mesmo formato, para
os artigos ficarem consistentes. As peças comuns ficam em `art.py`.

**O visual**

- Vista de cima, com cada personagem num círculo e um rosto de desenho simples no meio.
- Fundo escuro com pontinhos e uma faixa embaixo para a legenda. Tamanho 600 × 330.
- As cores têm sempre o mesmo significado:
  - âmbar: o jogador, o que ele faz e o rastro dele;
  - vermelho: inimigos, vida e perigo;
  - azul: cargas, energia e o que elas ativam;
  - branco: comparação e referência.

**O ritmo**

- Uma ideia por animação, em loop de 8 a 14 segundos.
- De 3 a 6 passos numerados. A legenda fica em inglês, com até umas 40 letras, para ser lida no
  celular. Comparação lado a lado dispensa os números.
- `poster` é o segundo que aparece parado para quem pediu menos movimento no aparelho. Escolha o
  quadro que explica a ideia sozinho.

**No post**

- Só onde o movimento explica melhor que o texto: umas 3 a 5 por artigo.
- Fica logo depois do parágrafo que ela ilustra, com a descrição começando em "Animation:" e uma
  legenda de uma frase.

**Como fazer uma nova**

1. Crie `tools/blog/make_<post>_art.py`, com uma função por animação, usando
   `make_poe2_monk_art.py` de exemplo.
2. Importe tudo de `art.py`: `Scene`, `HERO`, `DOG`, `SHOOTER`, `GRUNT`, `BOSS`, `enemy`, `orbs`,
   `cone_attack`; para jogos de tabuleiro ou de salas, `guest` (jogador com humor), `room`,
   `MANSION`, `KEY`, `TRUNK`. Se faltar um personagem, desenhe em `art.py`, no mesmo traço.
3. Rode o script. Com `--sheet PASTA` ele também gera páginas com quadros parados, para revisar.
4. No post, use como imagem:

   ```markdown
   ![Animation: o que acontece, passo a passo.](assets/images/articles/<post>/<nome>.svg)
   *Uma frase com a ideia.*
   ```

## O que o script gera

- `blog/index.html`: a lista, com filtros por projeto e tópico (`blog/?project=pulse-hero`).
- `blog/<slug>/index.html`: uma página por post.
- Na home (`index.html`), os 3 posts mais recentes, entre os marcadores
  `<!-- BLOG:LATEST:START -->` e `<!-- BLOG:LATEST:END -->`.

Os arquivos gerados não devem ser editados à mão: o próximo build sobrescreve. O visual fica
em `tools/blog/templates/` e `assets/css/blog.css`.
