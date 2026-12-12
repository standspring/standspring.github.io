"""Compare a certificate check with exhaustive search on tiny directed graphs.

Python 3.10+. An educational example, not a proof of a complexity lower bound.
"""

from itertools import permutations


def adjacency_matrix(n, edges):
    matrix = [[False] * n for _ in range(n)]
    for source, target in edges:
        matrix[source][target] = True
    return matrix


def verify_path(matrix, path):
    """Check one proposed Hamiltonian path in a valid adjacency matrix."""
    n = len(matrix)
    if len(path) != n:
        return False
    seen = [False] * n
    for vertex in path:
        if type(vertex) is not int or not 0 <= vertex < n or seen[vertex]:
            return False
        seen[vertex] = True
    return all(matrix[path[i]][path[i + 1]] for i in range(n - 1))


def find_path(matrix):
    """Try vertex permutations; intended only for tiny demonstration inputs."""
    n = len(matrix)
    if not 1 <= n <= 8:
        raise ValueError("Demo search supports only 1 to 8 vertices")
    checked = 0
    for candidate in permutations(range(n)):
        checked += 1
        if verify_path(matrix, candidate):
            return candidate, checked
    return None, checked


def main():
    matrix = adjacency_matrix(5, [(0, 1), (0, 2), (1, 2), (1, 3), (3, 4), (4, 2)])
    print("valid candidate:", verify_path(matrix, (0, 1, 3, 4, 2)))
    print("invalid candidate:", verify_path(matrix, (0, 1, 2, 3, 4)))
    path, checked = find_path(matrix)
    print("found path:", path)
    print("candidates checked:", checked)

    disconnected = adjacency_matrix(5, [(0, 1), (1, 2), (3, 4)])
    path, checked = find_path(disconnected)
    print("disconnected path:", path)
    print("disconnected candidates:", checked)


if __name__ == "__main__":
    main()
