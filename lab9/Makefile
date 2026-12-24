CXX = g++
CXXFLAGS = -std=c++17 -O2 -Wall -Wextra -Wpedantic

.PHONY: all test bench report
all: main.out
main.out: main.cpp
	$(CXX) $(CXXFLAGS) $< -o $@
test: main.out
	python3 check.py
bench: main.out
	python3 benchmark.py
report:
	$(MAKE) -C report pdf
