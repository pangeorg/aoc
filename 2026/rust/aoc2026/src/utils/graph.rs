use std::cmp::Ordering;
use std::collections::{BinaryHeap, HashMap, HashSet, VecDeque};
use std::hash::Hash;

pub trait Graph {
    type Node: Clone + Eq + Hash;

    /// Get all neighbors of a node
    fn neighbors(&self, node: &Self::Node) -> Vec<Self::Node>;

    /// Get the weight of an edge (default to 1 for unweighted graphs)
    fn weight(&self, from: &Self::Node, to: &Self::Node) -> u64 {
        let _ = (from, to);
        1
    }
}

pub fn dfs<G>(graph: &G, start: G::Node) -> Vec<G::Node>
where
    G: Graph,
{
    let mut visited = HashSet::new();
    let mut result = Vec::new();
    let mut stack = vec![start];

    while let Some(node) = stack.pop() {
        if visited.insert(node.clone()) {
            result.push(node.clone());

            for neighbor in graph.neighbors(&node) {
                if !visited.contains(&neighbor) {
                    stack.push(neighbor);
                }
            }
        }
    }

    result
}

/// DFS with a visitor function called on each node
pub fn dfs_with<G, F>(graph: &G, start: G::Node, mut visit: F)
where
    G: Graph,
    F: FnMut(&G::Node),
{
    let mut visited = HashSet::new();
    let mut stack = vec![start];

    while let Some(node) = stack.pop() {
        if visited.insert(node.clone()) {
            visit(&node);

            for neighbor in graph.neighbors(&node) {
                if !visited.contains(&neighbor) {
                    stack.push(neighbor);
                }
            }
        }
    }
}

/// Breadth-First Search
/// Returns nodes in BFS order
pub fn bfs<G>(graph: &G, start: G::Node) -> Vec<G::Node>
where
    G: Graph,
{
    let mut visited = HashSet::new();
    let mut result = Vec::new();
    let mut queue = VecDeque::new();

    visited.insert(start.clone());
    queue.push_back(start);

    while let Some(node) = queue.pop_front() {
        result.push(node.clone());

        for neighbor in graph.neighbors(&node) {
            if visited.insert(neighbor.clone()) {
                queue.push_back(neighbor);
            }
        }
    }

    result
}

/// BFS that returns distances from start to all reachable nodes
pub fn bfs_distances<G>(graph: &G, start: G::Node, limit: Option<u64>) -> HashMap<G::Node, u64>
where
    G: Graph,
{
    let mut distances = HashMap::new();
    let mut queue = VecDeque::new();

    distances.insert(start.clone(), 0);
    queue.push_back(start);

    while let Some(node) = queue.pop_front() {
        let current_dist = distances[&node];
        if let Some(x) = limit {
            if current_dist > x {
                continue;
            }
        }

        for neighbor in graph.neighbors(&node) {
            if !distances.contains_key(&neighbor) {
                distances.insert(neighbor.clone(), current_dist + 1);
                queue.push_back(neighbor);
            }
        }
    }

    distances
}

/// BFS that finds shortest path between two nodes
pub fn bfs_path<G>(graph: &G, start: G::Node, goal: G::Node) -> Option<Vec<G::Node>>
where
    G: Graph,
{
    let mut visited = HashSet::new();
    let mut queue = VecDeque::new();
    let mut parent: HashMap<G::Node, G::Node> = HashMap::new();

    visited.insert(start.clone());
    queue.push_back(start.clone());

    while let Some(node) = queue.pop_front() {
        if node == goal {
            // Reconstruct path
            let mut path = vec![goal.clone()];
            let mut current = goal;

            while let Some(prev) = parent.get(&current) {
                path.push(prev.clone());
                current = prev.clone();
            }

            path.reverse();
            return Some(path);
        }

        for neighbor in graph.neighbors(&node) {
            if visited.insert(neighbor.clone()) {
                parent.insert(neighbor.clone(), node.clone());
                queue.push_back(neighbor);
            }
        }
    }

    None
}

// Helper for Dijkstra's algorithm
#[derive(Eq, PartialEq)]
struct State<N> {
    cost: u64,
    node: N,
}

impl<N: Eq> Ord for State<N> {
    fn cmp(&self, other: &Self) -> Ordering {
        other.cost.cmp(&self.cost) // Reverse for min-heap
    }
}

impl<N: Eq> PartialOrd for State<N> {
    fn partial_cmp(&self, other: &Self) -> Option<Ordering> {
        Some(self.cmp(other))
    }
}

/// Dijkstra's shortest path algorithm
/// Returns distances from start to all reachable nodes
pub fn dijkstra<G>(graph: &G, start: G::Node) -> HashMap<G::Node, u64>
where
    G: Graph,
{
    let mut distances: HashMap<G::Node, u64> = HashMap::new();
    let mut heap = BinaryHeap::new();

    distances.insert(start.clone(), 0);
    heap.push(State {
        cost: 0,
        node: start,
    });

    while let Some(State { cost, node }) = heap.pop() {
        // Skip if we've found a better path already
        if let Some(&best) = distances.get(&node) {
            if cost > best {
                continue;
            }
        }

        for neighbor in graph.neighbors(&node) {
            let next_cost = cost + graph.weight(&node, &neighbor);

            let is_better = distances
                .get(&neighbor)
                .map_or(true, |&current| next_cost < current);

            if is_better {
                distances.insert(neighbor.clone(), next_cost);
                heap.push(State {
                    cost: next_cost,
                    node: neighbor,
                });
            }
        }
    }

    distances
}

/// Dijkstra's algorithm that also returns the path
pub fn dijkstra_path<G>(graph: &G, start: G::Node, goal: G::Node) -> Option<(Vec<G::Node>, u64)>
where
    G: Graph,
{
    let mut distances: HashMap<G::Node, u64> = HashMap::new();
    let mut parent: HashMap<G::Node, G::Node> = HashMap::new();
    let mut heap = BinaryHeap::new();

    distances.insert(start.clone(), 0);
    heap.push(State {
        cost: 0,
        node: start.clone(),
    });

    while let Some(State { cost, node }) = heap.pop() {
        if node == goal {
            // Reconstruct path
            let mut path = vec![goal.clone()];
            let mut current = goal.clone();

            while let Some(prev) = parent.get(&current) {
                path.push(prev.clone());
                current = prev.clone();
            }

            path.reverse();
            return Some((path, cost));
        }

        if let Some(&best) = distances.get(&node) {
            if cost > best {
                continue;
            }
        }

        for neighbor in graph.neighbors(&node) {
            let next_cost = cost + graph.weight(&node, &neighbor);

            let is_better = distances
                .get(&neighbor)
                .map_or(true, |&current| next_cost < current);

            if is_better {
                distances.insert(neighbor.clone(), next_cost);
                parent.insert(neighbor.clone(), node.clone());
                heap.push(State {
                    cost: next_cost,
                    node: neighbor,
                });
            }
        }
    }

    None
}

/// Prim's algorithm for Minimum Spanning Tree
/// Returns edges in the MST and total weight
pub fn prim<G>(graph: &G, start: G::Node) -> (Vec<(G::Node, G::Node)>, u64)
where
    G: Graph,
{
    let mut mst_edges = Vec::new();
    let mut total_weight = 0;
    let mut in_mst = HashSet::new();
    let mut heap = BinaryHeap::new();

    in_mst.insert(start.clone());

    // Add all edges from start node
    for neighbor in graph.neighbors(&start) {
        let weight = graph.weight(&start, &neighbor);
        heap.push(State {
            cost: u64::MAX - weight, // Invert for min-heap
            node: neighbor.clone(),
        });
    }

    while let Some(State { cost, node }) = heap.pop() {
        if in_mst.contains(&node) {
            continue;
        }

        let weight = u64::MAX - cost;

        // Find the edge that connects this node to the MST
        for neighbor in graph.neighbors(&node) {
            if in_mst.contains(&neighbor) && graph.weight(&neighbor, &node) == weight {
                mst_edges.push((neighbor.clone(), node.clone()));
                total_weight += weight;
                break;
            }
        }

        in_mst.insert(node.clone());

        // Add all edges from this node
        for neighbor in graph.neighbors(&node) {
            if !in_mst.contains(&neighbor) {
                let edge_weight = graph.weight(&node, &neighbor);
                heap.push(State {
                    cost: u64::MAX - edge_weight,
                    node: neighbor,
                });
            }
        }
    }

    (mst_edges, total_weight)
}

#[cfg(test)]
mod tests {
    use super::*;

    // Simple adjacency list graph for testing
    struct SimpleGraph {
        edges: HashMap<i32, Vec<(i32, u64)>>, // node -> [(neighbor, weight)]
    }

    impl Graph for SimpleGraph {
        type Node = i32;

        fn neighbors(&self, node: &Self::Node) -> Vec<Self::Node> {
            self.edges
                .get(node)
                .map(|neighbors| neighbors.iter().map(|(n, _)| *n).collect())
                .unwrap_or_default()
        }

        fn weight(&self, from: &Self::Node, to: &Self::Node) -> u64 {
            self.edges
                .get(from)
                .and_then(|neighbors| neighbors.iter().find(|(n, _)| n == to).map(|(_, w)| *w))
                .unwrap_or(1)
        }
    }

    #[test]
    fn test_bfs() {
        let mut edges = HashMap::new();
        edges.insert(1, vec![(2, 1), (3, 1)]);
        edges.insert(2, vec![(4, 1)]);
        edges.insert(3, vec![(4, 1)]);

        let graph = SimpleGraph { edges };
        let result = bfs(&graph, 1);

        assert_eq!(result.len(), 4);
        assert_eq!(result[0], 1);
    }

    #[test]
    fn test_dijkstra() {
        let mut edges = HashMap::new();
        edges.insert(1, vec![(2, 4), (3, 2)]);
        edges.insert(2, vec![(4, 5)]);
        edges.insert(3, vec![(2, 1), (4, 8)]);
        edges.insert(4, vec![]);

        let graph = SimpleGraph { edges };
        let distances = dijkstra(&graph, 1);

        assert_eq!(distances[&1], 0);
        assert_eq!(distances[&2], 3);
        assert_eq!(distances[&3], 2);
        assert_eq!(distances[&4], 8);
    }
}
