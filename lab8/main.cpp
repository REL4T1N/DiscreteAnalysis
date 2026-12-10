#include <iostream>
#include <queue>
#include <vector>

int main() {
    int n, m;
    if (!(std::cin >> n >> m)) {
        return 0;
    }

    std::vector<std::vector<int>> graph(n + 1);
    std::vector<int> indegree(n + 1, 0);
    for (int i = 0; i < m; ++i) {
        int a, b;
        std::cin >> a >> b;
        graph[a].push_back(b);
        ++indegree[b];
    }

    std::queue<int> ready;
    for (int v = 1; v <= n; ++v) {
        if (indegree[v] == 0) {
            ready.push(v);
        }
    }

    std::vector<int> order;
    order.reserve(n);
    int placed = 0;
    while (!ready.empty()) {
        int v = ready.front();
        ready.pop();
        order.push_back(v);
        ++placed;

        for (int u : graph[v]) {
            --indegree[u];
            if (indegree[u] == 0) {
                ready.push(u);
            }
        }
    }

    if (placed != n) {
        std::cout << -1 << '\n';
        return 0;
    }

    for (int i = 0; i < n; ++i) {
        if (i != 0) {
            std::cout << ' ';
        }
        std::cout << order[i];
    }
    std::cout << '\n';
}
