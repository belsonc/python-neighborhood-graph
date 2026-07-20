# Neighborhood Graph Visualization Project

This project implements a neighborhood graph visualization tool that allows users to interactively explore graph structures. The application highlights nodes based on their proximity to a selected node, providing a clear visual representation of relationships within the graph.

## Project Structure

```
python-neighborhood-graph
├── src
│   ├── app.py             # Main entry point of the application
│   ├── graph.py           # Graph structure and neighbor retrieval logic
│   ├── viz.py             # Visualization logic for rendering the graph
│   ├── templates
│   │   └── index.html     # HTML template for the graph visualization
│   └── static
│       ├── js
│       │   └── main.js    # JavaScript for managing user interactions
│       └── css
│           └── styles.css  # CSS styles for the application
├── data
│   └── sample_graph.json   # Sample graph data in JSON format
├── tests
│   └── test_graph.py       # Unit tests for graph functionality
├── requirements.txt         # Required Python packages
├── pyproject.toml          # Project configuration file
└── README.md               # Project documentation
```

## Features

- **Interactive Graph Visualization**: Users can click on nodes to highlight their neighbors.
- **Dynamic Highlighting**: Nodes one step away are highlighted in green, two steps away in yellow, and so on.
- **Modular Design**: The project is structured into separate files for easy maintenance and scalability.

## Setup Instructions

1. Clone the repository:
   ```
   git clone <repository-url>
   cd python-neighborhood-graph
   ```

2. Install the required packages:
   ```
   pip install -r requirements.txt
   ```

3. Run the application:
   ```
   python src/app.py
   ```

4. Open your web browser and navigate to `http://localhost:5000` to view the graph visualization.

## Usage

- Click on any node in the graph to see its neighbors highlighted based on their distance.
- The application uses a sample graph provided in `data/sample_graph.json`, but you can modify this file to use your own graph data.

## Contributing

Contributions are welcome! Please open an issue or submit a pull request for any enhancements or bug fixes.

## License

This project is licensed under the MIT License. See the LICENSE file for more details.