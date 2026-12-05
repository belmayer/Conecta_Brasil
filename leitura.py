from grafo import Grafo


# lê o rede.txt, valida e devolve o grafo montado e o m
def carregar_rede(caminho):
    # lê linha por linha e já joga no grafo, assim não guarda o arquivo todo na memória
    g = None
    lidas = 0
    with open(caminho, "r", encoding="utf-8") as arquivo:
        for num, linha in enumerate(arquivo, start=1):
            partes = linha.split()
            if not partes:
                continue

            # primeira linha é n e m
            if g is None:
                n, m = ler_inteiros(partes, 2, num)
                if n < 1:
                    raise ValueError(f"Linha {num}: N deve ser pelo menos 1 "
                                     f"(recebido {n}).")
                if m < 0:
                    raise ValueError(f"Linha {num}: M não pode ser negativo "
                                     f"(recebido {m}).")
                g = Grafo(n)
                continue

            lidas += 1
            if lidas > m:
                raise ValueError(f"O cabeçalho informa M = {m} conexões, "
                                 f"mas o arquivo tem mais linhas.")

            a, b, c = ler_inteiros(partes, 3, num)
            if not (1 <= a <= n and 1 <= b <= n):
                raise ValueError(f"Linha {num}: municípios devem estar entre 1 e {n} "
                                 f"(recebido {a} e {b}).")
            if c <= 0:
                raise ValueError(f"Linha {num}: custo deve ser inteiro positivo "
                                 f"(recebido {c}).")
            g.adicionar_aresta(a, b, c)

    if g is None:
        raise ValueError("Arquivo vazio: esperado 'N M' na primeira linha.")
    if lidas != m:
        raise ValueError(f"O cabeçalho informa M = {m} conexões, "
                         f"mas o arquivo tem {lidas}.")

    return g, m


# converte a linha em inteiros e avisa o número da linha se der erro
def ler_inteiros(partes, quantidade, num_linha):
    if len(partes) != quantidade:
        raise ValueError(f"Linha {num_linha}: esperados {quantidade} números, "
                         f"recebidos {len(partes)}.")
    try:
        return [int(p) for p in partes]
    except ValueError:
        raise ValueError(f"Linha {num_linha}: valores devem ser números inteiros "
                         f"({' '.join(partes)}).")


if __name__ == "__main__":
    import sys
    caminho = sys.argv[1] if len(sys.argv) > 1 else "rede.txt"
    g, m = carregar_rede(caminho)
    print(f"N = {g.num_vertices}, M = {m}")
    print(f"Conexões válidas: {len(g.grafo)}")
    print(f"Descartes: {g.lacos} laço(s), {g.duplicadas} duplicada(s)")
    print(f"Custo de todas as conexões (como no arquivo): {g.custo_original}")
    print(f"Custo das conexões válidas e distintas: {sum(w for w, u, v in g.grafo)}")
