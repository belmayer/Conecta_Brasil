import itertools
import os
import random
import tempfile
import unittest

from main import estao_conectados, montar_historico, montar_relatorio
from leitura import carregar_rede
from union_find import UnionFind

EXEMPLO_ENUNCIADO = """7 11
1 2 8
1 3 5
2 3 9
2 4 11
3 4 7
3 5 12
4 5 6
4 6 10
5 6 4
5 7 13
6 7 3
"""


# cria arquivo temporário com a rede e roda leitura e kruskal
class BaseTeste(unittest.TestCase):

    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.pasta.cleanup()

    def criar_arquivo(self, conteudo):
        caminho = os.path.join(self.pasta.name, "rede.txt")
        with open(caminho, "w", encoding="utf-8") as f:
            f.write(conteudo)
        return caminho

    def rodar(self, conteudo):
        g, m = carregar_rede(self.criar_arquivo(conteudo))
        return g, m, g.kruskal()

    # confere se é árvore geradora, n menos 1 arestas e todo mundo alcançável
    # usa busca em largura pra não depender do próprio union find
    def assert_sem_circuito_e_conexa(self, n, arestas):
        self.assertEqual(len(arestas), n - 1)
        vizinhos = {i: [] for i in range(1, n + 1)}
        for w, u, v in arestas:
            vizinhos[u].append(v)
            vizinhos[v].append(u)
        visitados = {1}
        fila = [1]
        while fila:
            atual = fila.pop()
            for viz in vizinhos[atual]:
                if viz not in visitados:
                    visitados.add(viz)
                    fila.append(viz)
        self.assertEqual(len(visitados), n)


# rede conectada usando o exemplo do enunciado
class TesteRedeConectada(BaseTeste):

    def setUp(self):
        super().setUp()
        self.g, self.m, self.r = self.rodar(EXEMPLO_ENUNCIADO)

    def test_conexoes_selecionadas_iguais_ao_enunciado(self):
        esperado = [[3, 6, 7], [4, 5, 6], [5, 1, 3], [6, 4, 5], [7, 3, 4], [8, 1, 2]]
        self.assertEqual(self.r["resultado"], esperado)

    def test_custos_e_economia(self):
        self.assertTrue(self.r["viavel"])
        self.assertEqual(self.r["custo_total"], 33)
        self.assertEqual(self.r["custo_original"], 88)
        self.assertEqual(self.r["economia"], 55)
        self.assertAlmostEqual(self.r["percentual"], 62.5)

    def test_e_uma_arvore_geradora(self):
        self.assert_sem_circuito_e_conexa(7, self.r["resultado"])

    def test_historico_grupos_restantes(self):
        restantes = [h[3] for h in self.r["historico"]]
        self.assertEqual(restantes, [6, 5, 4, 3, 2, 1])

    def test_descartadas_somam_m_menos_selecionadas(self):
        d = self.r["descartes"]
        total = d["lacos"] + d["duplicadas"] + d["ciclo"] + d["nao_analisadas"]
        self.assertEqual(total, self.m - len(self.r["resultado"]))

    def test_texto_do_relatorio_igual_ao_enunciado(self):
        texto = montar_relatorio(self.g, self.m, self.r)
        for linha in ["=== CONECTA BRASIL ===", "Municípios analisados: 7",
                      "Conexões disponíveis: 11", "6 - 7 | Custo: 3",
                      "1 - 2 | Custo: 8", "Total de conexões: 6", "Custo total: 33",
                      "Custo de todas as conexões: 88", "Economia obtida: 55",
                      "Economia percentual: 62,50%",
                      "Situação: REDE COMPLETAMENTE CONECTADA"]:
            self.assertIn(linha + "\n", texto)

    def test_texto_do_historico_igual_ao_enunciado(self):
        texto = montar_historico(self.r)
        self.assertTrue(texto.startswith(
            "Conexão: 6 - 7\nCusto: 3\nGrupos independentes restantes: 6\n\n"
            "Conexão: 5 - 6\nCusto: 4\nGrupos independentes restantes: 5\n"))
        self.assertTrue(texto.endswith(
            "Conexão: 1 - 2\nCusto: 8\nGrupos independentes restantes: 1\n"))


# duas regiões sem ligação, uma com 1 2 3 e outra com 4 5
class TesteRedeDesconectada(BaseTeste):

    def setUp(self):
        super().setUp()
        self.g, self.m, self.r = self.rodar("5 4\n1 2 4\n2 3 2\n1 3 9\n4 5 7\n")

    def test_projeto_inviavel(self):
        self.assertFalse(self.r["viavel"])
        self.assertIsNone(self.r["economia"])

    def test_grupos_isolados(self):
        grupos = sorted(sorted(g) for g in self.r["grupos_isolados"])
        self.assertEqual(grupos, [[1, 2, 3], [4, 5]])

    # árvore mínima de cada região, a 1 3 fecharia circuito
    def test_floresta_geradora_minima(self):
        self.assertEqual(sorted(self.r["resultado"]), [[2, 2, 3], [4, 1, 2], [7, 4, 5]])
        self.assertEqual(self.r["custo_total"], 13)
        self.assertEqual(self.r["descartes"]["ciclo"], 1)

    def test_relatorio_mostra_inviavel_sem_economia(self):
        texto = montar_relatorio(self.g, self.m, self.r)
        self.assertIn("Situação: PROJETO INVIÁVEL", texto)
        self.assertIn("Grupo 1 (3 municípios): 1, 2, 3", texto)
        self.assertIn("Grupo 2 (2 municípios): 4, 5", texto)
        self.assertNotIn("Economia", texto)

    # mesma rede dos experimentos, 3 regiões e 5 isolados dão 8 grupos
    def test_arquivo_gerado_de_rede_desconectada(self):
        from gerar_dados import gerar_rede_desconectada, salvar
        caminho = os.path.join(self.pasta.name, "desc.txt")
        salvar(caminho, 1000, gerar_rede_desconectada())
        r = carregar_rede(caminho)[0].kruskal()
        self.assertFalse(r["viavel"])
        self.assertEqual(len(r["grupos_isolados"]), 8)
        self.assertEqual(len(r["resultado"]), 995 - 3)


class TesteMesmoCusto(BaseTeste):

    # tudo custo 5, qualquer árvore dá 15
    def test_todas_com_mesmo_custo(self):
        _, _, r = self.rodar("4 5\n1 2 5\n2 3 5\n3 4 5\n4 1 5\n1 3 5\n")
        self.assertEqual(r["custo_total"], 15)
        self.assert_sem_circuito_e_conexa(4, r["resultado"])

    # sorted é estável então no empate vale a ordem do arquivo
    def test_empate_respeita_ordem_do_arquivo(self):
        _, _, r = self.rodar("3 3\n2 3 1\n1 2 1\n1 3 1\n")
        self.assertEqual(r["resultado"], [[1, 2, 3], [1, 1, 2]])

    def test_empate_com_custos_diferentes_misturados(self):
        _, _, r = self.rodar("4 5\n1 2 2\n2 3 2\n3 4 1\n1 4 9\n1 3 2\n")
        self.assertEqual(r["custo_total"], 5)
        self.assert_sem_circuito_e_conexa(4, r["resultado"])


class TesteMunicipioIsolado(BaseTeste):

    # o 4 não aparece em nenhuma linha
    def test_municipio_sem_nenhuma_conexao(self):
        _, _, r = self.rodar("4 3\n1 2 1\n2 3 1\n1 3 5\n")
        self.assertFalse(r["viavel"])
        grupos = sorted(sorted(g) for g in r["grupos_isolados"])
        self.assertEqual(grupos, [[1, 2, 3], [4]])

    # o 3 só tem laço então continua sozinho
    def test_municipio_so_com_laco_continua_isolado(self):
        _, _, r = self.rodar("3 2\n1 2 4\n3 3 1\n")
        self.assertFalse(r["viavel"])
        self.assertIn([3], r["grupos_isolados"])
        self.assertEqual(r["descartes"]["lacos"], 1)


class TesteArquivoInvalido(BaseTeste):

    # confere se deu erro e se a mensagem é a certa
    def assert_erro(self, conteudo, trecho):
        with self.assertRaises(ValueError) as ctx:
            carregar_rede(self.criar_arquivo(conteudo))
        self.assertIn(trecho, str(ctx.exception))

    def test_custo_zero_ou_negativo(self):
        self.assert_erro("3 1\n1 2 0\n", "custo deve ser inteiro positivo")
        self.assert_erro("3 1\n1 2 -4\n", "custo deve ser inteiro positivo")

    def test_municipio_fora_do_intervalo(self):
        self.assert_erro("3 1\n1 9 5\n", "entre 1 e 3")
        self.assert_erro("3 1\n0 2 5\n", "entre 1 e 3")

    def test_quantidade_de_linhas_diferente_de_m(self):
        self.assert_erro("3 2\n1 2 5\n", "M = 2")
        self.assert_erro("3 1\n1 2 5\n2 3 4\n", "M = 1")

    def test_valor_nao_inteiro(self):
        self.assert_erro("3 1\n1 x 5\n", "números inteiros")
        self.assert_erro("3 1\n1 2 5.5\n", "números inteiros")

    def test_linha_com_numeros_faltando(self):
        self.assert_erro("3 1\n1 2\n", "esperados 3 números")

    def test_arquivo_vazio(self):
        self.assert_erro("", "Arquivo vazio")

    def test_arquivo_inexistente(self):
        with self.assertRaises(FileNotFoundError):
            carregar_rede(os.path.join(self.pasta.name, "nao_existe.txt"))


class TesteConsultas(BaseTeste):

    def test_consultas_no_exemplo(self):
        _, _, r = self.rodar(EXEMPLO_ENUNCIADO)
        self.assertTrue(estao_conectados(r, 1, 7))
        self.assertTrue(estao_conectados(r, 2, 6))
        self.assertTrue(estao_conectados(r, 4, 4))

    def test_consultas_na_rede_desconectada(self):
        _, _, r = self.rodar("5 4\n1 2 4\n2 3 2\n1 3 9\n4 5 7\n")
        self.assertTrue(estao_conectados(r, 1, 3))
        self.assertTrue(estao_conectados(r, 4, 5))
        self.assertFalse(estao_conectados(r, 3, 4))
        self.assertFalse(estao_conectados(r, 1, 5))

    # a 1 3 não é escolhida mas 1 e 3 continuam ligados pelo 2
    def test_consulta_usa_so_conexoes_selecionadas(self):
        _, _, r = self.rodar("3 3\n1 2 1\n2 3 1\n1 3 50\n")
        self.assertEqual(len(r["resultado"]), 2)
        self.assertTrue(estao_conectados(r, 1, 3))
        self.assertEqual(r["grupos"].grupos, 1)


class TesteDuplicadasELacos(BaseTeste):

    # fica a de custo 5 mas o custo original soma as três linhas
    def test_duplicada_fica_a_mais_barata_e_custo_original_conta_todas(self):
        g, _, r = self.rodar("3 3\n1 2 10\n1 2 5\n2 3 20\n")
        self.assertEqual(g.grafo, [[5, 1, 2], [20, 2, 3]])
        self.assertEqual(r["custo_total"], 25)
        self.assertEqual(r["custo_original"], 35)
        self.assertEqual(r["economia"], 10)
        self.assertEqual(r["descartes"]["duplicadas"], 1)

    def test_duplicada_invertida(self):
        g, _, _ = self.rodar("2 2\n1 2 7\n2 1 3\n")
        self.assertEqual(g.grafo, [[3, 1, 2]])
        self.assertEqual(g.duplicadas, 1)

    def test_um_municipio_sem_conexoes(self):
        _, _, r = self.rodar("1 0\n")
        self.assertTrue(r["viavel"])
        self.assertEqual(r["custo_total"], 0)
        self.assertEqual(r["resultado"], [])


class TesteUnionFind(unittest.TestCase):

    def test_find_union_e_contador_de_grupos(self):
        uf = UnionFind(5)
        self.assertEqual(uf.grupos, 5)
        self.assertTrue(uf.union(1, 2))
        self.assertTrue(uf.union(3, 4))
        self.assertEqual(uf.grupos, 3)
        self.assertEqual(uf.find(1), uf.find(2))
        self.assertNotEqual(uf.find(1), uf.find(3))

    def test_union_no_mesmo_grupo_e_recusado(self):
        uf = UnionFind(3)
        uf.union(1, 2)
        uf.union(2, 3)
        self.assertFalse(uf.union(1, 3))
        self.assertEqual(uf.grupos, 1)

    def test_compressao_deixa_todos_perto_da_raiz(self):
        uf = UnionFind(1000)
        for i in range(2, 1001):
            uf.union(1, i)
        for i in range(1, 1001):
            uf.find(i)
        raiz = uf.find(1)
        self.assertTrue(all(uf.pai[i] == raiz for i in range(1, 1001)))

    # só com o rank da aula a altura não passa de log de n, que aqui é 12
    def test_altura_limitada_por_log_n_sem_compressao(self):
        random.seed(3)
        uf = UnionFind(4096, compressao=False)
        while uf.grupos > 1:
            uf.union(random.randint(1, 4096), random.randint(1, 4096))
        self.assertLessEqual(max(uf.rank), 12)


# compara com força bruta em redes aleatórias, mesma ideia do guloso vs força bruta da aula
class TesteForcaBruta(BaseTeste):

    # testa todas as combinações de n menos 1 conexões e pega a mais barata sem circuito
    def custo_forca_bruta(self, n, arestas):
        melhor = None
        for combinacao in itertools.combinations(arestas, n - 1):
            uf = UnionFind(n)
            if all(uf.union(u, v) for w, u, v in combinacao):
                custo = sum(w for w, u, v in combinacao)
                if melhor is None or custo < melhor:
                    melhor = custo
        return melhor

    def test_kruskal_igual_forca_bruta(self):
        random.seed(2026)
        for _ in range(30):
            n = random.randint(2, 6)
            m = random.randint(1, 9)
            linhas = [f"{random.randint(1, n)} {random.randint(1, n)} "
                      f"{random.randint(1, 5)}" for _ in range(m)]
            g, _, r = self.rodar(f"{n} {m}\n" + "\n".join(linhas) + "\n")
            esperado = self.custo_forca_bruta(n, g.grafo)
            if esperado is None:
                self.assertFalse(r["viavel"])
            else:
                self.assertTrue(r["viavel"])
                self.assertEqual(r["custo_total"], esperado)

    def test_compressao_nao_muda_o_resultado(self):
        from gerar_dados import gerar_rede_conectada, salvar
        caminho = os.path.join(self.pasta.name, "b.txt")
        salvar(caminho, 2000, gerar_rede_conectada(2000, 10000))
        g, _ = carregar_rede(caminho)
        com = g.kruskal(compressao=True)
        sem = g.kruskal(compressao=False)
        self.assertEqual(com["custo_total"], sem["custo_total"])
        self.assertEqual(com["resultado"], sem["resultado"])
        self.assert_sem_circuito_e_conexa(2000, com["resultado"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
