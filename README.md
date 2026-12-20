# nano-banana — skill do Claude para gerar imagens com o Nano Banana (Gemini)

Skill para o [Claude](https://claude.ai) (Claude Code e apps do Claude) que gera, edita e combina imagens com o **Nano Banana**, a família de modelos de imagem do Google Gemini.

> **A skill usa o [OpenRouter](https://openrouter.ai) por padrão.** As imagens são geradas pelos modelos Nano Banana do Google, acessados pela API do OpenRouter e cobrados nos **seus créditos do OpenRouter**. A API direta do Google Gemini é uma opção (`-p gemini`).

## O que ela faz

- **Gerar** imagens a partir de texto, com proporção (1:1, 4:5, 9:16, 16:9…) e resolução (1K, 2K, 4K).
- **Editar** uma imagem existente com instruções: trocar o fundo, remover objetos, mudar o estilo, restaurar fotos.
- **Combinar** até 14 imagens de referência: produto num cenário, mesmo personagem em várias cenas.
- **Perguntar o projeto e o destino** antes de gerar (Instagram feed/carrossel/stories/reels, site hero/blog/og:image/produto…) e ajustar formato, área segura para texto e pasta de saída.
- **Guardar uma ficha por projeto** (`nano-banana-projeto.md`, com marca, cores, tom e logo), para não perguntar de novo.
- **Escolher o modelo pelo custo-benefício**: Nano Banana 3 para a maioria dos pedidos e Pro só quando vale o preço (4K, muito texto, composições difíceis).

## Requisitos

- Python 3.8+ (só biblioteca padrão, sem `pip install`)
- Uma conta no **OpenRouter** com créditos. O OpenRouter exige **pelo menos US$ 1 de saldo** para gerar imagens.

## Configurar o OpenRouter

1. Crie uma chave em **[openrouter.ai/keys](https://openrouter.ai/keys)**. Ela começa com `sk-or-v1-`.
2. Adicione créditos em **[openrouter.ai/settings/credits](https://openrouter.ai/settings/credits)**.
3. Deixe a chave disponível para o script de uma destas formas:
   - **No seu computador:** defina a variável de ambiente.
     ```bash
     export OPENROUTER_API_KEY="sk-or-v1-..."
     ```
   - **Em sessões na nuvem do Claude Code:** salve a chave como *segredo de rede* (Network secret) do ambiente, com o host `openrouter.ai` e o cabeçalho `Authorization` com o prefixo `Bearer`. O proxy injeta a chave, e nenhuma variável de ambiente é necessária.

Nunca coloque a chave em arquivos do repositório.

## Instalar a skill

**Claude Code:** copie a pasta para o diretório de skills.

```bash
git clone https://github.com/norulex-code/nano-banana.git ~/.claude/skills/nano-banana
```

**Apps do Claude (claude.ai):** compacte a pasta num `.zip` e envie na área de Skills das configurações do Claude.

Depois é só pedir em linguagem natural, por exemplo: *"cria um story pro Instagram da minha cafeteria anunciando o café da manhã"*.

## Usar o script diretamente

```bash
# gerar
python3 scripts/nano_banana.py "uma raposa vermelha numa floresta com neve, aquarela" -a 16:9

# editar
python3 scripts/nano_banana.py "troque o fundo por uma praia ao pôr do sol, mantenha o resto" -i foto.jpg

# combinar imagens
python3 scripts/nano_banana.py "coloque o produto da imagem 1 sobre a mesa da imagem 2" -i produto.png -i sala.jpg

# 3 variações para stories, em 2K
python3 scripts/nano_banana.py "story anunciando 'Novo cardápio'" -a 9:16 -s 2K -n 3 -o projeto/instagram-story/
```

| Opção | Uso |
|---|---|
| `-i ARQ` | imagem de entrada (caminho, URL ou data URL); repita para várias |
| `-a` | proporção: 1:1, 2:3, 3:2, 3:4, 4:3, 4:5, 5:4, 9:16, 16:9, 21:9 |
| `-s` | resolução: 1K, 2K, 4K |
| `-n` | número de variações (1 a 8) |
| `-o` | arquivo ou pasta de saída |
| `-m` | modelo: `nb3` (padrão), `nb2.1`, `lite`, `pro`, `flash`, `v1` ou um id completo |
| `-p` | provedor: `auto` (padrão: usa o OpenRouter, ou o Gemini se `GEMINI_API_KEY` estiver definida), `openrouter` ou `gemini` |
| `--dry-run` | mostra o que seria enviado, sem gastar |
| `--list-models` | mostra os aliases e os ids de cada provedor |

A saída é um JSON com `ok`, `files`, `text` e `cost_usd` (o custo informado pelo OpenRouter).

## Modelos e custos

Custos medidos via OpenRouter em dezembro de 2026, para uma imagem 1K. Os preços podem mudar; confira em [openrouter.ai/models](https://openrouter.ai/models).

| Alias | Modelo no OpenRouter | Custo/imagem | Quando usar |
|---|---|---|---|
| `nb3` (padrão) | `google/gemini-nano-banana-3` | ~US$ 0,04 | quase tudo: posts, stories, fotos de produto, edições |
| `nb2.1` | `google/gemini-nano-banana-2.1` | ~US$ 0,04 | alternativa equivalente ao nb3 |
| `lite` | `google/gemini-3.1-flash-lite-image` | ~US$ 0,03 | muitas variações e rascunhos |
| `pro` | `google/gemini-3-pro-image` | ~US$ 0,14 (4K: ~US$ 0,24) | 4K, impressão, muito texto, composições difíceis |
| `flash` | `google/gemini-3.1-flash-image` | ~US$ 0,07 | custa o dobro do nb3 sem ganho |
| `v1` | `google/gemini-2.5-flash-image` | ~US$ 0,04 | compatibilidade |

## Opcional: API direta do Google Gemini

Para cobrar na sua conta do Google AI Studio em vez do OpenRouter:

1. Crie uma chave em [aistudio.google.com/apikey](https://aistudio.google.com/apikey) e **ative o faturamento** no projeto dela. O plano gratuito não gera imagens.
2. Defina `GEMINI_API_KEY` (ou, na nuvem do Claude Code, salve um segredo de rede para `generativelanguage.googleapis.com` com o cabeçalho `x-goog-api-key` e sem prefixo).
3. Use `-p gemini`. Com `GEMINI_API_KEY` definida, o modo `auto` passa a escolher o Gemini.

Pela API do Google, a resposta não informa o custo; ele aparece no faturamento do Google Cloud.

## Estrutura

```
nano-banana/
├── SKILL.md                 # instruções que o Claude segue
├── scripts/nano_banana.py   # chamada à API (OpenRouter ou Gemini)
└── references/prompting.md  # guia de prompts e formatos por destino
```

## Observações

- Imagens geradas pelo Gemini levam a marca d'água invisível SynthID.
- O modelo recusa conteúdo sexual e violência explícita, e pode recusar pessoas reais identificáveis ou marcas registradas.
- Para profissionais de saúde no Brasil, os conselhos de classe restringem publicidade com preços e promoções (por exemplo, o Código de Ética Odontológica). A skill sugere chamadas para agendamento e conteúdo educativo nesses casos.

## Como contribuir

Contribuições são bem-vindas: correções, novos formatos de destino, melhorias nos prompts, preços atualizados dos modelos ou suporte a outros provedores.

1. Faça um fork do repositório e crie uma branch para a sua mudança.
2. Teste o script antes de enviar. `--dry-run` mostra o que seria enviado à API sem gastar créditos.
3. Abra um pull request explicando o que mudou e por quê. Se mudar preços ou modelos, diga a data e a fonte.
4. Encontrou um problema ou tem uma ideia? Abra uma [issue](https://github.com/norulex-code/nano-banana/issues).

Nunca inclua chaves de API, imagens de clientes ou dados pessoais em commits.

## Licença

Distribuído sob a [licença MIT](LICENSE): qualquer pessoa pode usar, copiar, modificar e redistribuir, inclusive para fins comerciais, desde que mantenha o aviso de copyright e a licença.
