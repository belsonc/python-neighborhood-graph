from flask import render_template
import json
import networkx as nx

def load_graph_from_json(file_path):
    with open(file_path) as f:
        data = json.load(f)
    G = nx.Graph()
    for node in data['nodes']:
        G.add_node(node['id'])
    for edge in data['edges']:
        G.add_edge(edge['source'], edge['target'])
    return G

def render_graph(G):
    return nx.node_link_data(G)

def highlight_neighbors(graph_data, selected_node):
    neighbors = list(graph_data['nodes'][selected_node]['neighbors'])
    highlighted_nodes = {
        'one_away': [],
        'two_away': []
    }
    
    for neighbor in neighbors:
        highlighted_nodes['one_away'].append(neighbor)
        for second_neighbor in graph_data['nodes'][neighbor]['neighbors']:
            if second_neighbor not in highlighted_nodes['one_away'] and second_neighbor != selected_node:
                highlighted_nodes['two_away'].append(second_neighbor)

    return highlighted_nodes

def get_graph_data(file_path):
    G = load_graph_from_json(file_path)
    return render_graph(G)