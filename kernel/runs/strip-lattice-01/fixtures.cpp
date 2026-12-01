// Rectangular spatial fixtures for strip-lattice-01.
//
// The frozen lattice-size-01 observer is compiled here unedited: its source is included, and its
// main is renamed so that this file supplies the entry point. Each fixture is a hand-built W x H
// torus (cell x + W * y). The output has the format of the observer's own 8 x 8 spatial controls,
// with W and H added: name, W, H, carriers, clusters, largest, ordered pairs, xi, censored, rho(r).
#include <iostream>
#include <sstream>
#include <vector>

#define main lattice_size_main
#include "../lattice-size-01/study.cpp"
#undef main

namespace {
template <class On>
std::vector<char> grid(int W, int H, On on) {
    std::vector<char> x(static_cast<size_t>(W * H), 0);
    for (int y = 0; y < H; ++y)
        for (int i = 0; i < W; ++i) x[static_cast<size_t>(i + W * y)] = on(i, y) ? 1 : 0;
    return x;
}

void print(const char* name, int W, int H, const std::vector<char>& x) {
    const Spatial sp = spatial(x, W, H);
    std::cout << "spatial\t" << name << '\t' << W << '\t' << H << '\t' << sp.carriers << '\t' << sp.clusters << '\t'
              << sp.largest << '\t' << sp.pairs << '\t' << sp.xi << '\t' << sp.censored << '\t';
    for (size_t k = 0; k < sp.rho.size(); ++k) {
        std::ostringstream v; v.precision(4); v << std::fixed << sp.rho[k];
        std::cout << (k ? "," : "") << v.str();
    }
    std::cout << '\n';
}
}  // namespace

int main() {
    // A pair joined across the short (vertical) wrap, a pair joined across the long (horizontal)
    // wrap, and a single carrier: three clusters.
    print("wrap_pairs_and_single", 12, 4, grid(12, 4, [](int i, int y) {
        return (i == 5 && (y == 0 || y == 3)) || (y == 1 && (i == 0 || i == 11)) || (i == 8 && y == 2);
    }));
    // Stripes of width 2 and period 4 along each axis of a wide lattice, and along x of a tall one.
    print("stripes_x", 16, 8, grid(16, 8, [](int i, int) { return i % 4 < 2; }));
    print("stripes_y", 16, 8, grid(16, 8, [](int, int y) { return y % 4 < 2; }));
    print("stripes_x_tall", 8, 16, grid(8, 16, [](int i, int) { return i % 4 < 2; }));
    // Lines that never fall below 1/e: xi is censored at min(W, H) / 2 = 4, not at half the long side.
    print("row", 16, 8, grid(16, 8, [](int, int y) { return y == 0; }));
    print("column", 16, 8, grid(16, 8, [](int i, int) { return i == 0; }));
    print("column_tall", 8, 16, grid(8, 16, [](int i, int) { return i == 0; }));
    return 0;
}
