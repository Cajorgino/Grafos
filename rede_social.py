# Docstring: descrição geral do programa (trabalho de grafos em rede social)
"""
Redes sociais com grafos — dígrafo ponderado, BFS, PageRank e centralidade.
Conforme fundamentação teórica do trabalho (NetworkX + Matplotlib).
"""

# Importa NetworkX para criar e analisar grafos
import networkx as nx
# Importa Matplotlib para desenhar os gráficos
import matplotlib.pyplot as plt
# Importa deque (fila) usada no algoritmo BFS — primeiro a entrar, primeiro a sair (FIFO)
from collections import deque

# ---------- ETAPA 1: Criação do dígrafo ponderado ----------

# Lista com os 10 vértices do grafo (cada um é um usuário da rede)
usuarios = [
    "Ana", "Bruno", "Carla", "Diego", "Elisa",  # primeiros usuários
    "Felipe", "Gabriela", "Hugo", "Iris", "João",  # demais usuários
]

# Cria um grafo direcionado vazio (arestas têm direção: A segue B)
G = nx.DiGraph()
# Adiciona todos os usuários como nós (vértices) do grafo
G.add_nodes_from(usuarios)

# ---------- ETAPA 2: Inserção das arestas com pesos ----------

# Lista de conexões: (quem segue, quem é seguido, peso da interação de 1 a 10)
arestas = [
    ("Ana", "Carla", 9), ("Ana", "Bruno", 4),  # Ana segue Carla (peso 9) e Bruno (4)
    ("Bruno", "Carla", 7), ("Bruno", "Diego", 5),  # Bruno segue Carla e Diego
    ("Carla", "Elisa", 8), ("Carla", "Felipe", 6),  # Carla segue Elisa e Felipe
    ("Diego", "Carla", 9), ("Diego", "Hugo", 3),  # Diego segue Carla e Hugo
    ("Elisa", "Gabriela", 7), ("Elisa", "João", 5),  # Elisa segue Gabriela e João
    ("Felipe", "Iris", 8), ("Felipe", "Ana", 2),  # Felipe segue Iris e Ana
    ("Gabriela", "Ana", 6), ("Gabriela", "Hugo", 4),  # Gabriela segue Ana e Hugo
    ("Hugo", "Iris", 9), ("Iris", "João", 7),  # Hugo segue Iris; Iris segue João
    ("João", "Bruno", 5), ("João", "Elisa", 8),  # João segue Bruno e Elisa
]
# Insere as 18 arestas direcionadas com seus pesos no grafo G
G.add_weighted_edges_from(arestas)

# Exibe quantos vértices e arestas o grafo possui
print(f"Grafo direcionado ponderado: {G.number_of_nodes()} vértices, {G.number_of_edges()} arestas\n")

# ---------- ETAPA 3: Matriz de adjacência ----------

# Título da seção impressa no terminal
print("Matriz de adjacência (pesos):")
# Converte o grafo em matriz NumPy; linha i → coluna j = peso da aresta i→j (0 se não existe)
matriz = nx.to_numpy_array(G, nodelist=usuarios, weight="weight")
# Imprime o cabeçalho com abreviação dos nomes das colunas
print(f"{'':10}", " ".join(f"{u[:4]:>5}" for u in usuarios))
# Para cada usuário, imprime uma linha da matriz com os pesos para todos os destinos
for nome, linha in zip(usuarios, matriz):
    valores = " ".join(f"{int(v):>5}" for v in linha)  # formata cada peso como inteiro
    print(f"{nome:10} {valores}")  # nome do usuário + linha da matriz
print()  # linha em branco para separar a próxima seção

# ---------- ETAPA 4: BFS — propagação de informação ----------

# Define a função que simula como uma informação se espalha na rede
def bfs_propagacao(grafo, inicio):
    # Dicionário: usuário já alcançado → distância em saltos a partir da origem
    visitados = {inicio: 0}
    # Fila FIFO: começa só com o usuário que publicou a informação
    fila = deque([inicio])
    # Lista com a ordem em que cada usuário recebe a informação
    ordem = [inicio]

    # Enquanto houver usuários na fila aguardando propagar para os seguidores
    while fila:
        atual = fila.popleft()  # retira o primeiro da fila (camada atual da BFS)
        for vizinho in grafo.successors(atual):  # percorre quem é seguido por 'atual'
            if vizinho not in visitados:  # se ainda não recebeu a informação
                visitados[vizinho] = visitados[atual] + 1  # distância = pai + 1 salto
                fila.append(vizinho)  # coloca na fila para propagar depois
                ordem.append(vizinho)  # registra a ordem de alcance

    return ordem, visitados  # devolve ordem de visita e nível (saltos) de cada um


# Usuário que publica a informação (vértice origem da BFS, conforme o trabalho)
origem = "Carla"
# Executa a BFS e guarda a ordem de propagação e o nível de cada usuário
ordem_bfs, niveis = bfs_propagacao(G, origem)

# Imprime o resultado da simulação de propagação
print(f"BFS — propagação a partir de {origem}:")
for usuario in ordem_bfs:  # percorre usuários na ordem em que foram alcançados
    nivel = niveis[usuario]  # quantos saltos desde a origem
    texto = "origem" if nivel == 0 else f"{nivel} salto(s)"  # texto legível do nível
    print(f"  {usuario}: {texto}")  # exibe usuário e distância
print()  # linha em branco

# ---------- ETAPA 5: Centralidade e PageRank (influenciadores) ----------

# Soma dos pesos das arestas que chegam em cada usuário (quem é mais seguido/interagido)
grau_entrada = dict(G.in_degree(weight="weight"))
# Mede quem é “ponte” entre outros pares de usuários (caminhos mínimos)
betweenness = nx.betweenness_centrality(G, normalized=True)
# PageRank: importância considerando quem segue e quão influentes são esses seguidores
pagerank = nx.pagerank(G, weight="weight")

# Cabeçalho da tabela de influenciadores
print("Influenciadores (ordenados por PageRank):")
print(f"{'Usuário':<12} {'Grau in':>8} {'Between.':>10} {'PageRank':>10}")
# Ordena usuários do maior para o menor PageRank e imprime as métricas
for u in sorted(pagerank, key=pagerank.get, reverse=True):
    print(f"{u:<12} {grau_entrada[u]:>8} {betweenness[u]:>10.3f} {pagerank[u]:>10.4f}")

# Encontra o usuário com maior pontuação PageRank
top = max(pagerank, key=pagerank.get)
# Exibe o principal influenciador identificado
print(f"\nMaior influenciador: {top} (PageRank {pagerank[top]:.4f})\n")

# ---------- ETAPA 6: Visualização — dois gráficos separados ----------


# Função auxiliar: posiciona cada nó em camadas horizontais conforme o nível da BFS
def posicao_por_nivel(niveis):
    pos = {}  # dicionário nó → coordenada (x, y) para desenhar
    max_nivel = max(niveis.values())  # maior distância alcançada a partir da origem
    for nivel in range(max_nivel + 1):  # percorre nível 0, 1, 2, ...
        nos = sorted(n for n, nv in niveis.items() if nv == nivel)  # usuários deste nível
        for i, no in enumerate(nos):  # distribui os nós horizontalmente no mesmo nível
            pos[no] = (i - (len(nos) - 1) / 2, -nivel)  # y negativo: origem no topo
    return pos  # retorna posições para o segundo gráfico


# Função auxiliar: escolhe a cor de cada nó no primeiro gráfico
def cor_no(no, origem, top):
    if no == top:  # maior PageRank
        return "#e74c3c"  # vermelho
    if no == origem:  # quem iniciou a BFS
        return "#f39c12"  # laranja
    return "#3498db"  # azul para os demais


# --- Gráfico 1: rede social completa ---
fig1, ax1 = plt.subplots(figsize=(10, 9))  # figura mais alta para caber texto explicativo embaixo
pos_rede = nx.spring_layout(G, seed=42)  # posições dos nós (layout automático, reproduzível)
cores = [cor_no(n, origem, top) for n in G.nodes()]  # lista de cor para cada nó
nx.draw_networkx_nodes(G, pos_rede, ax=ax1, node_color=cores, node_size=800)  # desenha os nós
nx.draw_networkx_labels(G, pos_rede, ax=ax1, font_size=10, font_color="white", font_weight="bold")  # nomes
nx.draw_networkx_edges(
    G, pos_rede, ax=ax1, arrows=True, arrowsize=14,  # arestas direcionadas com setas
    width=[G[u][v]["weight"] * 0.3 for u, v in G.edges()],  # espessura proporcional ao peso
    edge_color="#95a5a6",  # cor cinza das arestas
)
nx.draw_networkx_edge_labels(
    G, pos_rede, ax=ax1,  # desenha o número do peso em cada aresta
    edge_labels={(u, v): d["weight"] for u, v, d in G.edges(data=True)},
    font_size=8,
)
ax1.set_title("Gráfico 1 — Rede completa (quem segue quem e pesos)", fontsize=12)  # título
ax1.axis("off")  # oculta eixos x/y (só o grafo aparece)
fig1.text(
    0.5, 0.02,
    "O que você vê: bolinhas = usuários | setas = quem segue quem | números nas setas = peso da interação (1 a 10)\n"
    "Linhas mais grossas = interação mais forte | Laranja = Carla (origem BFS) | Vermelho = Elisa (maior PageRank) | Azul = demais\n"
    "Este grafo mostra TODA a estrutura da rede — não a ordem em que uma informação se espalha.",
    ha="center", va="bottom", fontsize=8.5, color="#333333",
)
fig1.subplots_adjust(bottom=0.18)  # espaço embaixo para o texto explicativo
fig1.savefig("grafo_1_rede_completa.png", dpi=150, bbox_inches="tight")  # salva imagem PNG

# --- Gráfico 2: árvore de propagação BFS ---
fig2, ax2 = plt.subplots(figsize=(10, 9))  # figura mais alta para caber texto explicativo embaixo
arvore_bfs = nx.bfs_tree(G, origem)  # subgrafo só com arestas usadas na propagação em largura
pos_bfs = posicao_por_nivel(niveis)  # posições em camadas (origem, nível 1, 2, ...)
cores_bfs = ["#f39c12" if n == origem else "#2ecc71" for n in arvore_bfs.nodes()]  # laranja/verde
nx.draw_networkx_nodes(arvore_bfs, pos_bfs, ax=ax2, node_color=cores_bfs, node_size=800)  # nós
nx.draw_networkx_labels(arvore_bfs, pos_bfs, ax=ax2, font_size=10, font_color="white", font_weight="bold")
nx.draw_networkx_edges(arvore_bfs, pos_bfs, ax=ax2, arrows=True, arrowsize=14, width=2, edge_color="#7f8c8d")
for nivel in range(max(niveis.values()) + 1):  # rótulos à esquerda de cada camada
    rotulo = "Origem" if nivel == 0 else f"Nível {nivel}"  # texto do rótulo
    ax2.text(-3.5, -nivel, rotulo, fontsize=9, color="#555", va="center")  # escreve na figura
ax2.set_title(f"Gráfico 2 — Propagação BFS a partir de '{origem}'", fontsize=12)  # título
ax2.axis("off")  # sem eixos
fig2.text(
    0.5, 0.02,
    "O que você vê: simulação de Carla publicando algo — a informação se espalha camada por camada (BFS)\n"
    "Rótulos à esquerda = quantos saltos desde Carla | Mesma linha = receberam no mesmo momento\n"
    "Laranja = Carla (origem) | Verde = quem já recebeu | Sem números = aqui importa a DISTÂNCIA, não o peso\n"
    "Menos setas que o Gráfico 1: só o caminho da primeira vez que cada usuário é alcançado.",
    ha="center", va="bottom", fontsize=8.5, color="#333333",
)
fig2.subplots_adjust(bottom=0.18)  # espaço embaixo para o texto explicativo
fig2.savefig("grafo_2_propagacao_bfs.png", dpi=150, bbox_inches="tight")  # salva segundo PNG

plt.show()  # exibe as duas janelas na tela
print("Gráficos salvos:")  # confirma no terminal onde os arquivos foram gravados
print("  - grafo_1_rede_completa.png")  # caminho do primeiro gráfico
print("  - grafo_2_propagacao_bfs.png")  # caminho do segundo gráfico
