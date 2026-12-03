// directional-rules-01 rule controls and mirror-identity harness (protocol.md, validation steps 3-4).
//
//   controls          rule controls and hashes; one tab-separated line per check:
//                     control <name> <item> <expected> <observed>
//   controls mirror   mirror identity: each cell on 96 x 24 against its complement on 24 x 96
//
// Built against the patched VM. Built with -DTIDE_V1 against the reference VM, it prints only the
// hash lines of the all-reference cell, so that the driver can compare the two builds.
#include "vm.hpp"

#include <array>
#include <iostream>
#include <map>
#include <set>
#include <string>
#include <vector>

namespace {
using namespace tide;
constexpr const char* letters = "NESW";

#ifndef TIDE_V1
const std::array<std::string, 8> cells{"RRR", "RRM", "RMR", "RMM", "MRR", "MRM", "MMR", "MMM"};
Config framed(Config c, const std::string& cell) {
    auto pick = [&](int k) { return cell[k] == 'M' ? Frame::mirrored : Frame::reference; };
    c.bearing_frame = pick(0); c.placement_frame = pick(1); c.arbitration_frame = pick(2);
    return c;
}
std::string complement(std::string cell) {
    for (char& f : cell) f = f == 'R' ? 'M' : 'R';
    return cell;
}
void line(const std::string& name, const std::string& item, const std::string& expected, const std::string& observed) {
    std::cout << "control\t" << name << '\t' << item << '\t' << expected << '\t' << observed << '\n';
}
// The letter of the direction from site a to its neighbor b, or '-' when b is -1 or not a neighbor.
char toward(const World& w, int a, int b) {
    for (int d = 0; d < 4; ++d)
        if (b >= 0 && w.neighbor(a, d) == b) return letters[d];
    return '-';
}
char swap_letter(char c) {
    switch (c) {
    case 'N': return 'E';
    case 'E': return 'N';
    case 'S': return 'W';
    case 'W': return 'S';
    default: return c;
    }
}
std::string swap_letters(std::string s) {
    for (char& c : s) c = swap_letter(c);
    return s;
}
Config torus(int width, int height) {
    Config c;
    c.width = width; c.height = height; c.boundary = Boundary::torus;
    c.access = {true, true};
    return c;
}

// Bearing at birth, after each turn and after a restart: S records the bearing neighbor in source.
// "S>S>S>S>SDS": ticks 1, 3, 5, 7, 9 select after 0-4 turns; D at tick 10 fails and restarts the CPU;
// tick 11 selects again.
void bearing_controls() {
    for (const auto& cell : cells) {
        World w(framed(torus(7, 5), cell));
        const int a = w.index(3, 2);
        w.seed_site(a, "S>S>S>S>SDS");
        std::string seen;
        for (int t = 1; t <= 11; ++t) {
            w.step();
            if (t % 2 == 1) seen += toward(w, a, w.at(a).cpu.source);
        }
        line("bearing_select", cell, cell[0] == 'R' ? "ESWNEE" : "NWSENN", seen);
    }
    // J at birth and after one turn: the CPU jumps into the bearing neighbor's bank.
    for (const auto& cell : cells) {
        for (const std::string program : {"J", ">J"}) {
            World w(framed(torus(7, 5), cell));
            const int a = w.index(3, 2);
            for (int d = 0; d < 4; ++d) w.seed_site(w.neighbor(a, d), "P");
            w.seed_site(a, program);
            for (size_t t = 0; t < program.size(); ++t) w.step();
            const std::string expected = program == "J" ? (cell[0] == 'R' ? "E" : "N") : (cell[0] == 'R' ? "S" : "W");
            line("bearing_jump", cell + " " + program, expected, std::string(1, toward(w, a, w.at(a).cpu.bank)));
        }
    }
    // A parent that turned once, then divides: the child is placed by the v1 bearing (south, so east
    // first under reference placement and north under mirrored), and parent and child then face the
    // newborn direction.
    for (const auto& cell : cells) {
        World w(framed(torus(7, 5), cell));
        const int a = w.index(3, 2);
        w.seed_site(a, ">RCLD");
        int child = -1;
        for (int t = 0; t < 40 && child < 0; ++t) {
            const int target = w.at(a).cpu.target;
            w.step();
            if (target >= 0 && w.at(target).kind == Bank::occupied) child = target;
        }
        const char born = cell[0] == 'R' ? 'E' : 'N';
        const std::string expected = std::string(1, cell[1] == 'R' ? 'E' : 'N') + born + born;
        std::string seen(1, toward(w, a, child));
        seen += child >= 0 ? letters[w.at(a).cpu.bearing] : '-';
        seen += child >= 0 ? letters[w.at(child).cpu.bearing] : '-';
        line("bearing_birth_and_restart", cell, expected, seen);
    }
}

// Placement order. For each v1 bearing b (seeded), each placement rule and each set of blocked
// neighbors (bit d blocks direction d), R reserves the first free site of the order; '-' if none.
// Orders are written out from the brief's table, not computed by the rule under test.
void placement_controls() {
    const std::map<char, std::string> reference{{'N', "WNES"}, {'E', "NESW"}, {'S', "ESWN"}, {'W', "SWNE"}};
    for (const auto& cell : cells) {
        for (Placement rule : {Placement::directed, Placement::first_free}) {
            for (int b = 0; b < 4; ++b) {
                const std::string order = cell[1] == 'R' ? reference.at(letters[b]) : swap_letters(reference.at(letters[b]));
                std::string expected, seen;
                for (int blocked = 0; blocked < 16; ++blocked) {
                    Config c = framed(torus(7, 5), cell);
                    c.placement = rule;
                    World w(c);
                    const int a = w.index(3, 2);
                    for (int d = 0; d < 4; ++d)
                        if (blocked >> d & 1) w.seed_site(w.neighbor(a, d), "P");
                    w.seed_site(a, "R", 0, b);
                    w.step();
                    char want = '-';
                    for (size_t i = 0; i < (rule == Placement::directed ? 1u : 4u) && want == '-'; ++i) {
                        const int d = static_cast<int>(std::string(letters).find(order[i]));
                        if (!(blocked >> d & 1)) want = order[i];
                    }
                    expected += want;
                    seen += toward(w, a, w.at(a).cpu.target);
                }
                line("placement_order", cell + (rule == Placement::directed ? " directed " : " first_free ") + letters[b],
                     expected, seen);
            }
        }
    }
}

// Arbitration. On a 7 x 5 torus (W != H), two claimants at neighbors of a free site T aim directed
// placement at T. The winner is the claimant with the smallest (x, y) under reference arbitration
// and the smallest (y, x) under mirrored arbitration; the loser keeps its PC on R and has no target.
// T in the interior, on the x = 0 seam, on the y = 0 seam and in the corner; every pair and all four.
void arbitration_controls() {
    const int W = 7, H = 5;
    const std::vector<std::pair<int, int>> spots{{3, 2}, {0, 2}, {3, 0}, {0, 0}};
    std::vector<std::vector<int>> groups;
    for (int i = 0; i < 4; ++i)
        for (int j = i + 1; j < 4; ++j) groups.push_back({i, j});
    groups.push_back({0, 1, 2, 3});
    for (const auto& cell : cells) {
        for (auto [tx, ty] : spots) {
            std::string expected, seen;
            for (const auto& g : groups) {
                World w(framed(torus(W, H), cell));
                const int target = w.index(tx, ty);
                std::vector<int> sites;
                int best = -1;
                std::pair<int, int> best_key{W + H, W + H};
                for (int d : g) {
                    const int s = w.neighbor(target, d);   // claimant in direction d of T
                    const int to = (d + 2) % 4;            // direction from the claimant to T
                    const int first = cell[1] == 'R' ? to : to ^ 1;
                    w.seed_site(s, "R", 0, (first + 1) % 4); // v1 bearing whose left is `first`
                    sites.push_back(s);
                    const int x = s % W, y = s / W;
                    const std::pair<int, int> key = cell[2] == 'R' ? std::pair{x, y} : std::pair{y, x};
                    if (key < best_key) { best_key = key; best = s; }
                }
                w.step();
                expected += toward(w, target, best);
                char winner = '-';
                bool losers_wait = true;
                for (int s : sites) {
                    if (w.at(s).cpu.target == target) winner = winner == '-' ? toward(w, target, s) : '?';
                    else losers_wait = losers_wait && w.at(s).cpu.target == -1 && w.at(s).cpu.pc == 0;
                }
                seen += losers_wait ? winner : '!';
            }
            line("arbitration_winner", cell + " T=(" + std::to_string(tx) + "," + std::to_string(ty) + ")", expected, seen);
        }
    }
}
#endif

// A fixed world for the hash checks: substitution on, age limit, first-free placement, read and fetch.
Config hash_config() {
    Config c;
    c.width = 7; c.height = 5; c.boundary = Boundary::torus; c.placement = Placement::first_free;
    c.access = {true, true}; c.max_age = 80; c.mutation_ppm = 20000; c.seed = 29941;
    return c;
}
std::pair<std::string, std::string> hashes(World w) {
    w.seed_site(w.index(1, 1), "R..CLD");
    w.seed_site(w.index(4, 3), ">R.CLD");
    w.seed_site(w.index(5, 1), "RCCCJD");
    const std::string first = w.hash();
    for (int t = 0; t < 512; ++t) w.step();
    return {first, w.hash()};
}

#ifndef TIDE_V1
void hash_controls() {
    std::set<std::string> start, end;
    for (const auto& cell : cells) {
        const auto [a, b] = hashes(World(framed(hash_config(), cell)));
        std::cout << "hash\t" << cell << '\t' << a << '\t' << b << '\n';
        start.insert(a);
        end.insert(b);
    }
    line("hash_distinct", "tick 0", "8", std::to_string(start.size()));
    line("hash_distinct", "tick 512", "8", std::to_string(end.size()));
}

// Mirror identity: a world under frames c on 96 x 24 and the reflected world under the complement
// on 24 x 96. Site (x, y) maps to (y, x); a CPU's bank, source and target map the same way and its
// stored bearing d maps to d ^ 1; banks without a CPU keep the default registers.
struct Counts { long births = 0, jumps = 0, reads = 0, turns = 0, contests = 0; };
void mirror() {
    const int W = 96, H = 24, ticks = 1 << 12;
    struct Founder { int x, y; const char* bytes; int pc; };
    const std::vector<Founder> founders{
        {24, 12, "R..CLD", 0}, {60, 5, "R..CLD", 0},  {61, 5, "R..CLD", 0},     // contested from tick 1
        {10, 20, ">R.CLD", 0}, {80, 15, ">>R.CLD", 0},                          // turning replicators
        {40, 3, "RSCLD", 0},   {41, 3, "RSCLDP", 5},  {40, 4, "RSCLDP", 5},     // reading, donors E and N
        {70, 9, "RJD", 0},     {71, 9, "CCCTP", 4},   {70, 10, "CCCTP", 4},     // fetching, donors E and N
        {5, 2, "RCCCJD", 0},   {6, 2, "R..CLD", 0},   {5, 3, "R..CLD", 0},      // RCCCJD with providers
    };
    auto remap = [&](int m) { return m < 0 ? -1 : (m % W) * H + m / W; };
    for (const auto& cell : cells) {
        Config ca = framed(torus(W, H), cell);
        ca.placement = Placement::first_free; ca.max_age = 80; ca.reclamation = Reclamation::retain;
        Config cb = framed(torus(H, W), complement(cell));
        cb.placement = Placement::first_free; cb.max_age = 80; cb.reclamation = Reclamation::retain;
        World a(ca), b(cb);
        for (const auto& f : founders) {
            a.seed_site(a.index(f.x, f.y), f.bytes, f.pc);
            b.seed_site(b.index(f.y, f.x), f.bytes, f.pc);
        }
        Counts n;
        int equal = 0;
        long alive = 0;
        std::vector<Event> events;
        for (int t = 1; t <= ticks; ++t) {
            a.step(&events);
            b.step();
            std::map<int, int> claims;
            for (const auto& e : events) {
                n.births += e.effect == Effect::birth;
                n.jumps += e.effect == Effect::jump;
                n.reads += e.effect == Effect::copy && e.read_site != e.actor;
                n.turns += e.op == '>';
                if (e.op == 'R' && (e.effect == Effect::busy || e.effect == Effect::reserve) && e.target >= 0) ++claims[e.target];
            }
            for (const auto& [site, k] : claims) n.contests += k > 1;
            bool same = true;
            for (int i = 0; i < a.size() && same; ++i) {
                const Site& p = a.at(i);
                const Site& q = b.at(remap(i));
                same = p.kind == q.kind && p.bytes == q.bytes && remap(p.owner) == q.owner && p.born == q.born;
                const Cpu& u = p.cpu;
                const Cpu& v = q.cpu;
                if (p.kind == Bank::occupied)
                    same = same && remap(u.bank) == v.bank && u.pc == v.pc && u.resume == v.resume &&
                           (u.bearing ^ 1) == v.bearing && remap(u.source) == v.source && u.read == v.read &&
                           remap(u.target) == v.target && u.written == v.written;
                else
                    same = same && u.bank == v.bank && u.pc == v.pc && u.resume == v.resume && u.bearing == v.bearing &&
                           u.source == v.source && u.read == v.read && u.target == v.target && u.written == v.written;
                alive += t == ticks && p.kind == Bank::occupied;
            }
            if (!same) break;
            ++equal;
        }
        std::cout << "mirror\t" << cell << '\t' << complement(cell) << '\t' << equal << '\t' << ticks << '\t' << n.births
                  << '\t' << n.jumps << '\t' << n.reads << '\t' << n.turns << '\t' << n.contests << '\t' << alive << '\n';
    }
}
#endif
}

int main(int argc, char** argv) {
    const std::string mode = argc > 1 ? argv[1] : "";
#ifdef TIDE_V1
    (void)mode;
    const auto [a, b] = hashes(World(hash_config()));
    std::cout << "hash\tRRR\t" << a << '\t' << b << '\n';
#else
    if (mode == "mirror") {
        std::cout << "mirror\tcell\tcomplement\tticks_equal\tticks\tbirths\tjumps\treads\tturns\tcontests\tliving_end\n";
        mirror();
        return 0;
    }
    bearing_controls();
    placement_controls();
    arbitration_controls();
    hash_controls();
#endif
    return 0;
}
