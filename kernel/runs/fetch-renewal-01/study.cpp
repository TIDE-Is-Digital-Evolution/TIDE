// Fetch-renewal study (docs/research/fetch-renewal-rq.md): one world per call.
// Pass 1 replays a lattice-size-01 world (read_fetch access, retain reclamation, R..CLD founder) with
// an analysis-only observer. It keeps every lifetime with its material parent (the lattice-size vote
// rule), the census of lattice-size-01 at every grid level of mean material generation G, and every
// fetch-dependent birth (FDB) of an RCCCJD executor: a birth whose gestation fetched at least one
// instruction from a living neighbor. Pass 2 replays the bare world, forks executors at their births
// to confirm fetch dependence, and scores renewal depth for sampled starts.
// The observer only reads events; the bare replay's state hash at the stop tick must equal pass 1's.
#include "vm.hpp"

#include <algorithm>
#include <array>
#include <chrono>
#include <climits>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <string_view>
#include <unordered_map>
#include <vector>

namespace {
using namespace tide;
using u64 = std::uint64_t;

void require(bool ok, const std::string& what) {
    if (!ok) throw std::logic_error(what);
}
constexpr std::string_view alphabet = "R.JTSH+>CLDP";
constexpr int length = 6;
int digit(unsigned char b) {
    if (b == 0) return 0;
    const auto p = alphabet.find(static_cast<char>(b));
    require(p != std::string_view::npos, "byte outside the genome alphabet");
    return static_cast<int>(p) + 1;
}
int encode(const std::string& g) {
    require(g.size() == length, "genome length");
    int code = 0;
    for (int i = length - 1; i >= 0; --i) code = code * 13 + digit(static_cast<unsigned char>(g[i]));
    return code;
}
std::string decode(int code) {
    std::string g(length, '\0');
    for (int i = 0; i < length; ++i, code /= 13) {
        const int d = code % 13;
        g[i] = d ? alphabet[d - 1] : '\0';
    }
    return g;
}
std::string hex(const std::string& bytes) {
    constexpr char digits[] = "0123456789abcdef";
    std::string out;
    for (unsigned char c : bytes) { out += digits[c >> 4]; out += digits[c & 15]; }
    return out;
}
u64 mix(u64 x) {
    x += 0x9e3779b97f4a7c15ULL;
    x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL;
    x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL;
    return x ^ (x >> 31);
}

struct Settings {
    std::string out, focus = "RCCCJD";
    int width = 32, height = 32, seed = 0;
    int step = 256, lo = 4096, hi = 12288, stop = 16384; // G grid step, window [lo, hi), stop level
    int follow = 1296, sample = 64, max_depth = 4;
    long min_ticks = 0;    // run at least this many ticks (validation: lattice-size's 2^16 horizon)
    long max_ticks = 1L << 22;
    bool reverse = false;
};
World initial(const Settings& s) {
    Config c;
    c.width = s.width; c.height = s.height; c.boundary = Boundary::torus;
    c.placement = Placement::first_free; c.max_age = 80; c.mutation_ppm = 20000;
    c.access = {true, true}; c.reclamation = Reclamation::retain; c.seed = static_cast<Tick>(s.seed);
    World w(c);
    w.seed_site(w.index(s.width / 4, s.height / 2), "R..CLD");
    return w;
}

// Every lifetime. Ids are assigned in birth order (ascending birth tick), so an ancestor's id is
// always smaller than its descendant's.
struct Person { int born = 0, death = -1, site = -1, geno = 0, mparent = -1, depth = 0, births = 0; };
// A fetch-dependent birth, one record per provider: executor, child, provider, the first tick in the
// gestation at which the executor fetched from that provider, the number of instructions fetched
// from it, and the ids of the executor's living neighbors at that first fetch (-1 if none).
struct Fdb { int tick = 0, exe = -1, child = -1, prov = -1, first = 0, count = 0; std::array<int, 4> nb{-1, -1, -1, -1}; };

// Scoring on a pedigree. Descent is strict and follows material-parent links within one genotype.
struct Scorer {
    const std::vector<Person>& P;
    const std::vector<Fdb>& F;
    int focus, follow;
    int dead(int i) const { return P[i].death < 0 ? INT_MAX : P[i].death; }
    bool descends(int x, int a) const {
        if (x < 0 || a < 0 || x <= a) return false;
        const int g = P[a].geno;
        if (P[x].geno != g) return false;
        int y = x;
        while (y > a) {
            const int m = P[y].mparent;
            if (m < 0 || P[m].geno != g) return false;
            y = m;
        }
        return y == a;
    }
    bool is_or_descends(int x, int a) const { return x == a || descends(x, a); }
    // FDBs with tick in (t, t + follow].
    std::pair<size_t, size_t> range(int t) const {
        auto lo = std::upper_bound(F.begin(), F.end(), t, [](int v, const Fdb& f) { return v < f.tick; });
        auto hi = std::upper_bound(F.begin(), F.end(), t + follow, [](int v, const Fdb& f) { return v < f.tick; });
        return {static_cast<size_t>(lo - F.begin()), static_cast<size_t>(hi - F.begin())};
    }
    // Conditions 1 and 2: every fetch from the new provider follows both original deaths; four
    // distinct individuals; both new ones born after the later original birth.
    bool turnover(const Fdb& b, const Fdb& n) const {
        const int gone = std::max(dead(b.exe), dead(b.prov));
        if (gone == INT_MAX || n.first <= gone) return false;
        if (n.exe == n.prov || n.exe == b.exe || n.exe == b.prov || n.prov == b.exe || n.prov == b.prov) return false;
        const int older = std::max(P[b.exe].born, P[b.prov].born);
        return P[n.exe].born > older && P[n.prov].born > older;
    }
    // Renewal without the confirmation of the new executor (conditions 1, 2, descent of 3, 4, 5).
    bool renews(const Fdb& b, const Fdb& n) const {
        return n.tick > b.tick && n.tick <= b.tick + follow && turnover(b, n) && descends(n.exe, b.exe) &&
               descends(n.prov, b.prov) && (is_or_descends(n.exe, b.child) || is_or_descends(n.prov, b.child));
    }
    // Executor-only continuation (conditions 1, 2, descent of 3 for the executor, 5), provider unrelated.
    bool handoff(const Fdb& b, const Fdb& n) const {
        return n.tick > b.tick && n.tick <= b.tick + follow && turnover(b, n) && descends(n.exe, b.exe) &&
               !descends(n.prov, b.prov);
    }
    // F3 terms over post-turnover FDBs by descendants of the start's executor.
    struct Continuity { int n = 0; double obs = 0, null = 0; };
    Continuity continuity(const Fdb& b) const {
        Continuity c;
        const auto [lo, hi] = range(b.tick);
        for (size_t k = lo; k < hi; ++k) {
            const Fdb& n = F[k];
            if (!turnover(b, n) || !descends(n.exe, b.exe)) continue;
            ++c.n;
            c.obs += descends(n.prov, b.prov);
            int living = 0, kin = 0;
            for (int x : n.nb)
                if (x >= 0) { ++living; kin += descends(x, b.prov); }
            require(living > 0, "provider missing from its executor's neighbors");
            c.null += static_cast<double>(kin) / living;
        }
        return c;
    }
    // Kin provision: an RCCCJD provider sharing a same-genotype material ancestor (or being one) with
    // its executor, among individuals born within the follow horizon before the birth.
    bool kin(const Fdb& b) const {
        if (P[b.prov].geno != focus || P[b.exe].geno != focus) return false;
        const int floor_tick = b.tick - follow;
        std::vector<int> mine;
        for (int y = b.exe; y >= 0 && P[y].geno == focus && P[y].born >= floor_tick; y = P[y].mparent) mine.push_back(y);
        for (int y = b.prov; y >= 0 && P[y].geno == focus && P[y].born >= floor_tick; y = P[y].mparent)
            if (std::find(mine.begin(), mine.end(), y) != mine.end()) return true;
        return false;
    }
};

// Renewal depth with confirmed executors, capped at max_depth. Children are computed lazily and kept.
struct Depth {
    const Scorer& sc;
    int max_depth, last_tick; // last tick recorded by pass 1
    std::unordered_map<int, std::vector<int>> kids;
    std::map<std::pair<int, int>, int> memo;
    bool truncated = false; // some explored horizon reached past the stop tick
    const std::vector<int>& children(int b) {
        auto it = kids.find(b);
        if (it != kids.end()) return it->second;
        std::vector<int> v;
        const Fdb& f = sc.F[b];
        truncated |= f.tick + sc.follow > last_tick;
        const auto [lo, hi] = sc.range(f.tick);
        for (size_t k = lo; k < hi; ++k)
            if (sc.renews(f, sc.F[k])) v.push_back(static_cast<int>(k));
        return kids.emplace(b, std::move(v)).first->second;
    }
    // Executors of every candidate reachable from b within the remaining depth budget.
    void closure(int b, int budget, std::set<int>& exes, std::set<std::pair<int, int>>& seen) {
        if (budget == 0 || !seen.insert({b, budget}).second) return;
        for (int c : children(b)) {
            exes.insert(sc.F[c].exe);
            closure(c, budget - 1, exes, seen);
        }
    }
    int depth(int b, int budget, const std::unordered_map<int, char>& confirmed) {
        if (budget == 0) return 0;
        if (auto it = memo.find({b, budget}); it != memo.end()) return it->second;
        int best = 0;
        for (int c : children(b)) {
            if (!confirmed.at(sc.F[c].exe)) continue;
            best = std::max(best, 1 + depth(c, budget - 1, confirmed));
            if (best == budget) break;
        }
        memo[{b, budget}] = best;
        return best;
    }
};

// Lifetime fork at the focal's birth: births to its age death, and blocked fetches (denied jumps).
struct Fork { int births = 0, blocked = 0; };
Fork lifetime(const World& base, int site, Access access) {
    World f = base;
    const Tick born = f.at(site).born;
    require(f.at(site).kind == Bank::occupied && born == f.tick(), "fork is not at the focal's birth");
    f.set_access(site, access);
    const Tick death = born + f.config().max_age + 1;
    Fork r;
    std::vector<Event> ev;
    while (true) {
        const int target = f.at(site).cpu.target;
        f.step(&ev);
        for (const auto& e : ev)
            if (e.actor == site && e.effect == Effect::denied_jump) ++r.blocked;
        const auto& x = f.at(site);
        if (x.kind != Bank::occupied || x.born != born) {
            require(f.tick() == death, "focal lifetime");
            return r;
        }
        require(f.tick() < death, "focal outlived its age limit");
        if (target >= 0 && f.at(target).kind == Bank::occupied && f.at(target).born == f.tick()) ++r.births;
    }
}
struct Confirm { int ord = 0, denied = 0, blocked = 0; bool ok = false; };
Confirm confirm(const World& base, int site) {
    Confirm c;
    c.ord = lifetime(base, site, {true, true}).births;
    const Fork d = lifetime(base, site, {true, false});
    c.denied = d.births; c.blocked = d.blocked;
    c.ok = c.ord > 0 && c.denied == 0 && c.blocked > 0;
    return c;
}

struct Study {
    Settings s;
    std::vector<Person> P;
    std::vector<Fdb> F;
    std::string hash_stop, hash_replay;
    std::ofstream worldf, censusf, startsf, edgesf, providersf;

    explicit Study(Settings settings) : s(std::move(settings)) {}
    std::ofstream open(const char* name, const char* header) {
        std::ofstream f(s.out + "/" + name);
        require(f.good(), std::string("cannot write ") + name);
        f << header << '\n';
        f.precision(10);
        return f;
    }

    void run() {
        const auto t0 = std::chrono::steady_clock::now();
        worldf = open("world.tsv", "seed\twidth\theight\tstatus\tstop_tick\tlo_tick\thi_tick\tticks\tbirths\tfocus_births\tfdb_records\tfdb_births\twindow_records\twindow_births\twindow_executors\tsampled\tconfirmed_starts\tdepth1\tdepth2\tF1\tF2\tF3\tF3_starts\thandoff_starts\tkin_records\tkin_share\tmax_depth\tdepth_capped\ttruncated\tcandidates\tforks\tlosses\tledger_fetch_living\thash_stop\thash_replay\tevent_digest\thash_end\tpass1_seconds\tpass2_seconds");
        censusf = open("census.tsv", "level\ttick\talive\treserved\tfree_with_bytes\tfree_empty\tfocus\tfocus_bearing_living\tfocus_bearing_reserved\tfocus_bearing_free_with_bytes\tfocus_bearing_free_empty\tfocus_neighbors_free_with_bytes\tfocus_neighbors_focus");
        startsf = open("starts.tsv", "kind\tloss_level\tloss_tick\trecord\ttick\texecutor\texecutor_site\texecutor_born\texecutor_death\tchild\tchild_genotype\tprovider\tprovider_site\tprovider_born\tprovider_death\tprovider_genotype\tfirst_fetch\tfetches\tordinary\tfetch_denied\tblocked\tconfirmed\tcandidates\trenewals\tdepth\thandoffs\tF3_n\tF3_obs\tF3_null\tkin\texecutor_lineage_end\tprovider_lineage_end\texecutor_outlived");
        edgesf = open("renewals.tsv", "start_record\tfrom_record\tto_record\ttick\texecutor\tprovider\tchild\tprovider_genotype\tconfirmed");
        providersf = open("providers.tsv", "provider_genotype\twindow_records\tsampled_starts");

        World w = initial(s);
        const int N = w.size();
        const int focus = encode(s.focus);
        std::vector<int> id_at(N, -1);
        std::vector<std::string> bytes(N);
        std::vector<std::array<int, length>> owner(N);
        for (auto& o : owner) o.fill(-1);
        struct Rec { int sup = -1; };
        std::vector<std::array<Rec, length>> recs(N);
        struct Gest { int prov, first, count; std::array<int, 4> nb; };
        std::vector<std::vector<Gest>> gest(N);
        std::vector<int> wcount(N, 0);
        auto clear_recs = [&](int a) { for (auto& r : recs[a]) r = Rec{}; };

        const int founder_site = w.index(s.width / 4, s.height / 2);
        P.push_back({0, -1, founder_site, encode(w.at(founder_site).bytes), -1, 0, 0});
        id_at[founder_site] = 0;
        bytes[founder_site] = w.at(founder_site).bytes;
        owner[founder_site].fill(0);
        long long depth_sum = 0;
        long living = 1, births = 0, focus_births = 0, focus_living = 0;
        focus_living += P[0].geno == focus;

        // Census at each grid level, as in lattice-size-01.
        auto take_census = [&](int level, long tick) {
            std::array<long, 4> kinds{};
            std::array<long, 7> fc{};
            for (int i = 0; i < N; ++i) {
                const auto& x = w.at(i);
                kinds[x.kind == Bank::occupied ? 0 : x.kind == Bank::reserved ? 1 : x.bytes.empty() ? 3 : 2]++;
                if (x.kind != Bank::occupied || x.bytes != s.focus) continue;
                ++fc[0];
                const int b = w.neighbor(i, x.cpu.bearing);
                const auto& y = w.at(b);
                fc[y.kind == Bank::occupied ? 1 : y.kind == Bank::reserved ? 2 : y.bytes.empty() ? 4 : 3]++;
                for (int d = 0; d < 4; ++d) {
                    const auto& z = w.at(w.neighbor(i, d));
                    fc[5] += z.kind == Bank::free && !z.bytes.empty();
                    fc[6] += z.kind == Bank::occupied && z.bytes == s.focus;
                }
            }
            require(fc[0] == focus_living, "focus count mirror diverged");
            censusf << level << '\t' << tick;
            for (long k : kinds) censusf << '\t' << k;
            for (long k : fc) censusf << '\t' << k;
            censusf << '\n';
        };
        std::vector<std::pair<int, long>> levels; // (level, focus carriers)
        std::vector<long> level_ticks;
        take_census(0, 0);
        levels.push_back({0, focus_living});
        level_ticks.push_back(0);
        int next_level = s.step;
        long stop_tick = -1, lo_tick = -1, hi_tick = -1, extinction = -1;
        if (s.lo == 0) lo_tick = 0;
        std::vector<long> zero_ticks; // ticks at which living RCCCJD carriers fell to zero

        u64 digest = 14695981039346656037ULL; // lattice-size-01's event digest
        auto fold = [&](u64 v) { digest = (digest ^ v) * 1099511628211ULL; };
        auto field = [](int v, int shift) { return static_cast<u64>(static_cast<std::uint16_t>(v + 1)) << shift; };
        long ledger_fetch_living = 0; // fetches from living neighbors by RCCCJD in attempts ending at birth
        std::vector<long> attempt_fetch(N, 0);

        std::vector<Event> events;
        struct Birth { int actor, child, mparent; int geno; };
        struct Write { int site, offset, sup; unsigned char out; };
        std::vector<Birth> born;
        std::vector<Write> writes;
        std::vector<int> died, reserved;
        // Pass 1 continues past the stop level so that every candidate within the depth budget's
        // horizons is recorded and has died: a tail of max_depth follow horizons plus two lifetimes.
        const long tail = static_cast<long>(s.max_depth) * s.follow + 2 * 81;
        long tick = 0;
        while (true) {
            if (stop_tick >= 0 && tick >= std::max(s.min_ticks, stop_tick + tail)) break;
            require(tick < s.max_ticks, "stop level not reached within max_ticks");
            ++tick;
            w.step(&events, s.reverse);
            born.clear(); writes.clear(); died.clear(); reserved.clear();
            fold(static_cast<u64>(tick));
            for (const auto& e : events) {
                fold(field(e.actor, 0) | field(static_cast<int>(e.effect), 16) | field(e.op, 32) | field(e.fetch_site, 48));
                fold(field(e.pc, 0) | field(e.read_site, 16) | field(e.read_offset, 32) | field(e.target, 48));
                fold(field(e.write_offset, 0) | field(e.input, 16) | field(e.output, 32) | field(static_cast<int>(e.actor_born), 48));
                for (unsigned char c : e.product) fold(c);
                const int me = id_at[e.actor];
                require(me >= 0 && P[me].born == static_cast<int>(e.actor_born), "actor mirror diverged");
                const bool is_focus = P[me].geno == focus;
                if (e.fetch_site >= 0 && e.fetch_site != e.actor && e.effect != Effect::bad_fetch &&
                    e.fetch_contact.kind == Bank::occupied) {
                    const int pid = id_at[e.fetch_site];
                    require(pid >= 0 && P[pid].born == static_cast<int>(e.fetch_contact.born), "provider mirror diverged");
                    if (is_focus) {
                        ++attempt_fetch[e.actor];
                        auto& g = gest[e.actor];
                        auto it = std::find_if(g.begin(), g.end(), [&](const Gest& x) { return x.prov == pid; });
                        if (it == g.end()) {
                            Gest x{pid, static_cast<int>(tick), 1, {}};
                            for (int d = 0; d < 4; ++d) x.nb[d] = id_at[w.neighbor(e.actor, d)];
                            g.push_back(x);
                        } else ++it->count;
                    }
                }
                switch (e.effect) {
                case Effect::copy: {
                    require(e.read_site >= 0 && e.read_offset < static_cast<int>(bytes[e.read_site].size()) &&
                            static_cast<unsigned char>(bytes[e.read_site][e.read_offset]) == e.input,
                            "mirror input mismatch");
                    recs[e.actor][e.write_offset] = {owner[e.read_site][e.read_offset]};
                    writes.push_back({e.target, e.write_offset, owner[e.read_site][e.read_offset], static_cast<unsigned char>(e.output)});
                    break;
                }
                case Effect::birth: {
                    // Material parent: lattice-size-01's vote over byte suppliers, ties to the executor.
                    const auto& r = recs[e.actor];
                    std::array<int, length> votes{};
                    int best = -1, best_votes = 0;
                    for (int i = 0; i < length; ++i) {
                        if (r[i].sup < 0) continue;
                        int v = 0;
                        for (int j = 0; j < length; ++j) v += r[j].sup == r[i].sup;
                        votes[i] = v;
                        if (v > best_votes) { best_votes = v; best = r[i].sup; }
                    }
                    int mparent = best;
                    if (best >= 0) {
                        bool exec_tied = false;
                        for (int i = 0; i < length; ++i) exec_tied |= r[i].sup == me && votes[i] == best_votes;
                        if (exec_tied) mparent = me;
                        else
                            for (int i = 0; i < length; ++i)
                                if (r[i].sup >= 0 && votes[i] == best_votes) { mparent = r[i].sup; break; }
                    } else mparent = me;
                    born.push_back({e.actor, e.target, mparent, encode(e.product)});
                    if (is_focus) ledger_fetch_living += attempt_fetch[e.actor];
                    attempt_fetch[e.actor] = 0;
                    break;
                }
                case Effect::failed_division:
                    attempt_fetch[e.actor] = 0;
                    gest[e.actor].clear();
                    break;
                case Effect::death:
                    died.push_back(e.actor);
                    attempt_fetch[e.actor] = 0;
                    break;
                case Effect::reserve: reserved.push_back(e.actor); break;
                default: break;
                }
            }
            for (const auto& x : writes) {
                require(x.site >= 0 && x.offset < static_cast<int>(bytes[x.site].size()), "write outside bank");
                bytes[x.site][x.offset] = static_cast<char>(x.out);
                wcount[x.site] = x.offset + 1;
                owner[x.site][x.offset] = x.sup;
            }
            for (const auto& b : born) {
                require(bytes[b.child] == decode(b.geno), "mirror product mismatch");
                const int id = static_cast<int>(P.size());
                const int exe = id_at[b.actor];
                P.push_back({static_cast<int>(tick), -1, b.child, b.geno, b.mparent, P[b.mparent].depth + 1, 0});
                ++P[exe].births;
                ++births; living += 1; depth_sum += P[id].depth;
                if (b.geno == focus) { ++focus_births; ++focus_living; }
                id_at[b.child] = id;
                owner[b.child].fill(id);
                clear_recs(b.actor);
                if (P[exe].geno == focus)
                    for (const auto& g : gest[b.actor])
                        F.push_back({static_cast<int>(tick), exe, id, g.prov, g.first, g.count, g.nb});
                gest[b.actor].clear();
                gest[b.child].clear();
            }
            for (int a : died) {
                const int id = id_at[a];
                P[id].death = static_cast<int>(tick);
                depth_sum -= P[id].depth; living -= 1;
                if (P[id].geno == focus && --focus_living == 0) zero_ticks.push_back(tick);
                id_at[a] = -1;
                gest[a].clear();
                clear_recs(a);
            }
            for (int a : reserved) {
                const int dest = w.at(a).cpu.target;
                require(dest >= 0 && w.at(dest).kind == Bank::reserved && w.at(dest).owner == a, "reservation");
                const size_t len = bytes[a].size();
                for (size_t i = len; i < bytes[dest].size(); ++i) owner[dest][i] = -1;
                for (size_t i = bytes[dest].size(); i < len; ++i) owner[dest][i] = -1;
                bytes[dest].resize(len, '\0');
                wcount[dest] = 0;
                clear_recs(a);
            }
            if (living == 0) {
                if (extinction < 0) extinction = tick;
                if (stop_tick < 0) stop_tick = tick;
            } else if (stop_tick < 0) {
                const double g = static_cast<double>(depth_sum) / static_cast<double>(living);
                while (next_level <= s.stop && g >= next_level) {
                    take_census(next_level, tick);
                    levels.push_back({next_level, focus_living});
                    level_ticks.push_back(tick);
                    if (next_level == s.lo) lo_tick = tick;
                    if (next_level == s.hi) hi_tick = tick;
                    if (next_level == s.stop) stop_tick = tick;
                    next_level += s.step;
                }
            }
            if (tick % 4096 == 0) {
                w.check();
                for (int i = 0; i < N; ++i) {
                    const auto& site = w.at(i);
                    require(site.bytes == bytes[i], "byte mirror diverged");
                    require((site.kind == Bank::occupied) == (id_at[i] >= 0), "occupancy mirror diverged");
                    if (id_at[i] >= 0) require(static_cast<int>(site.born) == P[id_at[i]].born &&
                                               encode(site.bytes) == P[id_at[i]].geno, "lifetime mirror diverged");
                }
            }
            if (stop_tick >= 0 && tick == stop_tick) hash_stop = w.hash();
        }
        const long ticks = tick;
        const std::string hash_end = w.hash();
        require(1 + births - static_cast<long>(std::count_if(P.begin(), P.end(), [](const Person& p) { return p.death >= 0; })) == living,
                "population balance");
        require(std::is_sorted(F.begin(), F.end(), [](const Fdb& a, const Fdb& b) { return a.tick < b.tick; }), "FDB order");
        const double pass1 = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();

        // Starts: every FDB in the window [lo_tick, hi_tick); a uniform sample without replacement.
        const auto t1 = std::chrono::steady_clock::now();
        Scorer sc{P, F, focus, s.follow};
        const long window_end = hi_tick >= 0 ? hi_tick : stop_tick;
        std::vector<int> window;
        std::set<int> window_births, window_exes;
        std::map<int, std::array<long, 2>> provider_genotypes;
        long kin_records = 0;
        if (lo_tick >= 0)
            for (int k = 0; k < static_cast<int>(F.size()); ++k)
                if (F[k].tick >= lo_tick && F[k].tick < window_end) {
                    window.push_back(k);
                    window_births.insert(F[k].child);
                    window_exes.insert(F[k].exe);
                    ++provider_genotypes[P[F[k].prov].geno][0];
                    kin_records += sc.kin(F[k]);
                }
        std::vector<int> pool = window;
        u64 counter = 0;
        const u64 key = mix(mix(static_cast<u64>(s.seed)) ^ 0x4645544348524e57ULL);
        const int take = std::min<int>(s.sample, static_cast<int>(pool.size()));
        for (int i = 0; i < take; ++i) {
            const u64 j = static_cast<u64>(i) + mix(key ^ mix(++counter)) % static_cast<u64>(pool.size() - i);
            std::swap(pool[i], pool[j]);
        }
        struct Start { std::string kind; int loss_level = -1; long loss_tick = -1; int rec; };
        std::vector<Start> starts;
        for (int i = 0; i < take; ++i) starts.push_back({"sample", -1, -1, pool[i]});
        std::sort(starts.begin(), starts.end(), [](const Start& a, const Start& b) { return a.rec < b.rec; });
        // Loss starts: for each filter-free global loss between consecutive window levels (lattice-size-01's
        // definition), the last FDB before the tick at which the last carrier died.
        int losses = 0;
        for (size_t k = 1; k < levels.size(); ++k) {
            if (levels[k - 1].first < s.lo || levels[k - 1].second == 0 || levels[k].second != 0) continue;
            ++losses;
            long at = -1;
            for (long z : zero_ticks) if (z > level_ticks[k - 1] && z <= level_ticks[k]) at = z;
            require(at > 0, "loss tick");
            int rec = -1;
            for (int j = 0; j < static_cast<int>(F.size()) && F[j].tick <= at; ++j) rec = j;
            if (rec >= 0) starts.push_back({"loss", levels[k].first, at, rec});
        }

        // Candidate closure, then one bare replay that forks every executor to be confirmed.
        Depth dp{sc, s.max_depth, static_cast<int>(ticks), {}, {}, false};
        std::set<int> exes;
        std::set<std::pair<int, int>> seen;
        std::map<int, std::vector<int>> handoffs;
        for (const auto& st : starts) {
            exes.insert(F[st.rec].exe);
            dp.closure(st.rec, s.max_depth, exes, seen);
            const auto [lo, hi] = sc.range(F[st.rec].tick);
            auto& h = handoffs[st.rec];
            for (size_t k = lo; k < hi; ++k)
                if (sc.handoff(F[st.rec], F[k])) { h.push_back(static_cast<int>(k)); exes.insert(F[k].exe); }
        }
        std::vector<int> order(exes.begin(), exes.end()); // ids ascend with birth tick
        std::unordered_map<int, char> confirmed;
        std::unordered_map<int, Confirm> forks;
        World r = initial(s);
        auto advance = [&](long to) {
            while (static_cast<long>(r.tick()) < to) {
                r.step();
                if (static_cast<long>(r.tick()) == stop_tick) hash_replay = r.hash();
            }
        };
        for (int id : order) {
            require(P[id].death >= 0, "executor alive at the end of pass 1");
            advance(P[id].born);
            const auto& site = r.at(P[id].site);
            require(site.kind == Bank::occupied && static_cast<int>(site.born) == P[id].born &&
                    encode(site.bytes) == P[id].geno, "fork does not match executor");
            const Confirm c = confirm(r, P[id].site);
            require(c.ord == P[id].births, "ordinary fork births differ from the field");
            forks[id] = c;
            confirmed[id] = c.ok;
        }
        advance(stop_tick);
        if (stop_tick == 0) hash_replay = r.hash();
        require(hash_replay == hash_stop, "bare replay differs from the observed run at the stop tick");

        // Score.
        long confirmed_starts = 0, depth1 = 0, depth2 = 0, handoff_starts = 0, f3_starts = 0;
        double f3_sum = 0;
        int max_depth = 0;
        bool capped = false;
        for (const auto& st : starts) {
            const Fdb& b = F[st.rec];
            const Confirm& c = forks.at(b.exe);
            const bool sampled = st.kind == "sample";
            if (sampled) ++provider_genotypes[P[b.prov].geno][1];
            int depth = -1, renewals = 0, nh = 0;
            Scorer::Continuity cont;
            if (c.ok) {
                depth = dp.depth(st.rec, s.max_depth, confirmed);
                for (int k : dp.children(st.rec)) renewals += confirmed.at(F[k].exe);
                for (int k : handoffs.at(st.rec)) nh += confirmed.at(F[k].exe);
                cont = sc.continuity(b);
            }
            // Edges of the renewal tree explored from this start (depth 1, candidates and confirmed).
            for (int k : dp.children(st.rec))
                edgesf << st.rec << '\t' << st.rec << '\t' << k << '\t' << F[k].tick << '\t' << F[k].exe << '\t' << F[k].prov
                       << '\t' << F[k].child << '\t' << hex(decode(P[F[k].prov].geno)) << '\t' << int(confirmed.at(F[k].exe)) << '\n';
            if (sampled && c.ok) {
                ++confirmed_starts;
                depth1 += depth >= 1; depth2 += depth >= 2;
                handoff_starts += nh > 0;
                max_depth = std::max(max_depth, depth);
                capped |= depth == s.max_depth;
                if (cont.n > 0) { ++f3_starts; f3_sum += (cont.obs - cont.null) / cont.n; }
            }
            // Lineage ends for loss starts: last death among the executor's same-genotype descendants
            // born up to the loss, and among the provider's born up to that end plus one lifetime.
            long exe_end = -1, prov_end = -1;
            if (!sampled) {
                for (int x = b.exe; x < static_cast<int>(P.size()) && P[x].born <= st.loss_tick; ++x)
                    if (sc.is_or_descends(x, b.exe)) exe_end = std::max<long>(exe_end, sc.dead(x));
                for (int x = b.prov; x < static_cast<int>(P.size()) && P[x].born <= exe_end + 80; ++x)
                    if (sc.is_or_descends(x, b.prov)) prov_end = std::max<long>(prov_end, sc.dead(x));
            }
            startsf << st.kind << '\t' << st.loss_level << '\t' << st.loss_tick << '\t' << st.rec << '\t' << b.tick << '\t'
                    << b.exe << '\t' << P[b.exe].site << '\t' << P[b.exe].born << '\t' << P[b.exe].death << '\t' << b.child << '\t'
                    << hex(decode(P[b.child].geno)) << '\t' << b.prov << '\t' << P[b.prov].site << '\t' << P[b.prov].born << '\t'
                    << P[b.prov].death << '\t' << hex(decode(P[b.prov].geno)) << '\t' << b.first << '\t' << b.count << '\t'
                    << c.ord << '\t' << c.denied << '\t' << c.blocked << '\t' << int(c.ok) << '\t' << dp.children(st.rec).size()
                    << '\t' << renewals << '\t' << depth << '\t' << nh << '\t' << cont.n << '\t' << cont.obs << '\t' << cont.null
                    << '\t' << int(sc.kin(b)) << '\t' << exe_end << '\t' << (prov_end == INT_MAX ? -2 : prov_end) << '\t'
                    << (sampled ? -1 : int(exe_end > prov_end)) << '\n';
        }
        for (const auto& [g, v] : provider_genotypes) providersf << hex(decode(g)) << '\t' << v[0] << '\t' << v[1] << '\n';
        const double pass2 = std::chrono::duration<double>(std::chrono::steady_clock::now() - t1).count();

        std::set<int> fdb_births;
        for (const auto& f : F) fdb_births.insert(f.child);
        const char* status = extinction >= 0 ? "extinct" : "reached";
        auto frac = [](long a, long b) { return b ? static_cast<double>(a) / b : -1.0; };
        std::ostringstream dg;
        dg << std::hex << digest;
        worldf << s.seed << '\t' << s.width << '\t' << s.height << '\t' << status << '\t' << stop_tick << '\t' << lo_tick << '\t'
               << hi_tick << '\t' << ticks << '\t' << births << '\t' << focus_births << '\t' << F.size() << '\t' << fdb_births.size()
               << '\t' << window.size() << '\t' << window_births.size() << '\t' << window_exes.size() << '\t' << take << '\t'
               << confirmed_starts << '\t' << depth1 << '\t' << depth2 << '\t' << frac(depth1, confirmed_starts) << '\t'
               << frac(depth2, confirmed_starts) << '\t' << (f3_starts ? f3_sum / f3_starts : -9.0) << '\t' << f3_starts << '\t'
               << handoff_starts << '\t' << kin_records << '\t' << frac(kin_records, static_cast<long>(window.size())) << '\t'
               << max_depth << '\t' << int(capped) << '\t' << int(dp.truncated) << '\t' << order.size() << '\t' << forks.size()
               << '\t' << losses << '\t' << ledger_fetch_living << '\t' << hash_stop << '\t' << hash_replay << '\t' << dg.str()
               << '\t' << hash_end << '\t' << pass1 << '\t' << pass2 << '\n';
        for (auto* f : {&worldf, &censusf, &startsf, &edgesf, &providersf}) {
            f->flush();
            require(f->good(), "output write failed");
        }
    }
};

// Fixtures, printed as tab-separated lines for run.py to compare with expected values.
// Scorer: hand-built pedigrees. E = RCCCJD (focus), Q = R..CLD (provider genotype). Ticks in units of
// one, follow horizon 100.
void fixtures() {
    const int E = encode("RCCCJD"), Q = encode("R..CLD");
    auto person = [](int born, int death, int geno, int mparent) { return Person{born, death, -1, geno, mparent, 0, 1}; };
    struct Case { const char* name; std::vector<Person> P; std::vector<Fdb> F; int expected; };
    // ids: 0 E0, 1 P0, 2 c0 (E0's child), 3 P0's child, 4 c0's child, 5 unrelated Q
    std::vector<Person> base{person(0, 80, E, -1), person(0, 80, Q, -1), person(20, 100, E, 0), person(20, 100, Q, 1),
                             person(40, 120, E, 2), person(10, 90, Q, -1)};
    auto fdb = [](int tick, int exe, int child, int prov, int first) {
        Fdb f; f.tick = tick; f.exe = exe; f.child = child; f.prov = prov; f.first = first; f.count = 1;
        f.nb = {prov, -1, -1, -1};
        return f;
    };
    std::vector<Case> cases{
        // depth 0: only the original pair
        {"pair_only", base, {fdb(20, 0, 2, 1, 15)}, 0},
        // depth 1: c0 (E1) fetches from P0's child (P1) after both deaths at 80
        {"renewed", base, {fdb(20, 0, 2, 1, 15), fdb(95, 2, 6, 3, 90)}, 1},
        // depth 2: c0's child renews the renewal after the deaths of c0 and P1 (100)
        // ids here: 0 E0, 1 P0, 2 c0 = E1, 3 P1, 4 c1 = E2, 5 P2, 6 c2
        {"renewed_twice", {person(0, 80, E, -1), person(0, 80, Q, -1), person(20, 100, E, 0), person(20, 100, Q, 1),
                           person(95, 175, E, 2), person(60, 140, Q, 3), person(150, 230, E, 4)},
         {fdb(20, 0, 2, 1, 15), fdb(95, 2, 4, 3, 90), fdb(150, 4, 6, 5, 145)}, 2},
        // rejection: the new provider is fetched before P0's death
        {"early_fetch", base, {fdb(20, 0, 2, 1, 15), fdb(95, 2, 6, 3, 80)}, 0},
        // rejection: the new provider does not descend from P0
        {"unrelated_provider", base, {fdb(20, 0, 2, 1, 15), fdb(95, 2, 6, 5, 90)}, 0},
        // rejection: the new executor does not descend from E0
        {"unrelated_executor", [&] { auto p = base; p[4] = person(40, 120, E, -1); return p; }(),
         {fdb(20, 0, 2, 1, 15), fdb(95, 4, 6, 3, 90)}, 0},
        // rejection: outside the follow horizon
        {"late", [&] { auto p = base; p[2].death = 200; p[3].death = 200; return p; }(),
         {fdb(20, 0, 2, 1, 15), fdb(121, 2, 6, 3, 90)}, 0},
    };
    for (auto& c : cases) {
        if (c.P.size() < 7) c.P.push_back(person(95, 175, E, 2)); // id 6, child of the second FDB
        Scorer sc{c.P, c.F, E, 100};
        Depth dp{sc, 4, 1000, {}, {}, false};
        std::unordered_map<int, char> ok;
        for (size_t i = 0; i < c.P.size(); ++i) ok[static_cast<int>(i)] = 1;
        const int d = dp.depth(0, 4, ok);
        std::cout << "scorer\t" << c.name << '\t' << d << '\t' << c.expected << '\n';
        require(d == c.expected, std::string("scorer fixture failed: ") + c.name);
    }
    // Handoff and continuity on the unrelated-provider case.
    {
        auto P = base; P.push_back(person(95, 175, E, 2));
        std::vector<Fdb> F{fdb(20, 0, 2, 1, 15), fdb(95, 2, 6, 5, 90)};
        F[1].nb = {5, 3, -1, -1};
        Scorer sc{P, F, E, 100};
        const auto c = sc.continuity(F[0]);
        const bool h = sc.handoff(F[0], F[1]);
        std::cout << "scorer\thandoff\t" << h << '\t' << c.n << '\t' << c.obs << '\t' << c.null << '\n';
        require(h && c.n == 1 && c.obs == 0 && c.null == 0.5, "handoff or continuity fixture failed");
    }
    // Kin: a provider that is the executor's sibling.
    {
        std::vector<Person> P{person(0, 80, E, -1), person(10, 90, E, 0), person(12, 92, E, 0), person(30, 110, E, 1)};
        std::vector<Fdb> F{fdb(30, 1, 3, 2, 25)};
        Scorer sc{P, F, E, 100};
        std::cout << "scorer\tkin\t" << sc.kin(F[0]) << '\n';
        require(sc.kin(F[0]), "kin fixture failed");
    }
    // Real kernel: on a 2 x 2 bounded lattice without substitution, RCCCJD at (0, 0) facing R..CLD at
    // (1, 0). Its first birth must have exactly one provider, the founder at (1, 0), first fetched at
    // the tick after its jump; the fork must confirm it.
    {
        Config c;
        c.width = 2; c.height = 2; c.placement = Placement::first_free; c.max_age = 80; c.access = {true, true};
        World w(c);
        w.seed_site(0, "RCCCJD");
        w.seed_site(1, "R..CLD");
        const Confirm k = confirm(w, 0);
        std::vector<Event> ev;
        int jump = -1, first = -1, birth = -1, providers = 0;
        std::set<int> sources;
        for (int t = 1; t <= 80 && birth < 0; ++t) {
            w.step(&ev);
            for (const auto& e : ev) {
                if (e.actor != 0) continue;
                if (e.effect == Effect::jump && jump < 0) jump = t;
                if (e.fetch_site >= 0 && e.fetch_site != 0 && e.fetch_contact.kind == Bank::occupied) {
                    if (first < 0) first = t;
                    sources.insert(e.fetch_site);
                }
                if (e.effect == Effect::birth) birth = t;
            }
        }
        providers = static_cast<int>(sources.size());
        std::cout << "kernel\tpair\t" << jump << '\t' << first << '\t' << birth << '\t' << providers << '\t'
                  << (sources.count(1) ? 1 : 0) << '\t' << k.ord << '\t' << k.denied << '\t' << k.blocked << '\t' << k.ok << '\n';
        require(jump > 0 && first == jump + 1 && birth > first && providers == 1 && sources.count(1) && k.ok,
                "kernel pair fixture failed");
    }
}
}

int main(int argc, char** argv) {
    try {
        std::vector<std::string> args(argv + 1, argv + argc);
        if (args.size() == 1 && args[0] == "--fixtures") { fixtures(); return 0; }
        Settings s;
        for (size_t i = 0; i < args.size(); ++i) {
            auto next = [&]() -> const std::string& {
                if (i + 1 >= args.size()) throw std::invalid_argument("missing value for " + args[i]);
                return args[++i];
            };
            const auto& a = args[i];
            if (a == "--seed") s.seed = std::stoi(next());
            else if (a == "--size") { s.width = std::stoi(next()); s.height = std::stoi(next()); }
            else if (a == "--grid") { s.step = std::stoi(next()); s.lo = std::stoi(next()); s.hi = std::stoi(next()); s.stop = std::stoi(next()); }
            else if (a == "--follow") s.follow = std::stoi(next());
            else if (a == "--sample") s.sample = std::stoi(next());
            else if (a == "--max-depth") s.max_depth = std::stoi(next());
            else if (a == "--min-ticks") s.min_ticks = std::stol(next());
            else if (a == "--reverse") s.reverse = true;
            else if (a == "--out") s.out = next();
            else throw std::invalid_argument("unknown argument " + a);
        }
        require(!s.out.empty(), "--out required");
        require(s.lo % s.step == 0 && s.hi % s.step == 0 && s.stop % s.step == 0 && s.lo < s.hi && s.hi <= s.stop, "grid");
        Study study(s);
        study.run();
        std::cout << study.hash_stop << '\n';
    } catch (const std::exception& e) {
        std::cerr << "error: " << e.what() << '\n';
        return 1;
    }
}
