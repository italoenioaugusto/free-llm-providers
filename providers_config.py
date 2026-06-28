"""
============================================================
 Configuracao central de provedores e modelos
============================================================
Este arquivo e a unica fonte de verdade usada por `compare_all.py`.
Adicione, remova ou comente (com "#") qualquer entrada da lista PROVIDERS
para controlar o que entra na comparacao.

Cada entrada e um dicionario com:
  "label"       -> nome bonito exibido no relatorio
  "kind"        -> "openai" | "gemini" | "anthropic"
                   (qual biblioteca/forma de chamada usar)
  "base_url"    -> endpoint OpenAI-compativel (None para Gemini/Anthropic,
                   que usam suas proprias bibliotecas)
  "api_key_env" -> nome da variavel de ambiente com a chave
  "api_key"     -> chave colada direto aqui (opcional; tem prioridade sobre
                   a variavel de ambiente). Para Ollama local, qualquer
                   string serve (ele nao valida).
  "model"       -> id do modelo a chamar
  "enabled"     -> True/False, liga ou desliga essa entrada rapidamente
============================================================
"""

import os

# ------------------------------------------------------------------
# Provedores em nuvem com plano gratuito (chave via variavel de ambiente)
# ------------------------------------------------------------------
CLOUD_PROVIDERS = [
    {
        "label": "Google AI Studio (Gemini)",
        "kind": "gemini",
        "base_url": None,
        "api_key_env": "GOOGLE_API_KEY",
        "api_key": "",
        "model": "gemini-2.5-flash",
        "enabled": True,
    },
    {
        "label": "NVIDIA NIM",
        "kind": "openai",
        "base_url": "https://integrate.api.nvidia.com/v1",
        "api_key_env": "NVIDIA_API_KEY",
        "api_key": "",
        "model": "meta/llama-3.3-70b-instruct",
        "enabled": True,
    },
    {
        "label": "Groq",
        "kind": "openai",
        "base_url": "https://api.groq.com/openai/v1",
        "api_key_env": "GROQ_API_KEY",
        "api_key": "",
        "model": "llama-3.3-70b-versatile",
        "enabled": True,
    },
    {
        "label": "Cerebras",
        "kind": "openai",
        "base_url": "https://api.cerebras.ai/v1",
        "api_key_env": "CEREBRAS_API_KEY",
        "api_key": "",
        "model": "gpt-oss-120b",
        "enabled": True,
    },
    {
        "label": "OpenRouter (gemma free)",
        "kind": "openai",
        "base_url": "https://openrouter.ai/api/v1",
        "api_key_env": "OPENROUTER_API_KEY",
        "api_key": "",
        "model": "google/gemma-4-31b-it:free",
        "enabled": True,
    },
    {
        "label": "Anthropic (Claude)",
        "kind": "anthropic",
        "base_url": None,
        "api_key_env": "ANTHROPIC_API_KEY",
        "api_key": "",
        "model": "claude-sonnet-4-6",
        "enabled": True,
    },
]

# ------------------------------------------------------------------
# Modelos locais via Ollama (sem custo, sem chave real necessaria).
# Endpoint OpenAI-compativel do Ollama na rede local (mesmo usado pelo
# Hermes Agent e pelo OpenCode nesta maquina).
# ------------------------------------------------------------------
OLLAMA_BASE_URL = "http://ollama.mecria.local:11434/v1"
OLLAMA_API_KEY = "ollama"  # qualquer string nao vazia serve, Ollama nao valida

# ATENCAO: rodar TODOS os modelos locais de uma vez pode levar varios
# minutos (modelos de 30B-70B demoram para carregar na GPU e podem
# alternar entre VRAM/RAM). Comente os que nao quiser testar agora,
# ou use o filtro de linha de comando do compare_all.py (veja --help).
LOCAL_PROVIDERS = [
    {"label": "Ollama: llama3.1:8b", "model": "llama3.1:8b", "enabled": True},
    {"label": "Ollama: llama3.1-8b-hermes", "model": "llama3.1-8b-hermes", "enabled": True},
    {"label": "Ollama: gemma3:1b-it-qat", "model": "gemma3:1b-it-qat", "enabled": True},
    {"label": "Ollama: gemma3:27b", "model": "gemma3:27b", "enabled": True},
    {"label": "Ollama: mistral-nemo:12b", "model": "mistral-nemo:12b", "enabled": True},
    {"label": "Ollama: qwen2.5-coder:14b", "model": "qwen2.5-coder:14b", "enabled": True},
    {"label": "Ollama: qwen2.5-coder:32b", "model": "qwen2.5-coder:32b", "enabled": True},
    {"label": "Ollama: qwen2.5:14b-instruct", "model": "qwen2.5:14b-instruct", "enabled": True},
    {"label": "Ollama: qwen2.5-14b-hermes", "model": "qwen2.5-14b-hermes", "enabled": True},
    {"label": "Ollama: qwen3:14b", "model": "qwen3:14b", "enabled": True},
    {"label": "Ollama: qwen3:30b-a3b", "model": "qwen3:30b-a3b", "enabled": True},
    {"label": "Ollama: qwen3:32b", "model": "qwen3:32b", "enabled": True},
    {"label": "Ollama: qwen3-coder:30b", "model": "qwen3-coder:30b", "enabled": True},
    {"label": "Ollama: deepseek-r1:32b", "model": "deepseek-r1:32b", "enabled": True},
    {"label": "Ollama: gpt-oss:20b", "model": "gpt-oss:20b", "enabled": True},
    {"label": "Ollama: llama3.3:70b-instruct-q4_K_M", "model": "llama3.3:70b-instruct-q4_K_M", "enabled": True},
]

for _entry in LOCAL_PROVIDERS:
    _entry["kind"] = "openai"
    _entry["base_url"] = OLLAMA_BASE_URL
    _entry["api_key_env"] = "OLLAMA_API_KEY"
    _entry["api_key"] = OLLAMA_API_KEY

# Lista final usada pelo compare_all.py.
PROVIDERS = CLOUD_PROVIDERS + LOCAL_PROVIDERS


def resolve_api_key(entry: dict) -> str:
    """Retorna a chave efetiva: valor colado em 'api_key' tem prioridade,
    senao usa a variavel de ambiente indicada em 'api_key_env'."""
    return entry.get("api_key") or os.getenv(entry["api_key_env"], "")
