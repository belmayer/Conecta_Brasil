import os
import time
import tracemalloc

from leitura import carregar_rede

PASTA = os.path.dirname(os.path.abspath(__file__))
# tempo é a média de 3 execuções pra oscilar menos
REPETICOES = 3

CENARIOS = [
    ("A - Pequena rede", "dados/cenario_A.txt"),
    ("B - Rede regional", "dados/cenario_B.txt"),
    ("C - Rede nacional", "dados/cenario_C.txt"),
    ("Desconectada", "dados/desconectada.txt"),
]


# troca o ponto por vírgula nas casas decimais
def virgula(valor, casas):
    return f"{valor:.{casas}f}".replace(".", ",")


# mede separado o tempo da leitura e o do kruskal, igual o perf_counter da aula
def medir_tempo(caminho, compressao=True):
    soma_leitura = soma_kruskal = 0.0
    for _ in range(REPETICOES):
        t0 = time.perf_counter()
        g, m = carregar_rede(caminho)
        t1 = time.perf_counter()
        r = g.kruskal(compressao)
        t2 = time.perf_counter()
        soma_leitura += t1 - t0
        soma_kruskal += t2 - t1
    return soma_leitura / REPETICOES, soma_kruskal / REPETICOES, g, m, r


# pico de memória em mb, roda separado porque o tracemalloc deixa tudo mais lento
def medir_memoria(caminho):
    tracemalloc.start()
    g, m = carregar_rede(caminho)
    g.kruskal()
    _, pico = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return pico / (1024 * 1024)


def main():
    linhas = []

    for nome, relativo in CENARIOS:
        caminho = os.path.join(PASTA, relativo)
        if not os.path.exists(caminho):
            print(f"Arquivo {relativo} não encontrado. Rode antes: python3 gerar_dados.py")
            return

        print(f"Processando {nome}...")
        t_leitura, t_kruskal, g, m, r = medir_tempo(caminho, compressao=True)
        # roda de novo sem compressão pra comparar com a versão da aula
        _, t_sem_compressao, _, _, _ = medir_tempo(caminho, compressao=False)
        memoria = medir_memoria(caminho)

        d = r["descartes"]
        selecionadas = len(r["resultado"])
        ganho = (1 - t_kruskal / t_sem_compressao) * 100

        linhas.append(f"Cenário {nome}")
        linhas.append(f"  Municípios: {g.num_vertices}")
        linhas.append(f"  Conexões disponíveis: {m}")
        linhas.append(f"  Tempo total: {virgula(t_leitura + t_kruskal, 4)} s "
                      f"(leitura {virgula(t_leitura, 4)} s, kruskal {virgula(t_kruskal, 4)} s)")
        linhas.append(f"  Memória: {virgula(memoria, 2)} MB")
        linhas.append(f"  Conexões selecionadas: {selecionadas}")
        linhas.append(f"  Custo final: {r['custo_total']}")
        linhas.append(f"  Conexões descartadas: {m - selecionadas} "
                      f"(laços {d['lacos']}, duplicadas {d['duplicadas']}, "
                      f"circuito {d['ciclo']}, não analisadas {d['nao_analisadas']})")
        if r["viavel"]:
            linhas.append(f"  Situação: CONECTADA, economia de {virgula(r['percentual'], 2)}%")
        else:
            linhas.append(f"  Situação: INVIÁVEL, {len(r['grupos_isolados'])} grupos isolados")
        linhas.append(f"  Kruskal só com rank: {virgula(t_sem_compressao, 4)} s, "
                      f"com compressão: {virgula(t_kruskal, 4)} s, ganho de {virgula(ganho, 1)}%")
        linhas.append("")

    texto = "\n".join(linhas)
    print()
    print(texto)
    with open(os.path.join(PASTA, "resultados_experimentos.txt"), "w", encoding="utf-8") as f:
        f.write(texto)
    print("Resultados gravados em resultados_experimentos.txt")


if __name__ == "__main__":
    main()
