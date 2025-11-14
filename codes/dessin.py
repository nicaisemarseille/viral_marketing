import networkx as nx
import matplotlib.pyplot as plt
import math

def create_circle_graph(num_nodes):
    G = nx.Graph()

    # Ajouter le nœud central
    G.add_node(0)

    # Ajouter les nœuds en cercle autour du nœud central
    for i in range(1, num_nodes + 1):
        angle = 2 * math.pi * i / num_nodes
        x = math.cos(angle)
        y = math.sin(angle)
        G.add_node(i)
        G.add_edge(0, i)  # Relier le nœud central au nœud sur le contour

    # Relier les nœuds sur le contour à leurs deux voisins sur le contour
    for i in range(1, num_nodes):
        G.add_edge(i, i + 1)
    G.add_edge(num_nodes, 1)

    return G

def draw_graph(graph):
    pos = nx.circular_layout(graph, center=[0, 0])
    node_colors = ['red' if node in [1,2,3,4] else 'skyblue' for node in graph.nodes()]
    nx.draw(graph, pos, with_labels=True, font_weight='bold', node_size=700, node_color=node_colors, font_color='black', font_size=8)
    plt.show()

# Créer le graphe avec 10 nœuds sur le contour
num_nodes_on_contour = 11
graph = create_circle_graph(num_nodes_on_contour)

# Dessiner le graphe
draw_graph(graph)
