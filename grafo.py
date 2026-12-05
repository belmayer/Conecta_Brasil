from union_find import UnionFind


class Grafo:
    def __init__(self, num_vertices):
        self.num_vertices = num_vertices
        # lista de arestas igual a da aula, cada uma é peso, u, v
        self.grafo = []

        # guarda onde cada par está na lista pra achar duplicada rápido
        self.posicao_aresta = {}

        self.lacos = 0
        self.duplicadas = 0

        # soma de todas as conexões do arquivo, usada na economia
        self.custo_original = 0

    # adiciona a conexão tratando laço e duplicada
    def adicionar_aresta(self, u, v, w):
        # soma antes de descartar pra não perder o custo original
        self.custo_original += w

        # laço não liga nada, descarta
        if u == v:
            self.lacos += 1
            return

        # ligação vale nos dois sentidos, sempre guardo com o menor primeiro
        if u > v:
            u, v = v, u

        # par repetido fica só com o mais barato
        if (u, v) in self.posicao_aresta:
            self.duplicadas += 1
            indice = self.posicao_aresta[(u, v)]
            if w < self.grafo[indice][0]:
                self.grafo[indice][0] = w
            return

        self.posicao_aresta[(u, v)] = len(self.grafo)
        self.grafo.append([w, u, v])

    # kruskal da aula, ordena pelo custo e só aceita aresta que une grupos diferentes
    def kruskal(self, compressao=True):
        resultado = []
        historico = []
        i, e, custo_total = 0, 0, 0
        rejeitadas_ciclo = 0

        # lista ordenada separada pra não bagunçar posicao_aresta
        L = sorted(self.grafo, key=lambda item: item[0])

        # cada município começa sozinho no seu grupo
        grupos = UnionFind(self.num_vertices, compressao)

        # para quando já tem n menos 1 arestas ou quando acabam as arestas
        # a segunda condição vem do slide e evita erro na rede desconectada
        while e < self.num_vertices - 1 and i < len(L):
            w, u, v = L[i]
            i += 1
            x = grupos.find(u)
            y = grupos.find(v)
            if x != y:
                e += 1
                resultado.append([w, u, v])
                custo_total += w
                grupos.union(x, y)
                historico.append([u, v, w, grupos.grupos])
            else:
                # mesmo grupo, ia fechar circuito
                rejeitadas_ciclo += 1

        # só é viável se sobrou um grupo só
        viavel = grupos.grupos == 1

        # economia só quando a rede fecha
        economia = self.custo_original - custo_total if viavel else None
        if viavel and self.custo_original > 0:
            percentual = economia / self.custo_original * 100
        else:
            percentual = 0.0 if viavel else None

        return {
            "resultado": resultado,
            "custo_total": custo_total,
            "historico": historico,
            "viavel": viavel,
            "grupos_isolados": None if viavel else grupos.listar_grupos(),
            "custo_original": self.custo_original,
            "economia": economia,
            "percentual": percentual,
            "descartes": {
                "lacos": self.lacos,
                "duplicadas": self.duplicadas,
                "ciclo": rejeitadas_ciclo,
                # sobraram na lista porque o laço parou antes
                "nao_analisadas": len(L) - i,
            },
            # estrutura final só com as conexões escolhidas, usada nas consultas
            "grupos": grupos,
        }


if __name__ == "__main__":
    import sys
    from leitura import carregar_rede

    caminho = sys.argv[1] if len(sys.argv) > 1 else "rede.txt"
    g, m = carregar_rede(caminho)
    r = g.kruskal()
    for w, u, v in r["resultado"]:
        print(f"{u} - {v} | Custo: {w}")
    print(f"Custo total: {r['custo_total']} | Viável: {r['viavel']}")
    print(f"Economia: {r['economia']} ({r['percentual']})")
    print(f"Descartes: {r['descartes']}")
    if not r["viavel"]:
        print(f"Grupos isolados: {r['grupos_isolados']}")
