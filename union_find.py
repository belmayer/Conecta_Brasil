class UnionFind:
    def __init__(self, n, compressao=True):
        # posição zero sobra pra pai de 3 ser o município 3 mesmo
        # cada um começa sendo pai de si mesmo, igual na aula
        self.pai = list(range(n + 1))
        self.rank = [0] * (n + 1)

        # começa com n grupos e cai um a cada união, vai pro historico
        self.grupos = n

        # desligar só serve pra comparar com a versão da aula nos experimentos
        self.compressao = compressao

    # acha a raiz do grupo do município
    def find(self, i):
        if self.pai[i] == i:
            return i
        if self.compressao:
            # compressão de caminho, na volta todo mundo aponta direto pra raiz
            self.pai[i] = self.find(self.pai[i])
            return self.pai[i]
        return self.find(self.pai[i])

    # junta os dois grupos, devolve false se já estavam juntos
    def union(self, x, y):
        raiz_x = self.find(x)
        raiz_y = self.find(y)

        # mesma raiz quer dizer mesmo grupo, ia fechar circuito
        if raiz_x == raiz_y:
            return False

        # união por rank da aula, a árvore mais baixa vai pra baixo da mais alta
        # assim a altura fica no máximo log de n
        if self.rank[raiz_x] < self.rank[raiz_y]:
            self.pai[raiz_x] = raiz_y
        elif self.rank[raiz_x] > self.rank[raiz_y]:
            self.pai[raiz_y] = raiz_x
        else:
            self.pai[raiz_y] = raiz_x
            self.rank[raiz_x] += 1

        self.grupos -= 1
        return True

    # diz se dois municípios estão no mesmo grupo
    def conectados(self, a, b):
        return self.find(a) == self.find(b)

    # monta a lista de grupos juntando os municípios pela raiz
    def listar_grupos(self):
        por_raiz = {}
        for municipio in range(1, len(self.pai)):
            raiz = self.find(municipio)
            if raiz not in por_raiz:
                por_raiz[raiz] = []
            por_raiz[raiz].append(municipio)
        return list(por_raiz.values())


if __name__ == "__main__":
    uf = UnionFind(7)
    print(f"Início: {uf.grupos} grupos -> {uf.listar_grupos()}")
    for a, b in [(6, 7), (5, 6), (1, 3), (4, 5), (3, 4), (1, 2)]:
        uf.union(a, b)
        print(f"Unir {a}-{b}: {uf.grupos} grupos -> {uf.listar_grupos()}")
    print(f"1 e 7 conectados? {uf.conectados(1, 7)}")
