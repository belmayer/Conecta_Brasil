import argparse
import sys

from leitura import carregar_rede

LINHA = "-" * 30


# deixa o percentual com virgula igual ao exemplo do enunciado
def formatar_percentual(valor):
    return f"{valor:.2f}".replace(".", ",") + "%"


# monta o texto do relatório final, vai pra tela e pro resultado.txt
def montar_relatorio(g, m, r):
    linhas = [
        "=== CONECTA BRASIL ===",
        "",
        f"Municípios analisados: {g.num_vertices}",
        f"Conexões disponíveis: {m}",
        "",
        "Conexões selecionadas:",
        "",
    ]
    for w, u, v in r["resultado"]:
        linhas.append(f"{u} - {v} | Custo: {w}")

    linhas += [
        "",
        LINHA,
        "",
        f"Total de conexões: {len(r['resultado'])}",
        f"Custo total: {r['custo_total']}",
        "",
    ]

    # parte financeira só aparece se a rede for viável
    if r["viavel"]:
        linhas += [
            f"Custo de todas as conexões: {r['custo_original']}",
            f"Economia obtida: {r['economia']}",
            f"Economia percentual: {formatar_percentual(r['percentual'])}",
            "",
            "Situação: REDE COMPLETAMENTE CONECTADA",
        ]
    #inviável mostra os grupos que ficaram isolados
    else:
        grupos = r["grupos_isolados"]
        linhas += [
            "Situação: PROJETO INVIÁVEL",
            "Não existe conjunto de conexões capaz de interligar todos os municípios.",
            "",
            f"Grupos de municípios isolados entre si: {len(grupos)}",
            "",
        ]
        for numero, grupo in enumerate(grupos, start=1):
            plural = "município" if len(grupo) == 1 else "municípios"
            linhas.append(f"Grupo {numero} ({len(grupo)} {plural}): "
                          + ", ".join(str(x) for x in grupo))

    return "\n".join(linhas) + "\n"


#monta o historico.txt no formato do enunciado
def montar_historico(r):
    blocos = []
    for u, v, w, restantes in r["historico"]:
        blocos.append(f"Conexão: {u} - {v}\n"
                      f"Custo: {w}\n"
                      f"Grupos independentes restantes: {restantes}\n")
    return "\n".join(blocos)


def gravar(caminho, texto):
    with open(caminho, "w", encoding="utf-8") as arquivo:
        arquivo.write(texto)


# usa o union find do fim do kruskal, que só tem as conexões escolhidas
def estao_conectados(r, a, b):
    return r["grupos"].conectados(a, b)


# fica pedindo dois municípios até digitar linha vazia
def modo_consultas(r, n):
    print("\n=== CONSULTAS DE CONECTIVIDADE ===")
    print("Digite dois municípios (ex.: 1 7). Linha vazia para sair.")
    while True:
        try:
            entrada = input("> ").split()
        except EOFError:
            break
        if not entrada:
            break
        if len(entrada) != 2 or not all(p.isdigit() for p in entrada):
            print("Informe dois números inteiros.")
            continue
        a, b = int(entrada[0]), int(entrada[1])
        if not (1 <= a <= n and 1 <= b <= n):
            print(f"Os municípios vão de 1 a {n}.")
            continue
        if estao_conectados(r, a, b):
            print(f"{a} e {b}: CONECTADOS")
        else:
            print(f"{a} e {b}: NÃO CONECTADOS")


def main():
    parser = argparse.ArgumentParser(description="Operação Conecta Brasil")
    parser.add_argument("arquivo", nargs="?", default="rede.txt",
                        help="arquivo de entrada (padrão: rede.txt)")
    parser.add_argument("--consultar", action="store_true",
                        help="abre o modo de consultas de conectividade (RF10)")
    args = parser.parse_args()

    try:
        g, m = carregar_rede(args.arquivo)
    except FileNotFoundError:
        print(f"Erro: arquivo '{args.arquivo}' não encontrado.")
        sys.exit(1)
    except ValueError as erro:
        print(f"Erro no arquivo de entrada: {erro}")
        sys.exit(1)

    r = g.kruskal()

    relatorio = montar_relatorio(g, m, r)
    print(relatorio, end="")
    gravar("resultado.txt", relatorio)
    gravar("historico.txt", montar_historico(r))
    print("\nArquivos gerados: resultado.txt, historico.txt")

    if args.consultar:
        modo_consultas(r, g.num_vertices)


if __name__ == "__main__":
    main()
