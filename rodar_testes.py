import os
import sys
import time

from leitura import carregar_rede
from main import montar_relatorio, montar_historico, gravar

PASTA = os.path.dirname(os.path.abspath(__file__))
# onde ficam os arquivos do professor e onde vão os resultados de cada um
PASTA_TESTES = os.path.join(PASTA, "testes_professor")
PASTA_SAIDA = os.path.join(PASTA, "resultados_testes")


# acha todos os txt da pasta, inclusive dentro de subpastas
def achar_arquivos(pasta):
    arquivos = []
    for raiz, _, nomes in os.walk(pasta):
        for nome in nomes:
            if nome.endswith(".txt"):
                arquivos.append(os.path.join(raiz, nome))
    return sorted(arquivos)


# roda um arquivo igual o main faz e guarda resultado e historico numa pasta só dele
def rodar(caminho, pasta_testes):
    relativo = os.path.relpath(caminho, pasta_testes)
    nome = relativo[:-4].replace(os.sep, "_")

    print("=" * 60)
    print(f"Arquivo: {relativo}")
    print("=" * 60)

    inicio = time.perf_counter()
    try:
        g, m = carregar_rede(caminho)
    except ValueError as erro:
        print(f"Erro no arquivo de entrada: {erro}\n")
        return [relativo, "-", "-", "-", "-", "ERRO NO ARQUIVO", "-"]

    r = g.kruskal()
    tempo = time.perf_counter() - inicio

    relatorio = montar_relatorio(g, m, r)
    print(relatorio)

    # cada arquivo ganha a sua pasta pra um não sobrescrever o outro
    destino = os.path.join(PASTA_SAIDA, nome)
    os.makedirs(destino, exist_ok=True)
    gravar(os.path.join(destino, "resultado.txt"), relatorio)
    gravar(os.path.join(destino, "historico.txt"), montar_historico(r))
    print(f"Gravado em resultados_testes/{nome}/\n")

    situacao = "CONECTADA" if r["viavel"] else f"INVIÁVEL ({len(r['grupos_isolados'])} grupos)"
    return [relativo, g.num_vertices, m, len(r["resultado"]), r["custo_total"],
            situacao, f"{tempo:.4f}".replace(".", ",")]


def main():
    # dá pra passar outra pasta, senão usa a testes_professor
    pasta = sys.argv[1] if len(sys.argv) > 1 else PASTA_TESTES
    if not os.path.isdir(pasta):
        print(f"Pasta '{pasta}' não encontrada. Crie a pasta testes_professor "
              f"e coloque os arquivos do professor dentro.")
        return

    arquivos = achar_arquivos(pasta)
    if not arquivos:
        print(f"Nenhum arquivo .txt encontrado em '{pasta}'.")
        return

    linhas = [rodar(caminho, pasta) for caminho in arquivos]

    # resumo no final pra ver tudo de uma vez
    cabecalho = ["Arquivo", "Municípios", "Conexões", "Selecionadas",
                 "Custo total", "Situação", "Tempo (s)"]
    tabela = [cabecalho] + [[str(x) for x in linha] for linha in linhas]
    larguras = [max(len(linha[i]) for linha in tabela) for i in range(len(cabecalho))]

    texto = ["RESUMO DOS TESTES", ""]
    for linha in tabela:
        texto.append("  ".join(valor.ljust(larguras[i]) for i, valor in enumerate(linha)))
    texto = "\n".join(texto) + "\n"

    print("=" * 60)
    print(texto)
    os.makedirs(PASTA_SAIDA, exist_ok=True)
    gravar(os.path.join(PASTA_SAIDA, "resumo.txt"), texto)
    print("Resumo gravado em resultados_testes/resumo.txt")


if __name__ == "__main__":
    main()
