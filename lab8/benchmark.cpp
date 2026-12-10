#include <algorithm>
#include <chrono>
#include <cstdio>
#include <iomanip>
#include <iostream>
#include <string>
#include <sys/resource.h>
#include <sys/wait.h>
#include <unistd.h>

// Linux benchmark. Each measurement runs main.out in a fresh process.
int main(int argc, char** argv) {
    if (argc != 3) return 1;
    int n = std::stoi(argv[1]);
    int width = std::stoi(argv[2]);
    if (n < 2 || width < 0) return 1;
    int k = width == 0 ? n - 1 : std::min(width, n - 1);
    long long m = 1LL * k * n - 1LL * k * (k + 1) / 2;
    FILE* input = std::tmpfile();
    FILE* output = std::tmpfile();
    if (!input || !output) return 2;
    std::fprintf(input, "%d %lld\n", n, m);
    for (int a = 1; a <= n; ++a)
        for (int d = 1; d <= std::min(k, n - a); ++d)
            std::fprintf(input, "%d %d\n", n + 1 - a, n + 1 - a - d);
    std::rewind(input);
    auto start = std::chrono::steady_clock::now();
    pid_t child = fork();
    if (child == -1) return 2;
    if (child == 0) {
        if (dup2(fileno(input), STDIN_FILENO) == -1 ||
            dup2(fileno(output), STDOUT_FILENO) == -1) _exit(126);
        char program[] = "./main.out";
        char* arguments[] = {program, nullptr};
        execv(program, arguments);
        _exit(127);
    }
    int status;
    rusage usage{};
    if (wait4(child, &status, 0, &usage) != child) return 2;
    auto finish = std::chrono::steady_clock::now();
    if (!WIFEXITED(status) || WEXITSTATUS(status) != 0) return 3;
    std::rewind(output);
    // The reversed chain is included, so the valid order is unique.
    for (int expected = n; expected >= 1; --expected) {
        int actual;
        if (std::fscanf(output, "%d", &actual) != 1 || actual != expected) return 4;
    }
    int extra;
    if (std::fscanf(output, "%d", &extra) == 1) return 4;
    std::fclose(input);
    std::fclose(output);
    std::cout << n << ',' << m << ',' << std::setprecision(10)
              << std::chrono::duration<double>(finish-start).count()
              << ',' << usage.ru_maxrss << '\n';
    return 0;
}
