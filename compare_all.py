"""
============================================================
 Comparador de provedores e modelos (nuvem + locais)
============================================================
Roda o MESMO prompt em todos os provedores/modelos configurados em
`providers_config.py` (nuvem gratuita + modelos locais via Ollama) e
imprime uma tabela comparando resposta, tempo e consumo de tokens.

Uso:
    python compare_all.py                  # roda tudo que estiver "enabled"
    python compare_all.py --filter qwen3    # so entradas cujo label contem "qwen3"
    python compare_all.py --filter local    # so as entradas locais (Ollama)
    python compare_all.py --filter cloud    # so as entradas de nuvem
    python compare_all.py --no-body         # esconde o texto da resposta (so a tabela)
    python compare_all.py --prompt "..."    # usa outro prompt
============================================================
"""

import argparse
import sys
import time

from openai import (
    OpenAI,
    APIConnectionError,
    AuthenticationError,
    RateLimitError,
    APIStatusError,
)

from providers_config import PROVIDERS, resolve_api_key

PROMPT_PADRAO = "escreva uma funcao Python que calcula media, mediana e moda de uma lista"


def chamar_openai_compativel(entry: dict, prompt: str):
    api_key = resolve_api_key(entry)
    if not api_key.strip():
        return {"erro": f"sem API key (variavel {entry['api_key_env']} vazia)"}

    client = OpenAI(api_key=api_key, base_url=entry["base_url"])
    inicio = time.perf_counter()
    try:
        resposta = client.chat.completions.create(
            model=entry["model"],
            messages=[{"role": "user", "content": prompt}],
        )
    except AuthenticationError:
        return {"erro": "API key invalida ou ausente"}
    except RateLimitError:
        return {"erro": "rate limit (429) - aguarde e tente de novo"}
    except APIConnectionError as e:
        return {"erro": f"falha de conexao: {e}"}
    except APIStatusError as e:
        return {"erro": f"HTTP {e.status_code}: {e.message}"}
    duracao = time.perf_counter() - inicio

    texto = resposta.choices[0].message.content
    uso = resposta.usage
    return {
        "texto": texto,
        "duracao": duracao,
        "tokens_entrada": uso.prompt_tokens if uso else None,
        "tokens_saida": uso.completion_tokens if uso else None,
        "tokens_total": uso.total_tokens if uso else None,
        "modelo_usado": resposta.model,
    }


def chamar_gemini(entry: dict, prompt: str):
    api_key = resolve_api_key(entry)
    if not api_key.strip():
        return {"erro": f"sem API key (variavel {entry['api_key_env']} vazia)"}

    from google import genai
    from google.genai import errors

    client = genai.Client(api_key=api_key)
    inicio = time.perf_counter()
    try:
        resposta = client.models.generate_content(model=entry["model"], contents=prompt)
    except errors.ClientError as e:
        return {"erro": f"HTTP {e.code}: {e.message}"}
    except errors.ServerError as e:
        return {"erro": f"erro do servidor HTTP {e.code}: {e.message}"}
    except errors.APIError as e:
        return {"erro": f"erro da API: {e}"}
    except Exception as e:
        return {"erro": f"falha de conexao: {e}"}
    duracao = time.perf_counter() - inicio

    uso = resposta.usage_metadata
    return {
        "texto": resposta.text,
        "duracao": duracao,
        "tokens_entrada": uso.prompt_token_count if uso else None,
        "tokens_saida": uso.candidates_token_count if uso else None,
        "tokens_total": uso.total_token_count if uso else None,
        "modelo_usado": resposta.model_version,
    }


def chamar_anthropic(entry: dict, prompt: str):
    api_key = resolve_api_key(entry)
    if not api_key.strip():
        return {"erro": f"sem API key (variavel {entry['api_key_env']} vazia)"}

    import anthropic

    client = anthropic.Anthropic(api_key=api_key)
    inicio = time.perf_counter()
    try:
        resposta = client.messages.create(
            model=entry["model"],
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}],
        )
    except anthropic.AuthenticationError:
        return {"erro": "API key invalida ou ausente"}
    except anthropic.RateLimitError:
        return {"erro": "rate limit (429) - aguarde e tente de novo"}
    except anthropic.APIConnectionError as e:
        return {"erro": f"falha de conexao: {e}"}
    except anthropic.APIStatusError as e:
        return {"erro": f"HTTP {e.status_code}: {e.message}"}
    duracao = time.perf_counter() - inicio

    texto = "".join(bloco.text for bloco in resposta.content if bloco.type == "text")
    uso = resposta.usage
    return {
        "texto": texto,
        "duracao": duracao,
        "tokens_entrada": uso.input_tokens if uso else None,
        "tokens_saida": uso.output_tokens if uso else None,
        "tokens_total": (uso.input_tokens + uso.output_tokens) if uso else None,
        "modelo_usado": resposta.model,
    }


CHAMADAS = {
    "openai": chamar_openai_compativel,
    "gemini": chamar_gemini,
    "anthropic": chamar_anthropic,
}


def eh_local(entry: dict) -> bool:
    return "ollama" in (entry.get("base_url") or "").lower()


def filtra(entries: list, termo: str | None) -> list:
    if not termo:
        return entries
    termo = termo.lower()
    if termo == "local":
        return [e for e in entries if eh_local(e)]
    if termo == "cloud":
        return [e for e in entries if not eh_local(e)]
    return [e for e in entries if termo in e["label"].lower() or termo in e["model"].lower()]


def main():
    parser = argparse.ArgumentParser(description="Compara resposta, tempo e tokens entre provedores/modelos.")
    parser.add_argument("--filter", default=None, help="filtra por texto no label/modelo, ou 'local'/'cloud'")
    parser.add_argument("--prompt", default=PROMPT_PADRAO, help="prompt customizado (padrao: o mesmo dos 5 scripts)")
    parser.add_argument("--no-body", action="store_true", help="nao imprime o texto da resposta, so a tabela final")
    args = parser.parse_args()

    entries = [e for e in PROVIDERS if e.get("enabled", True)]
    entries = filtra(entries, args.filter)

    if not entries:
        print("Nenhum provedor/modelo selecionado. Confira providers_config.py ou o --filter usado.")
        sys.exit(1)

    print(f"Prompt: {args.prompt}\n")
    print(f"Vai testar {len(entries)} provedor(es)/modelo(s):")
    for e in entries:
        print(f"  - {e['label']} ({e['model']})")
    print()

    resultados = []
    for entry in entries:
        print("=" * 70)
        print(f"Provedor: {entry['label']}  |  Modelo: {entry['model']}")
        print("Enviando requisicao...")
        chamada = CHAMADAS[entry["kind"]]
        r = chamada(entry, args.prompt)
        r["label"] = entry["label"]
        r["model"] = entry["model"]
        resultados.append(r)

        if "erro" in r:
            print(f"ERRO: {r['erro']}")
            continue

        if not args.no_body:
            print("-" * 70)
            print(r["texto"])
            print("-" * 70)
        print(f"Tempo: {r['duracao']:.2f}s  |  Tokens: {r['tokens_entrada']} entrada + "
              f"{r['tokens_saida']} saida = {r['tokens_total']} total")
    print("=" * 70)

    imprime_tabela(resultados)


def imprime_tabela(resultados: list):
    print("\nRESUMO COMPARATIVO")
    print("-" * 100)
    cabecalho = f"{'Provedor':<32} {'Modelo':<28} {'Tempo (s)':>10} {'Tokens total':>13} {'Status':<20}"
    print(cabecalho)
    print("-" * 100)
    for r in resultados:
        if "erro" in r:
            linha = f"{r['label']:<32} {r['model']:<28} {'-':>10} {'-':>13} {('ERRO: ' + r['erro'])[:30]:<20}"
        else:
            tempo = f"{r['duracao']:.2f}"
            tokens = str(r['tokens_total']) if r['tokens_total'] is not None else "-"
            linha = f"{r['label']:<32} {r['model']:<28} {tempo:>10} {tokens:>13} {'ok':<20}"
        print(linha)
    print("-" * 100)

    sucesso = [r for r in resultados if "erro" not in r]
    if sucesso:
        mais_rapido = min(sucesso, key=lambda r: r["duracao"])
        print(f"\nMais rapido: {mais_rapido['label']} ({mais_rapido['duracao']:.2f}s)")


if __name__ == "__main__":
    main()
