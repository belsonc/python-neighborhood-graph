import networkx as nx
import json
from typing import Dict

class NeighborhoodGraph:
    def __init__(self):
        self.graph = nx.Graph()

    def clear(self):
        """Clear the graph"""
        self.graph.clear()

    def add_node(self, node_id: str, label: str = None, node_type: str = None):
        self.graph.add_node(node_id, label=label or node_id, type=node_type)

    def add_edge(self, source: str, target: str):
        self.graph.add_edge(source, target)

    def get_neighborhood(self, node_id: str, max_distance: int = 3) -> Dict[str, int]:
        if node_id not in self.graph:
            return {node_id: 0}

        neighborhood = {node_id: 0}
        current_layer = {node_id}
        visited = {node_id}

        for distance in range(1, max_distance + 1):
            next_layer = set()
            for node in current_layer:
                for neighbor in self.graph.neighbors(node):
                    if neighbor not in visited:
                        neighborhood[neighbor] = distance
                        visited.add(neighbor)
                        next_layer.add(neighbor)
            current_layer = next_layer
            if not current_layer:
                break

        return neighborhood

    def to_cytoscape_json(self) -> Dict:
        elements = []
        for node in self.graph.nodes():
            elements.append({
                'data': {
                    'id': node, 
                    'label': self.graph.nodes[node].get('label', node),
                    'type': self.graph.nodes[node].get('type', '')
                }
            })
        for source, target in self.graph.edges():
            elements.append({
                'data': {'id': f'{source}-{target}', 'source': source, 'target': target}
            })
        return {'elements': elements}

    def load_from_json_dict(self, data: Dict):
        """Load from dictionary"""
        for node in data.get('nodes', []):
            node_id = node.get('id') or node.get('name')
            label = node.get('label') or node.get('name')
            self.add_node(node_id, label)

        for edge in data.get('edges', []):
            self.add_edge(edge['source'], edge['target'])

    def load_from_json(self, filepath: str):
        """Load graph from JSON file"""
        with open(filepath, 'r', encoding='utf-8-sig') as f:
            content = f.read()
        if not content.strip():
            raise ValueError(f'Graph file is empty: {filepath}')
        data = json.loads(content)
        self.load_from_json_dict(data)

    def save_to_json(self, filepath: str):
        data = {
            'nodes': [{'id': node, 'label': self.graph.nodes[node].get('label', node)} for node in self.graph.nodes()],
            'edges': [{'source': s, 'target': t} for s, t in self.graph.edges()]
        }
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)