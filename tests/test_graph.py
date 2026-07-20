import unittest
from src.graph import Graph

class TestGraph(unittest.TestCase):

    def setUp(self):
        self.graph = Graph()
        self.graph.add_node("A")
        self.graph.add_node("B")
        self.graph.add_node("C")
        self.graph.add_edge("A", "B")
        self.graph.add_edge("A", "C")

    def test_add_node(self):
        self.graph.add_node("D")
        self.assertIn("D", self.graph.nodes)

    def test_add_edge(self):
        self.graph.add_edge("B", "C")
        self.assertIn("C", self.graph.neighbors("B"))

    def test_neighbors_one_away(self):
        neighbors = self.graph.get_neighbors("A", 1)
        self.assertEqual(set(neighbors), {"B", "C"})

    def test_neighbors_two_away(self):
        self.graph.add_node("D")
        self.graph.add_edge("B", "D")
        neighbors = self.graph.get_neighbors("A", 2)
        self.assertEqual(set(neighbors), {"B", "C", "D"})

    def test_non_existent_node(self):
        neighbors = self.graph.get_neighbors("X", 1)
        self.assertEqual(neighbors, [])

if __name__ == '__main__':
    unittest.main()