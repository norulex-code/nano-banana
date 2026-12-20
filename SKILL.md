---
name: nano-banana
description: Gera, edita e combina imagens com o Nano Banana (modelos de imagem do Google Gemini — Nano Banana Pro, Nano Banana 2/3, Flash Image) via API Gemini ou OpenRouter. Use sempre que o usuário pedir para criar, desenhar, gerar ou ilustrar uma imagem, foto, logo, ícone, mockup, banner, thumbnail, post de Instagram (feed, carrossel, stories, reels), imagem para site (banner, hero, blog, produto, og:image), capa ou arte; para editar uma foto (trocar ou remover fundo, tirar objeto, mudar cor, estilo, roupa, iluminação, restaurar foto antiga, colorir); ou para juntar várias imagens (produto em cenário, pessoa em outro lugar, virtual try-on, manter o mesmo personagem em várias cenas). Também quando mencionar "nano banana", "gemini image", "imagen", "gerar imagem com IA" ou "image generation", mesmo sem citar o nome do modelo.
---

# Nano Banana — imagens com Gemini

O Nano Banana é a família de modelos de imagem do Google Gemini. Um único modelo faz três coisas: **gerar** a partir de texto, **editar** uma imagem com instruções em linguagem natural e **combinar** várias imagens de referência (até 14). Ele entende contexto, mantém personagens consistentes e escreve texto legível dentro da imagem — o Pro é o melhor nisso.

Toda chamada passa pelo script `scripts/nano_banana.py` (só biblioteca padrão do Python). Não reescreva a chamada à API: o script já cuida de autenticação, dos dois provedores, das imagens de entrada e de salvar os arquivos.

## Como chamar

```bash
python3 <dir-da-skill>/scripts/nano_banana.py "PROMPT" [opções]
```

| Opção | Uso |
|---|---|
| `-i ARQ` | imagem de entrada (caminho, URL ou data URL). Repita para várias. Com `-i` o pedido vira edição/composição. |
| `-a 16:9` | proporção: 1:1, 2:3, 3:2, 3:4, 4:3, 4:5, 5:4, 9:16, 16:9, 21:9 |
| `-s 2K` | resolução 1K, 2K ou 4K (Pro e modelos 3.x) |
| `-n 3` | variações (uma chamada por variação) |
| `-o saida.png` ou `-o pasta/` | onde salvar; padrão é a pasta atual |
| `-m pro` | modelo (veja abaixo) |
| `-p auto\|gemini\|openrouter` | provedor; `auto` é o padrão |
| `--prompt-file arq.txt` | prompts longos, sem problemas de aspas no shell |
| `--dry-run` | mostra o que seria enviado, sem gastar |

A saída é um JSON com `ok`, `files` (caminhos absolutos), `text` (o que o modelo comentou) e `details`. Código de saída 2 = o modelo respondeu sem imagem (geralmente recusa por política); leia `text` e conte ao usuário.

### Escolher o modelo pelo custo-benefício (`-m`)

Escolha o modelo a cada pedido, em vez de usar sempre o mesmo. A diferença de preço é de quase 4 vezes e, na maioria dos pedidos, a qualidade é parecida.

Custo medido em dez/2026, via OpenRouter, para uma imagem 1K/4:5 (post de cafeteria com título em português):

| Alias | Modelo | Custo/imagem | Resultado no teste |
|---|---|---|---|
| `nb3` (padrão) | Nano Banana 3 | ~US$ 0,037 | ótimo; texto e acentos certos, boa composição |
| `nb2.1` | Nano Banana 2.1 (Flash) | ~US$ 0,037 | ótimo, praticamente igual ao nb3 |
| `lite` | Nano Banana 2 Lite | ~US$ 0,034 | bom; um pouco menos refinado |
| `pro` | Nano Banana Pro (Gemini 3 Pro Image) | ~US$ 0,14 (1K/2K), ~US$ 0,24 (4K) | o melhor em texto denso, raciocínio e fidelidade |
| `flash` | Nano Banana 2 (3.1 Flash) | ~US$ 0,069 | bom, mas custa o dobro do nb3 sem ganho; evite |
| `v1` | Nano Banana original (2.5 Flash) | ~US$ 0,039 | errou acento ("ATÊ"); só por compatibilidade |

Como decidir, a partir do que o usuário pediu:

1. **O usuário nomeou o modelo** ("usa o Pro", "o mais barato") → obedeça.
2. **Use `pro`** só quando a tarefa realmente precisa dele, porque custa cerca de 4× mais:
   - resolução **4K** ou material para impressão;
   - **muito texto** na imagem: infográfico, cardápio, slide, diagrama, mais de ~2 blocos de texto ou texto pequeno;
   - **composição difícil**: várias imagens de referência (3 ou mais), manter a identidade de uma pessoa/produto com precisão, rótulo de produto que precisa ficar idêntico;
   - **peça final importante**, como a arte definitiva de uma campanha, depois de aprovada num modelo barato;
   - o `nb3` já tentou e falhou em algo que o Pro faz melhor (texto errado, detalhe ignorado).
3. **Use `nb3`** (padrão) para quase todo o resto: posts, thumbnails, ilustrações, fotos de produto, edições comuns (trocar fundo, remover objeto, mudar estilo), títulos curtos.
4. **Use `lite`** para volume e exploração: muitas variações (`-n` 4 ou mais), rascunhos de ideia, testes de composição antes da peça final.
5. **Fluxo econômico para peças importantes:** explore com `nb3` ou `lite`. Quando o usuário escolher a direção, gere a final com `pro`, passando a escolhida com `-i` se quiser manter a composição.

Diga em uma linha qual modelo escolheu e por quê ("usei o nb3, ~US$ 0,04; se quiser mais refinamento de texto, gero no Pro por ~US$ 0,14"). A saída do script traz `cost_usd`; informe o custo quando o usuário gerar em lote ou usar o Pro.

Também dá para passar um id completo (`-m google/gemini-3-pro-image`). `--list-models` mostra o mapeamento. Se um modelo novo aparecer, os preços mudarem ou um alias deixar de existir, prefira o mais novo da linha "Nano Banana" com o melhor preço e atualize esta tabela.

### Provedor e chave (quem paga)

- `-p gemini`: cobra na **conta Google AI Studio do usuário** (API Gemini, faturamento do Google Cloud). `-p openrouter`: cobra nos **créditos do OpenRouter**. A assinatura do app Gemini (Google AI Pro etc.) não cobre a API.
- `auto` (padrão) usa a API Gemini se houver `GEMINI_API_KEY` (ou `GOOGLE_API_KEY`); senão usa o OpenRouter.
- Em sessões em nuvem do Claude Code, as chaves costumam estar salvas como **segredos de rede**, que o proxy injeta, e não como variáveis. Aí o `auto` não enxerga a chave do Gemini. Se o ambiente tiver segredo para `generativelanguage.googleapis.com`, passe `-p gemini` explicitamente. O script envia um marcador que o proxy substitui pela chave real.
- **Provedor padrão: OpenRouter.** Use `-p openrouter` (ou o `auto`, que cai nele quando não há `GEMINI_API_KEY`). Use `-p gemini` só se o usuário pedir para cobrar na conta Google. Projetos Google no plano gratuito não geram imagens: se o `-p gemini` der 429 com "free_tier", volte para o OpenRouter e avise. Diga em uma linha qual conta foi cobrada.
- Nunca peça para colar uma chave no chat. Se faltar chave, explique onde obter (aistudio.google.com/apikey, ou openrouter.ai/keys) e que ela deve ir numa variável de ambiente ou num segredo de rede.
- Erro 404 na API Gemini: o id do modelo mudou. O script devolve em `hint` os modelos de imagem disponíveis; repita com `-m <id>`.
- Erro 400 "API key not valid" ou 403: chave errada, ou o projeto não tem a API ou o faturamento ativados.

## Fluxo

1. **Pergunte o projeto e o destino antes de gerar.** O destino define proporção, resolução, onde o texto pode ficar e o modelo. O projeto define marca, cores e tom. Errar qualquer um deles faz a imagem ser refeita e gastar de novo. Pergunte só o que o pedido ainda não deixou claro, tudo numa única pergunta. Use a ferramenta de perguntas com opções, se houver; senão, uma mensagem curta com as opções:
   - **Projeto:** para qual marca, cliente ou projeto é. Ofereça os projetos que você já conhece desta conversa ou das fichas salvas (veja abaixo), mais a opção "pessoal / sem marca".
   - **Destino:**
     - **Instagram:** feed (post único), carrossel, stories, reels (capa) ou foto de perfil
     - **Site:** banner principal (hero), capa de post de blog, imagem de compartilhamento (link no WhatsApp/redes), foto de produto, ícone/logo
     - **Outro:** YouTube, LinkedIn, impressão ou o que o usuário disser

   A tabela em `references/prompting.md` (seção 2) traduz cada destino em `-a`, `-s`, área segura para texto e nome do arquivo. Se o usuário já disse tudo ("story do Grão Dourado anunciando..."), não pergunte; siga. Se ele pedir "várias redes", gere uma versão por formato, recompondo cada uma, em vez de só recortar.

   **Ficha do projeto.** Na primeira vez que um projeto aparecer, pergunte junto o que faltar entre cores, tom e logo (e onde está o arquivo do logo). Salve um `nano-banana-projeto.md` curto na pasta do projeto (ou em `<projeto>/` na pasta atual) com nome, cores, tom, público e caminho do logo. Nas próximas vezes, leia essa ficha e não pergunte de novo. Atualize-a quando o usuário corrigir algo ("nossa cor é mais escura").

   Identifique também o modo (gerar / editar / combinar) e escolha o modelo pela tabela de custo-benefício acima.
2. **Escreva o prompt.** Descreva a cena em frases, não em lista de palavras-chave: sujeito, ação, ambiente, estilo, luz, enquadramento, e o texto exato entre aspas se houver texto na imagem. Para edição, diga o que muda **e o que deve ficar igual**. Leia `references/prompting.md` quando o pedido for de marca/redes, tiver texto na imagem, envolver várias imagens ou o primeiro resultado não agradar.
   - Mantenha o idioma do texto que vai aparecer na imagem (ex.: "Promoção" fica em português). O resto do prompt pode ser em inglês ou português; os dois funcionam.
3. **Rode o script** salvando num lugar que o usuário consiga abrir, organizado por projeto e destino: `-o <projeto>/instagram-story/black-friday.png`, `-o <projeto>/site-hero/home.png`. Assim o material de cada cliente fica separado e fácil de achar.
4. **Mostre o resultado.** Envie/abra a imagem para o usuário (ex.: ferramenta de enviar arquivos, se houver) e olhe você mesmo a imagem com a ferramenta de leitura de arquivos antes de dizer que ficou boa — confira texto escrito, mãos, proporção e se a edição preservou o resto.
5. **Itere.** Para ajustes, use a imagem gerada como `-i` e peça só a mudança ("deixe o céu mais alaranjado, mantenha todo o resto"). Isso preserva o que já estava bom, ao contrário de gerar tudo de novo.

## Cuidados

- Imagens geradas pelo Gemini levam marca d'água invisível SynthID; não prometa remover.
- O modelo recusa conteúdo sexual, violência explícita, e pode recusar pessoas reais identificáveis ou marcas registradas. Se recusar, explique e ofereça uma alternativa (personagem fictício, estilo genérico).
- Não use a skill para falsificar documentos, fotos de pessoas reais em situações enganosas ou logotipos de terceiros para se passar por eles.
- Custo: veja a tabela de modelos. Avise antes de gerar lotes grandes (mais de ~8 imagens) ou várias imagens no Pro.
