// arbitration-seam-01 rule controls, hashes and identity harnesses (protocol.md, validation steps 3-5).
//
//   controls             rule controls and hashes; one tab-separated line per check:
//                        control <name> <item> <expected> <observed>
//                        hash <cell> <form> <tick-0 hash> <tick-512 hash>
//   controls mirror      mirror identity under the rank form: each frame set on 96 x 24 against its
//                        complement on 24 x 96
//   controls translate   translation identity under both forms: a 96 x 24 world against its cyclic
//                        shifts, substitution off
//
// Built against the patched VM. Built with -DTIDE_V1 against the reference VM, it prints only the
// hash line of the all-reference cell under the key, so that the driver can compare the two builds.
#include "vm.hpp"

#include <array>
#include <bit>
#include <functional>
#include <iostream>
#include <map>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
using namespace tide;
constexpr const char* letters = "NESW";

#ifndef TIDE_V1
const std::array<std::string, 8> cells{"RRR", "RRM", "RMR", "RMM", "MRR", "MRM", "MMR", "MMM"};
const std::array<std::string, 2> forms{"key", "rank"};
Config framed(Config c, const std::string& cell, const std::string& form) {
    auto pick = [&](int k) { return cell[k] == 'M' ? Frame::mirrored : Frame::reference; };
    c.bearing_frame = pick(0); c.placement_frame = pick(1); c.arbitration_frame = pick(2);
    c.arbitration = form == "rank" ? Arbitration::direction_rank : Arbitration::coordinate_priority;
    return c;
}
std::string complement(std::string cell) {
    for (char& f : cell) f = f == 'R' ? 'M' : 'R';
    return cell;
}
void line(const std::string& name, const std::string& item, const std::string& expected, const std::string& observed) {
    std::cout << "control\t" << name << '\t' << item << '\t' << expected << '\t' << observed << '\n';
}
Config torus(int width, int height) {
    Config c;
    c.width = width; c.height = height; c.boundary = Boundary::torus;
    c.access = {true, true};
    return c;
}

// The winning order at a target site, winner first, written out from the brief's table for the
// coordinate key (reference frame) and its reflection (mirrored frame), and from the rank form's
// definition. Letters name the direction a claim places in, from claimant to target.
std::string tabled_order(const std::string& form, bool mirrored, int x, int y, int W, int H) {
    if (form == "rank") return mirrored ? "NEWS" : "ENSW";
    const bool x0 = x == 0, x1 = x == W - 1, y0 = y == 0, y1 = y == H - 1;
    if (!mirrored) {
        if (x0 && (y0 || y1)) return "SNWE";
        if (x1 && (y0 || y1)) return "WESN";
        if (x0) return "NSWE";
        if (x1) return "WENS";
        if (y0 || y1) return "ESNW";
        return "ENSW";
    }
    if (y0 && (x0 || x1)) return "WESN";
    if (y1 && (x0 || x1)) return "SNWE";
    if (y0) return "EWSN";
    if (y1) return "SNEW";
    if (x0 || x1) return "NWES";
    return "NEWS";
}

// Arbitration. On a 7 x 5 torus with substitution off, claimants at neighbors of a free site T aim
// directed placement at T: every pair, every triple and all four. T at every class of site: the
// interior, each seam column, each seam row and each corner. The winner must be the claim that comes
// first in the tabled order; losers keep their PC on R and have no target. The observed order is
// built from the outcomes: the winner of all four, then of the other three, then of the last two.
// At interior sites the rank form must award every contest as the key does; at seam sites the two
// must differ.
void arbitration_controls() {
    const int W = 7, H = 5;
    const std::vector<std::pair<int, int>> spots{{3, 2}, {0, 2}, {6, 2}, {3, 0}, {3, 4}, {0, 0}, {0, 4}, {6, 0}, {6, 4}};
    std::vector<std::vector<int>> groups; // by the direction each claim places in
    for (int mask = 0; mask < 16; ++mask)
        if (std::popcount(static_cast<unsigned>(mask)) >= 2) {
            std::vector<int> g;
            for (int d = 0; d < 4; ++d)
                if (mask >> d & 1) g.push_back(d);
            groups.push_back(g);
        }
    for (const auto& cell : cells) {
        for (auto [tx, ty] : spots) {
            std::map<std::string, std::string> winners_of;
            for (const auto& form : forms) {
                const std::string order = tabled_order(form, cell[2] == 'M', tx, ty, W, H);
                std::string expected, seen;
                std::map<int, char> outcome; // group mask -> placing letter of the winner
                for (const auto& g : groups) {
                    World w(framed(torus(W, H), cell, form));
                    const int target = w.index(tx, ty);
                    std::vector<std::pair<int, int>> claims; // site, placing direction
                    int mask = 0;
                    for (int to : g) {
                        const int s = w.neighbor(target, (to + 2) % 4); // claimant placing in direction `to`
                        const int first = cell[1] == 'R' ? to : to ^ 1;
                        w.seed_site(s, "R", 0, (first + 1) % 4);     // v1 bearing whose first placement is `to`
                        claims.push_back({s, to});
                        mask |= 1 << to;
                    }
                    w.step();
                    char want = '-';
                    for (char c : order)
                        if (want == '-' && (mask >> std::string(letters).find(c) & 1)) want = c;
                    expected += want;
                    char winner = '-';
                    bool losers_wait = true;
                    for (auto [s, to] : claims) {
                        if (w.at(s).cpu.target == target) winner = winner == '-' ? letters[to] : '?';
                        else losers_wait = losers_wait && w.at(s).cpu.target == -1 && w.at(s).cpu.pc == 0;
                    }
                    seen += losers_wait ? winner : '!';
                    outcome[mask] = losers_wait ? winner : '!';
                }
                const std::string item = cell + " " + form + " T=(" + std::to_string(tx) + "," + std::to_string(ty) + ")";
                line("arbitration_winner", item, expected, seen);
                std::string built;
                int left = 15;
                while (std::popcount(static_cast<unsigned>(left)) >= 2) {
                    const char c = outcome[left];
                    const auto d = std::string(letters).find(c);
                    if (d == std::string::npos) { built += '?'; break; }
                    built += c;
                    left &= ~(1 << d);
                }
                for (int d = 0; d < 4; ++d)
                    if (left >> d & 1) built += letters[d];
                line("arbitration_order", item, order, built);
                winners_of[form] = seen;
            }
            const bool interior = tx > 0 && tx < W - 1 && ty > 0 && ty < H - 1;
            line("rank_versus_key", cell + " T=(" + std::to_string(tx) + "," + std::to_string(ty) + ")",
                 interior ? "same" : "differ", winners_of["key"] == winners_of["rank"] ? "same" : "differ");
        }
    }
}

// Refusal: under the rank form a torus narrower than 3 is refused when the world is built; bounded
// lattices and the key are unaffected.
void refusal_controls() {
    struct Shape { int w, h; Boundary b; };
    const std::vector<Shape> shapes{{1, 5, Boundary::torus}, {2, 5, Boundary::torus}, {5, 1, Boundary::torus},
                                    {5, 2, Boundary::torus}, {2, 2, Boundary::torus}, {3, 3, Boundary::torus},
                                    {3, 5, Boundary::torus}, {5, 3, Boundary::torus}, {7, 5, Boundary::torus},
                                    {1, 1, Boundary::bounded}, {2, 2, Boundary::bounded}, {2, 5, Boundary::bounded}};
    for (const auto& form : forms)
        for (const auto& cell : {std::string("RRR"), std::string("MMM")})
            for (const auto& s : shapes) {
                Config c = framed(torus(s.w, s.h), cell, form);
                c.boundary = s.b;
                std::string seen = "built";
                try {
                    World w(c);
                } catch (const std::invalid_argument&) {
                    seen = "refused";
                }
                const bool refuse = form == "rank" && s.b == Boundary::torus && (s.w < 3 || s.h < 3);
                line("narrow_torus", cell + " " + form + " " + std::to_string(s.w) + "x" + std::to_string(s.h) +
                     (s.b == Boundary::torus ? " torus" : " bounded"), refuse ? "refused" : "built", seen);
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
    for (const auto& form : forms)
        for (const auto& cell : cells) {
            const auto [a, b] = hashes(World(framed(hash_config(), cell, form)));
            std::cout << "hash\t" << cell << '\t' << form << '\t' << a << '\t' << b << '\n';
            start.insert(a);
            end.insert(b);
        }
    line("hash_distinct", "tick 0", "16", std::to_string(start.size()));
    line("hash_distinct", "tick 512", "16", std::to_string(end.size()));
}

// Compare two worlds site by site, with site i of a matched to site map(i) of b, a CPU's sites mapped
// the same way and its stored bearing mapped by bear. Banks without a CPU keep the default registers.
bool same_world(const World& a, const World& b, const std::function<int(int)>& map, const std::function<int(int)>& bear) {
    auto m = [&](int s) { return s < 0 ? -1 : map(s); };
    for (int i = 0; i < a.size(); ++i) {
        const Site& p = a.at(i);
        const Site& q = b.at(map(i));
        if (p.kind != q.kind || p.bytes != q.bytes || m(p.owner) != q.owner || p.born != q.born) return false;
        const Cpu& u = p.cpu;
        const Cpu& v = q.cpu;
        if (p.kind == Bank::occupied) {
            if (m(u.bank) != v.bank || u.pc != v.pc || u.resume != v.resume || bear(u.bearing) != v.bearing ||
                m(u.source) != v.source || u.read != v.read || m(u.target) != v.target || u.written != v.written)
                return false;
        } else if (u.bank != v.bank || u.pc != v.pc || u.resume != v.resume || u.bearing != v.bearing ||
                   u.source != v.source || u.read != v.read || u.target != v.target || u.written != v.written)
            return false;
    }
    return true;
}

struct Founder { int x, y; const char* bytes; int pc; };
// As directional-rules-01's mirror harness: contested from tick 1, turning replicators, reading and
// fetching programs with donors east and north, RCCCJD with providers.
const std::vector<Founder> founders{
    {24, 12, "R..CLD", 0}, {60, 5, "R..CLD", 0},  {61, 5, "R..CLD", 0},
    {10, 20, ">R.CLD", 0}, {80, 15, ">>R.CLD", 0},
    {40, 3, "RSCLD", 0},   {41, 3, "RSCLDP", 5},  {40, 4, "RSCLDP", 5},
    {70, 9, "RJD", 0},     {71, 9, "CCCTP", 4},   {70, 10, "CCCTP", 4},
    {5, 2, "RCCCJD", 0},   {6, 2, "R..CLD", 0},   {5, 3, "R..CLD", 0},
};

struct Counts { long births = 0, jumps = 0, reads = 0, turns = 0, contests = 0, seam_contests = 0; };
void count(Counts& n, const std::vector<Event>& events, int W, int H) {
    std::map<int, int> claims;
    for (const auto& e : events) {
        n.births += e.effect == Effect::birth;
        n.jumps += e.effect == Effect::jump;
        n.reads += e.effect == Effect::copy && e.read_site != e.actor;
        n.turns += e.op == '>';
        if (e.op == 'R' && (e.effect == Effect::busy || e.effect == Effect::reserve) && e.target >= 0) ++claims[e.target];
    }
    for (const auto& [site, k] : claims) {
        n.contests += k > 1;
        const int x = site % W, y = site / W;
        n.seam_contests += k > 1 && (x == 0 || x == W - 1 || y == 0 || y == H - 1);
    }
}

// Mirror identity under the rank form: frames c on 96 x 24 against the reflected world under the
// complement on 24 x 96. Site (x, y) maps to (y, x) and a stored bearing d to d ^ 1.
void mirror() {
    const int W = 96, H = 24, ticks = 1 << 12;
    auto remap = [&](int m) { return (m % W) * H + m / W; };
    for (const auto& cell : cells) {
        Config ca = framed(torus(W, H), cell, "rank");
        ca.placement = Placement::first_free; ca.max_age = 80; ca.reclamation = Reclamation::retain;
        Config cb = framed(torus(H, W), complement(cell), "rank");
        cb.placement = Placement::first_free; cb.max_age = 80; cb.reclamation = Reclamation::retain;
        World a(ca), b(cb);
        for (const auto& f : founders) {
            a.seed_site(a.index(f.x, f.y), f.bytes, f.pc);
            b.seed_site(b.index(f.y, f.x), f.bytes, f.pc);
        }
        Counts n;
        int equal = 0;
        std::vector<Event> events;
        for (int t = 1; t <= ticks; ++t) {
            a.step(&events);
            b.step();
            count(n, events, W, H);
            if (!same_world(a, b, remap, [](int d) { return d ^ 1; })) break;
            ++equal;
        }
        long alive = 0;
        for (int i = 0; i < a.size(); ++i) alive += a.at(i).kind == Bank::occupied;
        std::cout << "mirror\t" << cell << '\t' << complement(cell) << '\t' << equal << '\t' << ticks << '\t' << n.births
                  << '\t' << n.jumps << '\t' << n.reads << '\t' << n.turns << '\t' << n.contests << '\t'
                  << n.seam_contests << '\t' << alive << '\n';
    }
}

// Translation identity: a 96 x 24 world with substitution off against the same world shifted
// cyclically by (dx, dy), compared at every tick. Founders near both seams make claims cross them
// early; the shifts move every claim across a seam line at some position.
void translate() {
    const int W = 96, H = 24, ticks = 1 << 12;
    std::vector<Founder> all = founders;
    all.push_back({95, 12, "R..CLD", 0});
    all.push_back({0, 23, ">R.CLD", 0});
    all.push_back({50, 0, "R..CLD", 0});
    const std::vector<std::pair<int, int>> shifts{{1, 0}, {0, 1}, {1, 1}, {37, 5}, {48, 12}, {95, 23}};
    for (const auto& form : forms)
        for (const auto& cell : cells)
            for (auto [dx, dy] : shifts) {
                Config c = framed(torus(W, H), cell, form);
                c.placement = Placement::first_free; c.max_age = 80; c.reclamation = Reclamation::retain;
                World a(c), b(c);
                auto shift = [&](int m) { return ((m / W + dy) % H) * W + (m % W + dx) % W; };
                for (const auto& f : all) {
                    a.seed_site(a.index(f.x, f.y), f.bytes, f.pc);
                    b.seed_site(shift(a.index(f.x, f.y)), f.bytes, f.pc);
                }
                Counts n;
                int equal = 0;
                std::vector<Event> events;
                for (int t = 1; t <= ticks; ++t) {
                    a.step(&events);
                    b.step();
                    count(n, events, W, H);
                    if (!same_world(a, b, shift, [](int d) { return d; })) break;
                    ++equal;
                }
                long alive = 0;
                for (int i = 0; i < a.size(); ++i) alive += a.at(i).kind == Bank::occupied;
                std::cout << "translate\t" << form << '\t' << cell << '\t' << dx << '\t' << dy << '\t' << equal << '\t'
                          << ticks << '\t' << n.births << '\t' << n.contests << '\t' << n.seam_contests << '\t' << alive
                          << '\n';
            }
}
#endif
}

int main(int argc, char** argv) {
    const std::string mode = argc > 1 ? argv[1] : "";
#ifdef TIDE_V1
    (void)mode;
    const auto [a, b] = hashes(World(hash_config()));
    std::cout << "hash\tRRR\tkey\t" << a << '\t' << b << '\n';
#else
    if (mode == "mirror") {
        std::cout << "mirror\tcell\tcomplement\tticks_equal\tticks\tbirths\tjumps\treads\tturns\tcontests\t"
                     "seam_contests\tliving_end\n";
        mirror();
        return 0;
    }
    if (mode == "translate") {
        std::cout << "translate\tform\tcell\tdx\tdy\tticks_equal\tticks\tbirths\tcontests\tseam_contests\tliving_end\n";
        translate();
        return 0;
    }
    arbitration_controls();
    refusal_controls();
    hash_controls();
#endif
    return 0;
}
