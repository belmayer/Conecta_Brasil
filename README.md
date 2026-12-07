# Operação Conecta Brasil - Questão 2

Seleção das conexões de fibra óptica de **menor custo total** que interligam todos os municípios, usando o **Algoritmo de Kruskal** com uma estrutura **Union-Find** própria (união por rank + compressão de caminho).

Python 3 puro: só biblioteca padrão, nada a instalar.

## Como executar

```bash
# 1. Programa principal (lê rede.txt desta pasta)
python3 main.py

# Outro arquivo de entrada
python3 main.py caminho/para/outra_rede.txt

# Com consultas de conectividade (RF10): digite "1 7", linha vazia para sair
python3 main.py rede.txt --consultar

# 2. Gerar os conjuntos de dados dos experimentos (pasta dados/)
python3 gerar_dados.py

# 3. Rodar os experimentos (gera resultados_experimentos.txt)
python3 experimentos.py

# 4. Rodar os testes automatizados
python3 -m unittest -v test_main

# 5. Rodar os casos de teste do professor (gera resultados_testes/)
python3 rodar_testes.py
```

## Entrada (`rede.txt`)

```
N M        <- quantidade de municípios e de conexões
A B C      <- M linhas: municípios A e B (1..N) e custo C (inteiro positivo)
```

## Saídas

| Saída | Conteúdo |
|---|---|
| tela e `resultado.txt` | conexões selecionadas, custo total, economia e situação (formato da seção 6) |
| `historico.txt` | cada conexão escolhida, seu custo e os grupos independentes restantes (RF07) |

Se a rede não puder ser totalmente interligada, o programa informa **PROJETO INVIÁVEL** e lista os grupos de municípios isolados (RF08).

## Arquivos

| Arquivo | Papel |
|---|---|
| `main.py` | programa principal: saída, arquivos e consultas |
| `grafo.py` | classe `Grafo` (lista de arestas e `kruskal()`), baseada no código da aula |
| `union_find.py` | classe `UnionFind` (`pai`, `rank`, `find`, `union`) |
| `leitura.py` | leitura e validação do arquivo de entrada |
| `gerar_dados.py` | gera os cenários A, B, C e a rede desconectada |
| `experimentos.py` | mede tempo, memória e métricas de cada cenário |
| `test_main.py` | 36 testes automatizados (`unittest`) |
| `rodar_testes.py` | roda todos os casos de teste do professor e guarda o resultado de cada um |
| `testes_professor/` | casos de teste do repositório do professor (q2_conecta) |
| `resultados_testes/` | resultado, histórico e resumo de cada caso de teste |
| `rede.txt` | exemplo do enunciado (7 municípios, 11 conexões) |
| `Relatório Técnico - Operação Conecta Brasil.pdf` | relatório técnico |
| `resultados_experimentos.txt` | resultados gerados pelos experimentos |

## Exemplo de saída

```
=== CONECTA BRASIL ===

Municípios analisados: 7
Conexões disponíveis: 11

Conexões selecionadas:

6 - 7 | Custo: 3
5 - 6 | Custo: 4
1 - 3 | Custo: 5
4 - 5 | Custo: 6
3 - 4 | Custo: 7
1 - 2 | Custo: 8

------------------------------

Total de conexões: 6
Custo total: 33

Custo de todas as conexões: 88
Economia obtida: 55
Economia percentual: 62,50%

Situação: REDE COMPLETAMENTE CONECTADA
```
