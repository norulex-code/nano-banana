# Guia de prompts para o Nano Banana

## Índice
1. Princípios
2. Proporção por destino
3. Modelos de prompt por modo (gerar, editar, combinar)
4. Texto dentro da imagem
5. Marca e redes sociais
6. Quando o resultado não agrada

## 1. Princípios

- **Narre a cena.** "Uma xícara de café fumegando sobre uma mesa de madeira rústica, luz da manhã entrando pela janela à esquerda, fundo desfocado" rende muito mais que "café, madeira, manhã, bokeh".
- **Seja específico no que importa**: sujeito, ação, ambiente, estilo (foto, aquarela, 3D, flat, isométrico…), luz, lente/enquadramento (close, plano aberto, vista de cima, 85mm), paleta, clima.
- **Diga o propósito.** "Para a capa de um e-book sobre finanças pessoais" ajuda o modelo a acertar composição e tom.
- **Prefira o positivo.** Em vez de "sem carros", diga "rua vazia, deserta".
- **Uma mudança por vez** ao iterar uma edição.

## 2. Proporção por destino

### Instagram

| Destino | `-a` | `-s` | Pasta | Como compor |
|---|---|---|---|---|
| Feed (post único) | 4:5 | 2K | `instagram-feed/` | formato que ocupa mais tela no feed; o grid do perfil mostra o centro em 3:4, então não deixe o essencial nas bordas de cima e de baixo |
| Carrossel | 4:5 | 2K | `instagram-carrossel/` | gere cada slide com o mesmo estilo e paleta; passe o slide 1 com `-i` nos seguintes ("mesmo estilo visual da imagem 1") e numere os arquivos `01.png`, `02.png`… |
| Stories | 9:16 | 2K | `instagram-story/` | deixe livres os ~14% de cima (nome e barra de progresso) e os ~20% de baixo (campo de resposta); texto e produto no meio |
| Reels (capa) | 9:16 | 2K | `instagram-reels/` | o perfil mostra a capa cortada em 3:4 ao centro; título grande no meio |
| Foto de perfil | 1:1 | 1K | `instagram-perfil/` | aparece num círculo pequeno: um elemento só, centralizado, sem texto pequeno |

### Sites

| Destino | `-a` | `-s` | Pasta | Como compor |
|---|---|---|---|---|
| Banner principal (hero) | 16:9 (ou 21:9 em telas largas) | 2K | `site-hero/` | deixe espaço vazio de um lado (ou embaixo) para o título e o botão que o site coloca por cima; em geral sem texto na imagem |
| Capa de post de blog | 16:9 | 2K | `site-blog/` | assunto claro, pode ter título curto |
| Imagem de compartilhamento (link no WhatsApp/redes, "og:image") | 16:9 | 1K | `site-og/` | o padrão é 1200×630 (≈1,91:1): gere em 16:9 e mantenha o essencial no centro, porque as bordas de cima e de baixo serão cortadas; título grande e legível em miniatura |
| Foto de produto (loja) | 1:1 (ou 4:5) | 2K | `site-produto/` | fundo limpo e consistente entre produtos; para catálogo, mantenha a mesma luz e ângulo |
| Ícone / logo | 1:1 | 1K | `site-logo/` | fundo liso, formas simples, legível em tamanho pequeno |

### Outros

| Destino | `-a` | `-s` |
|---|---|---|
| Thumbnail YouTube, slide | 16:9 | 2K |
| Capa de LinkedIn / cabeçalho largo | 21:9 | 2K |
| Post LinkedIn | 4:5 ou 1:1 | 2K |
| TikTok / wallpaper de celular | 9:16 | 2K |
| Pôster, capa de livro | 2:3 ou 3:4 | 4K |
| Impressão | a do formato físico | 4K (use `pro`) |

Inclua a orientação de composição no próprio prompt, por exemplo: "deixe o terço superior e o inferior livres de texto, para uso em stories".

## 3. Modelos de prompt por modo

**Gerar (fotorrealista)**
> Fotografia [tipo de plano] de [sujeito], [ação], em [ambiente]. Luz [descrição], câmera [lente/ângulo]. Clima [x]. Paleta [y].

**Gerar (ilustração / logo)**
> Logo minimalista para "[nome]", uma [tipo de empresa]. Símbolo: [ideia]. Estilo flat, traços limpos, [cores]. Fundo branco liso. O nome "[nome]" em tipografia sans-serif moderna abaixo do símbolo.

**Editar** — diga o que muda e o que fica:
> Na imagem, troque o fundo por [novo fundo]. Mantenha a pessoa, a pose, a roupa e a iluminação do rosto exatamente iguais.

Exemplos úteis: remover objeto ("remova a pessoa ao fundo à direita, preenchendo com a calçada"), restaurar ("restaure esta foto antiga: remova riscos e manchas, aumente a nitidez, colorize com tons naturais"), mudar estilo ("transforme em ilustração estilo aquarela mantendo a composição").

**Combinar várias imagens** — referencie pela ordem:
> Coloque o produto da imagem 1 sobre a mesa da imagem 2, com sombra e reflexo coerentes com a luz da cena. Mantenha o rótulo do produto legível e idêntico.

Para personagem consistente: passe a imagem do personagem em todas as chamadas e diga "o mesmo personagem da imagem 1, agora [nova cena]".

## 4. Texto dentro da imagem

- Coloque o texto exato **entre aspas** e diga onde fica e com qual estilo: `com o título "Black Friday -50%" em letras grandes amarelas, centralizado no topo`.
- Textos curtos saem melhor (até ~6 palavras por bloco). Para muito texto, gere a arte sem texto e sugira adicionar depois.
- Para títulos curtos o `nb3` acerta bem, inclusive acentos. Para muito texto ou texto pequeno, use o `pro`.
- Sempre confira a imagem: erros de letras ainda acontecem. Se houver, itere com `-i` na própria imagem: "corrija o texto para exatamente \"Promoção\"".

## 5. Marca e redes sociais

Antes de gerar, junte (pergunte só o que não dá para deduzir): nome da marca, cores (hex se houver), tom (sério, divertido, premium), público e a mensagem principal. Se o usuário tiver logo, passe-o com `-i` e diga "inclua o logo da imagem 1 no canto inferior direito, sem alterá-lo".

Modelo para post:
> Post de Instagram para [marca], [segmento]. Mensagem: "[texto principal]". [Descrição visual]. Paleta: [cores]. Estilo [x], com bastante espaço negativo, composição limpa e legível no celular.

Gere 2–3 variações (`-n 3`) quando o usuário estiver explorando ideias.

## 6. Quando o resultado não agrada

- **Ignorou um detalhe** → mova o detalhe para o começo do prompt e seja mais concreto.
- **Edição mudou coisas demais** → liste explicitamente o que deve permanecer idêntico.
- **Sem imagem (exit 2)** → leia `text`; geralmente é recusa por política. Reformule sem o elemento problemático.
- **Proporção errada** → confirme que passou `-a`; alguns modelos antigos (`v1`) ignoram `-s`.
- **Erro de tamanho/`image_size`** → rode sem `-s`.
