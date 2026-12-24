#include <algorithm>
#include <functional>
#include <iostream>
#include <limits>
#include <queue>
#include <utility>
#include <vector>

struct Edge {
    int from;
    int to;
    long long weight;
};

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    int n, m;
    if (!(std::cin >> n >> m)) {
        return 0;
    }

    std::vector<Edge> edges(m);
    for (auto& edge : edges) {
        std::cin >> edge.from >> edge.to >> edge.weight;
        --edge.from;
        --edge.to;
    }

    std::vector<long long> potential(n, 0);
    for (int pass = 0; pass < n; ++pass) {
        bool changed = false;
        for (const auto& edge : edges) {
            long long candidate = potential[edge.from] + edge.weight;
            if (candidate < potential[edge.to]) {
                potential[edge.to] = candidate;
                changed = true;
            }
        }
        if (!changed) {
            break;
        }
        if (pass == n - 1) {
            std::cout << "Negative cycle\n";
            return 0;
        }
    }

    using Neighbor = std::pair<int, long long>;
    std::vector<std::vector<Neighbor>> graph(n);
    for (const auto& edge : edges) {
        long long weight = edge.weight + potential[edge.from] - potential[edge.to];
        graph[edge.from].push_back({edge.to, weight});
    }

    const long long inf = std::numeric_limits<long long>::max() / 4;
    using State = std::pair<long long, int>;
    std::vector<long long> distance(n);
    for (int source = 0; source < n; ++source) {
        std::fill(distance.begin(), distance.end(), inf);
        distance[source] = 0;
        std::priority_queue<State, std::vector<State>, std::greater<State>> queue;
        queue.push({0, source});
        while (!queue.empty()) {
            auto [current, vertex] = queue.top();
            queue.pop();
            if (current != distance[vertex]) {
                continue;
            }
            for (const auto& [to, weight] : graph[vertex]) {
                long long candidate = current + weight;
                if (candidate < distance[to]) {
                    distance[to] = candidate;
                    queue.push({candidate, to});
                }
            }
        }

        for (int target = 0; target < n; ++target) {
            if (target != 0) {
                std::cout << ' ';
            }
            if (distance[target] == inf) {
                std::cout << "inf";
            } else {
                std::cout << distance[target] - potential[source] + potential[target];
            }
        }
        std::cout << '\n';
    }
}
