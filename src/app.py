import os
import csv
import json
import io
from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
from graph import NeighborhoodGraph

app = Flask(__name__, template_folder='templates', static_folder='static')
CORS(app)

graph = NeighborhoodGraph()
graph_loaded = False

def load_sample_graph():
    global graph_loaded
    if graph_loaded:
        return

    current_dir = os.path.dirname(os.path.abspath(__file__))
    sample_data = os.path.normpath(os.path.join(current_dir, '..', 'data', 'sample_graph.json'))
    print(f'Loading graph from: {sample_data}')

    if os.path.exists(sample_data):
        graph.load_from_json(sample_data)
        print(f'Loaded {graph.graph.number_of_nodes()} nodes and {graph.graph.number_of_edges()} edges')
        graph_loaded = True
    else:
        print('sample_graph.json not found')

@app.before_request
def ensure_graph_loaded():
    load_sample_graph()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/graph')
def get_graph():
    return jsonify(graph.to_cytoscape_json())

@app.route('/api/neighborhood/<path:node_id>')
def get_neighborhood(node_id):
    return jsonify({'center': node_id, 'neighborhood': graph.get_neighborhood(node_id, 3)})

@app.route('/api/upload', methods=['POST'])
def upload_graph():
    """Upload and parse CSV or JSON files to rebuild the graph"""
    if 'files' not in request.files:
        return jsonify({'error': 'No files provided'}), 400
    
    files = request.files.getlist('files')
    if not files or len(files) == 0:
        return jsonify({'error': 'No files selected'}), 400
    
    try:
        graph.clear()
        
        elements_data = None
        connections_data = None
        
        # Parse uploaded files
        for file in files:
            filename = file.filename.lower()
            content = file.read().decode('utf-8')
            
            if 'element' in filename and filename.endswith('.csv'):
                elements_data = content
            elif 'connection' in filename and filename.endswith('.csv'):
                connections_data = content
            elif filename.endswith('.json'):
                data = json.loads(content)
                graph.load_from_json_dict(data)
        
        # Process elements.csv (nodes with type/label)
        if elements_data:
            reader = csv.DictReader(io.StringIO(elements_data))
            if reader.fieldnames is None or 'label' not in reader.fieldnames:
                return jsonify({'error': 'elements.csv must have column: label'}), 400
            
            for row in reader:
                node_id = row['label'].strip()
                node_type = row.get('type', '').strip() or None
                graph.add_node(node_id, label=node_id, node_type=node_type)
        
        # Process connections.csv (edges)
        if connections_data:
            reader = csv.DictReader(io.StringIO(connections_data))
            
            # Support both 'from/to' and 'source/target'
            fieldnames = reader.fieldnames
            if fieldnames is None or ('from' not in fieldnames and 'source' not in fieldnames):
                return jsonify({'error': 'connections.csv must have columns: from, to (or source, target)'}), 400
            
            source_col = 'from' if 'from' in fieldnames else 'source'
            target_col = 'to' if 'to' in fieldnames else 'target'
            
            for row in reader:
                source = row[source_col].strip()
                target = row[target_col].strip()
                
                # Ensure nodes exist
                if source not in graph.graph:
                    graph.add_node(source, source)
                if target not in graph.graph:
                    graph.add_node(target, target)
                
                graph.add_edge(source, target)
        
        node_count = graph.graph.number_of_nodes()
        edge_count = graph.graph.number_of_edges()
        return jsonify({
            'status': 'success',
            'nodes': node_count,
            'edges': edge_count,
            'message': f'Loaded {node_count} nodes and {edge_count} edges'
        })
    
    except json.JSONDecodeError as e:
        return jsonify({'error': f'Invalid JSON: {str(e)}'}), 400
    except Exception as e:
        return jsonify({'error': f'Error parsing file: {str(e)}'}), 400

if __name__ == '__main__':
    app.run(debug=True, port=5000)