import os
import random

CUSTO_MAXIMO = 1000

# nome do arquivo, municípios e conexões de cada cenário
CENARIOS = [
    ("cenario_A.txt", 100, 500),
    ("cenario_B.txt", 5000, 25000),
    ("cenario_C.txt", 50000, 250000),
]


# gera uma rede conexa, primeiro garante que todos se ligam e depois sorteia o resto
# mesma ideia do gerar_cenario da aula
def gerar_rede_conectada(n, m, seed=42):
    random.seed(seed)
    ordem = list(range(1, n + 1))
    random.shuffle(ordem)

    # cada município liga com algum que veio antes, isso já forma uma árvore
    conexoes = []
    for k in range(1, n):
        a = ordem[k]
        b = ordem[random.randint(0, k - 1)]
        conexoes.append((a, b, random.randint(1, CUSTO_MAXIMO)))

    # completa aleatório, pode sair duplicada e tudo bem porque testa esse caso
    while len(conexoes) < m:
        a = random.randint(1, n)
        b = random.randint(1, n)
        if a != b:
            conexoes.append((a, b, random.randint(1, CUSTO_MAXIMO)))

    # embaralha pra árvore garantida não ficar no começo do arquivo
    random.shuffle(conexoes)
    return conexoes


# gera uma rede de propósito desconectada, regiões sem ligação entre si e alguns isolados
def gerar_rede_desconectada(n=1000, m=5000, regioes=3, isolados=5, seed=7):
    random.seed(seed)
    ligados = n - isolados
    tamanho = ligados // regioes

    # início e fim de cada região, a última fica com o que sobrar
    limites = []
    for r in range(regioes):
        inicio = r * tamanho + 1
        fim = ligados if r == regioes - 1 else (r + 1) * tamanho
        limites.append((inicio, fim))

    # liga cada região em sequência pra ela ser conexa por dentro
    conexoes = []
    for inicio, fim in limites:
        for municipio in range(inicio + 1, fim + 1):
            conexoes.append((municipio - 1, municipio, random.randint(1, CUSTO_MAXIMO)))

    # o resto é sorteado sempre dentro da mesma região
    while len(conexoes) < m:
        inicio, fim = random.choice(limites)
        a = random.randint(inicio, fim)
        b = random.randint(inicio, fim)
        if a != b:
            conexoes.append((a, b, random.randint(1, CUSTO_MAXIMO)))

    random.shuffle(conexoes)
    return conexoes


# grava no mesmo formato do rede.txt
def salvar(caminho, n, conexoes):
    with open(caminho, "w", encoding="utf-8") as arquivo:
        arquivo.write(f"{n} {len(conexoes)}\n")
        for a, b, c in conexoes:
            arquivo.write(f"{a} {b} {c}\n")


def main():
    pasta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dados")
    os.makedirs(pasta, exist_ok=True)

    for nome, n, m in CENARIOS:
        salvar(os.path.join(pasta, nome), n, gerar_rede_conectada(n, m))
        print(f"dados/{nome}: {n} municípios, {m} conexões")

    salvar(os.path.join(pasta, "desconectada.txt"), 1000, gerar_rede_desconectada())
    print("dados/desconectada.txt: 1000 municípios, 5000 conexões "
          "(3 regiões sem ligação entre si + 5 municípios isolados)")


if __name__ == "__main__":
    main()
