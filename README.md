# 🆓 LLMs grátis: 5 provedores de IA em Python

Scripts simples e comentados que rodam **o mesmo prompt** em 5 provedores de
modelos de linguagem que oferecem um **plano gratuito**, para você comparar
**resposta, velocidade e consumo de tokens** de cada um.

> Código de apoio de um vídeo do YouTube. Cada script é independente e
> totalmente comentado em português.

## 📦 Provedores incluídos

| # | Script | Provedor | Onde pegar a chave grátis |
|---|--------|----------|---------------------------|
| 1 | [`1_google_gemini.py`](1_google_gemini.py) | Google AI Studio (Gemini) | https://aistudio.google.com/apikey |
| 2 | [`2_nvidia_nim.py`](2_nvidia_nim.py) | NVIDIA NIM | https://build.nvidia.com |
| 3 | [`3_groq.py`](3_groq.py) | Groq | https://console.groq.com |
| 4 | [`4_cerebras.py`](4_cerebras.py) | Cerebras | https://cloud.cerebras.ai |
| 5 | [`5_openrouter.py`](5_openrouter.py) | OpenRouter | https://openrouter.ai/keys |

O Gemini usa a biblioteca oficial `google-genai`. Os outros quatro falam o
"idioma" da OpenAI, então usam a biblioteca `openai` mudando apenas o
`base_url` e a chave.

## 🔬 Comparador completo: nuvem + modelos locais (`compare_all.py`)

Além dos 5 scripts individuais acima (mantidos como referência didática),
o repositório tem um **comparador unificado** que roda o mesmo prompt em
**todos** os provedores configurados de uma vez — incluindo Anthropic
(Claude) e qualquer modelo local rodando no Ollama (sem custo, sem chave
real) — e imprime uma tabela comparando tempo de resposta e tokens.

Toda a lista de provedores/modelos fica em [`providers_config.py`](providers_config.py):
edite, comente (`#`) ou ligue/desligue (`"enabled": True/False`) o que quiser
testar. Os modelos locais usam o endpoint OpenAI-compatível do Ollama
(`http://ollama.mecria.local:11434/v1`, ou troque para `http://127.0.0.1:11434/v1`
se não tiver esse hostname configurado) — não precisam de chave real, qualquer
texto serve em `OLLAMA_API_KEY`.

```bash
# instalar dependencia extra (Anthropic)
pip install -r requirements.txt

# roda todo mundo que estiver "enabled" em providers_config.py
python compare_all.py

# so os modelos locais (Ollama)
python compare_all.py --filter local

# so os provedores de nuvem
python compare_all.py --filter cloud

# filtro por nome (label ou id do modelo)
python compare_all.py --filter qwen3

# esconde o texto da resposta, mostra so a tabela comparativa
python compare_all.py --no-body

# usa outro prompt
python compare_all.py --prompt "explique recursão em uma frase"
```

> ⚠️ Rodar **todos** os modelos locais de uma vez pode levar vários minutos
> — modelos de 30B-70B demoram para carregar na GPU, e a maquina pode ter
> que alternar modelos entre VRAM e RAM (`OLLAMA_MAX_LOADED_MODELS`). Comente
> as entradas que não quiser testar em `providers_config.py`, ou use
> `--filter` para rodar um subconjunto.

## 🚀 Como rodar

### 1. Clone o repositório

```bash
git clone https://github.com/<seu-usuario>/free-models.git
cd free-models
```

### 2. Crie um ambiente virtual e instale as dependências

```bash
python -m venv .venv

# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Configure a sua chave de API

Cada script tem uma linha `API_KEY` no topo e aceita **duas formas** de
configurar — escolha a que preferir:

**Opção 1 — colar a chave no arquivo (mais simples):**
abra o script e cole a sua chave entre as aspas:

```python
API_KEY = "cole-sua-chave-aqui" or os.getenv("GROQ_API_KEY", "")
```

> ⚠️ Se você colar a chave direto no arquivo, **não suba esse arquivo para o
> GitHub** com a chave dentro. Apague a chave antes de commitar (ou use a
> Opção 2).

**Opção 2 — variável de ambiente (sem mexer no código):**
deixe `API_KEY = ""` e defina a variável no terminal:

```bash
# Windows (PowerShell)
$env:GROQ_API_KEY = "sua-chave-aqui"
# Linux / macOS
export GROQ_API_KEY="sua-chave-aqui"
```

### 4. Execute o script que quiser

```bash
python 3_groq.py
```

Cada script imprime a resposta do modelo, o tempo de geração e a contagem
de tokens.

## 🔑 Variáveis de ambiente

| Variável | Provedor |
|----------|----------|
| `GOOGLE_API_KEY` | Google AI Studio (Gemini) |
| `NVIDIA_API_KEY` | NVIDIA NIM |
| `GROQ_API_KEY` | Groq |
| `CEREBRAS_API_KEY` | Cerebras |
| `OPENROUTER_API_KEY` | OpenRouter |
| `ANTHROPIC_API_KEY` | Anthropic (Claude) — usado só pelo `compare_all.py` |
| `OLLAMA_API_KEY` | Ollama local — qualquer valor serve, não é validado |

## 📄 Arquivos extras

- [`hook.html`](hook.html) — página estática usada como abertura/hook do vídeo.
- [`requirements.txt`](requirements.txt) — dependências do projeto.
- [`providers_config.py`](providers_config.py) — lista central de provedores/modelos usada pelo `compare_all.py`.
- [`compare_all.py`](compare_all.py) — comparador unificado (nuvem + locais), ver seção acima.

## ⚠️ Observações

- Os modelos e limites de cada provedor mudam com frequência. Os scripts
  trazem alguns modelos sugeridos nos comentários — confira a documentação
  de cada plataforma para a lista atual.
- Modelos `":free"` da OpenRouter usam um pool compartilhado e às vezes
  retornam `429` (rate limit). Se acontecer, espere alguns segundos ou troque
  o modelo.

## 📝 Licença

MIT — use à vontade.
