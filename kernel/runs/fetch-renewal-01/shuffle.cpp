// Lineage-shuffle control for fetch-renewal-01 (protocol-shuffle.md): one world per call.
// The frozen study is included unchanged (its main renamed) and runs first, writing its usual tables.
// The control then asks how often the same confirmed sampled starts would be renewed if every other
// FDB record's provider were redrawn uniformly among the executor's living neighbors at that record's
// first fetch that share the observed provider's genotype. The redraw keeps each record's executor,
// child, tick, first fetch and genotype composition, and breaks only which lineage supplied it.
// Replicate 0 is the identity draw and must reproduce the study's depths exactly. Executors reached
// in any replicate are confirmed by the study's fork rule in one further bare replay.
#define main frozen_study_main
#include "study.cpp"
#undef main

namespace {

std::vector<std::string> split(const std::string& line) {
    std::vector<std::string> out;
    std::string cur;
    for (char c : line) {
        if (c == '\t') { out.push_back(cur); cur.clear(); }
        else cur += c;
    }
    out.push_back(cur);
    return out;
}

// Rows of a tab-separated table as column -> value maps.
std::vector<std::map<std::string, std::string>> read_table(const std::string& path) {
    std::ifstream f(path);
    require(f.good(), "cannot read " + path);
    std::string line;
    require(static_cast<bool>(std::getline(f, line)), "empty table " + path);
    const auto head = split(line);
    std::vector<std::map<std::string, std::string>> rows;
    while (std::getline(f, line)) {
        const auto v = split(line);
        require(v.size() == head.size(), "ragged row in " + path);
        std::map<std::string, std::string> row;
        for (size_t i = 0; i < head.size(); ++i) row[head[i]] = v[i];
        rows.push_back(std::move(row));
    }
    return rows;
}

// Same-genotype living neighbors of record f's executor at its first fetch from the provider.
// The observed provider is always one of them.
int choices(const std::vector<Person>& P, const Fdb& f, std::array<int, 4>& out) {
    int n = 0;
    bool seen = false;
    for (int x : f.nb)
        if (x >= 0 && P[x].geno == P[f.prov].geno) {
            out[n++] = x;
            seen |= x == f.prov;
        }
    require(seen, "observed provider missing from its executor's neighbors");
    return n;
}

// Replicate r's providers in Fr: the identity at r = 0 and for start records, a uniform
// same-genotype redraw otherwise.
void draw(const std::vector<Person>& P, const std::vector<Fdb>& F, std::vector<Fdb>& Fr, int r, u64 key,
          const std::vector<char>& keep) {
    std::array<int, 4> c{};
    for (size_t k = 0; k < F.size(); ++k) {
        const int n = choices(P, F[k], c);
        if (r == 0 || keep[k] || n == 1) { Fr[k].prov = F[k].prov; continue; }
        const u64 h = mix(key ^ mix((static_cast<u64>(r) << 32) ^ static_cast<u64>(k)));
        Fr[k].prov = c[h % static_cast<u64>(n)];
    }
}

struct NullResult {
    std::vector<int> obs;                 // depth per start, replicate 0
    std::vector<int> d1, d2;              // replicates 1..R with depth >= 1, >= 2, per start
    std::vector<std::array<long, 2>> rep; // starts with depth >= 1, >= 2, per replicate 1..R
    size_t executors = 0;
};

// Scores starts (record indices of confirmed sampled starts) under R shuffled replicates.
// confirm_all(executors) returns the confirmation of every executor id it is given.
template <class ConfirmAll>
NullResult score_null(const std::vector<Person>& P, const std::vector<Fdb>& F, const std::vector<int>& starts, int focus,
                      int follow, int max_depth, int reps, u64 key, ConfirmAll confirm_all) {
    std::vector<char> keep(F.size(), 0);
    for (int s : starts) keep[s] = 1;
    std::vector<Fdb> Fr = F;
    std::set<int> exes;
    for (int r = 0; r <= reps; ++r) {
        draw(P, F, Fr, r, key, keep);
        Scorer sc{P, Fr, focus, follow};
        Depth dp{sc, max_depth, INT_MAX, {}, {}, false};
        std::set<std::pair<int, int>> seen;
        for (int s : starts) {
            exes.insert(F[s].exe);
            dp.closure(s, max_depth, exes, seen);
        }
    }
    const std::unordered_map<int, char> confirmed = confirm_all(std::vector<int>(exes.begin(), exes.end()));
    NullResult out;
    out.executors = exes.size();
    out.obs.assign(starts.size(), 0);
    out.d1.assign(starts.size(), 0);
    out.d2.assign(starts.size(), 0);
    for (int r = 0; r <= reps; ++r) {
        draw(P, F, Fr, r, key, keep);
        Scorer sc{P, Fr, focus, follow};
        Depth dp{sc, max_depth, INT_MAX, {}, {}, false};
        std::array<long, 2> n{};
        for (size_t i = 0; i < starts.size(); ++i) {
            const int d = dp.depth(starts[i], max_depth, confirmed);
            if (r == 0) { out.obs[i] = d; continue; }
            out.d1[i] += d >= 1; out.d2[i] += d >= 2;
            n[0] += d >= 1; n[1] += d >= 2;
        }
        if (r > 0) out.rep.push_back(n);
    }
    return out;
}

void run_null(Study& study, int reps) {
    const auto t0 = std::chrono::steady_clock::now();
    const Settings& s = study.s;
    const auto& P = study.P;
    const auto& F = study.F;
    const int focus = encode(s.focus);
    const auto world = read_table(s.out + "/world.tsv").at(0);
    const long stop_tick = std::stol(world.at("stop_tick")), lo_tick = std::stol(world.at("lo_tick"));
    const long hi_raw = std::stol(world.at("hi_tick")), hi_tick = hi_raw >= 0 ? hi_raw : stop_tick;
    // Confirmed sampled starts and their depths, as the study wrote them.
    std::vector<int> starts, depths;
    for (const auto& row : read_table(s.out + "/starts.tsv"))
        if (row.at("kind") == "sample" && row.at("confirmed") == "1") {
            starts.push_back(std::stoi(row.at("record")));
            depths.push_back(std::stoi(row.at("depth")));
        }
    const u64 key = mix(mix(static_cast<u64>(s.seed)) ^ 0x4c494e5348554646ULL);
    long forks = 0;
    auto confirm_all = [&](const std::vector<int>& order) {
        std::unordered_map<int, char> ok;
        World r = initial(s);
        std::string hash;
        auto advance = [&](long to) {
            while (static_cast<long>(r.tick()) < to) {
                r.step();
                if (static_cast<long>(r.tick()) == stop_tick) hash = r.hash();
            }
        };
        for (int id : order) { // ids ascend with birth tick
            require(P[id].death >= 0, "executor alive at the end of pass 1");
            advance(P[id].born);
            const auto& site = r.at(P[id].site);
            require(site.kind == Bank::occupied && static_cast<int>(site.born) == P[id].born &&
                    encode(site.bytes) == P[id].geno, "fork does not match executor");
            const Confirm c = confirm(r, P[id].site);
            require(c.ord == P[id].births, "ordinary fork births differ from the field");
            ok[id] = c.ok;
            ++forks;
        }
        advance(stop_tick);
        if (stop_tick == 0) hash = r.hash();
        require(hash == study.hash_stop, "null replay differs from the observed run at the stop tick");
        return ok;
    };
    NullResult nr = score_null(P, F, starts, focus, s.follow, s.max_depth, reps, key, confirm_all);
    for (size_t i = 0; i < starts.size(); ++i)
        require(nr.obs[i] == depths[i], "identity replicate differs from the study's depth");

    // Choice sets over window records: how many same-genotype neighbors a redraw could pick from.
    long window = 0, single = 0, choice_sum = 0;
    std::array<int, 4> c{};
    for (const auto& f : F)
        if (lo_tick >= 0 && f.tick >= lo_tick && f.tick < hi_tick) {
            const int n = choices(P, f, c);
            ++window; single += n == 1; choice_sum += n;
        }

    auto open = [&](const char* name, const char* header) {
        std::ofstream f(s.out + "/" + name);
        require(f.good(), std::string("cannot write ") + name);
        f << header << '\n';
        f.precision(10);
        return f;
    };
    const long n = static_cast<long>(starts.size());
    long o1 = 0, o2 = 0;
    for (int d : nr.obs) { o1 += d >= 1; o2 += d >= 2; }
    double m1 = 0, m2 = 0;
    for (const auto& x : nr.rep) { m1 += x[0]; m2 += x[1]; }
    auto frac = [&](double a) { return n ? a / static_cast<double>(n) : -1.0; };
    {
        auto f = open("null_starts.tsv", "record\ttick\texecutor\tprovider\tdepth\treps\treps_depth1\treps_depth2");
        for (size_t i = 0; i < starts.size(); ++i)
            f << starts[i] << '\t' << F[starts[i]].tick << '\t' << F[starts[i]].exe << '\t' << F[starts[i]].prov << '\t'
              << nr.obs[i] << '\t' << reps << '\t' << nr.d1[i] << '\t' << nr.d2[i] << '\n';
        require(f.good(), "null_starts write failed");
    }
    {
        auto f = open("null_reps.tsv", "rep\tstarts\tdepth1\tdepth2\tF1\tF2");
        for (size_t r = 0; r < nr.rep.size(); ++r)
            f << r + 1 << '\t' << n << '\t' << nr.rep[r][0] << '\t' << nr.rep[r][1] << '\t' << frac(nr.rep[r][0]) << '\t'
              << frac(nr.rep[r][1]) << '\n';
        require(f.good(), "null_reps write failed");
    }
    const double seconds = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    {
        auto f = open("null_world.tsv", "seed\twidth\theight\tstarts\treps\tF1\tF2\tF1_null\tF2_null\tN1\tN2\twindow_records\t"
                                        "single_choice\tmean_choices\texecutors\tforks\tnull_seconds");
        const double r = reps;
        f << s.seed << '\t' << s.width << '\t' << s.height << '\t' << n << '\t' << reps << '\t' << frac(o1) << '\t' << frac(o2)
          << '\t' << frac(m1 / r) << '\t' << frac(m2 / r) << '\t' << (n ? frac(o1) - frac(m1 / r) : -9.0) << '\t'
          << (n ? frac(o2) - frac(m2 / r) : -9.0) << '\t' << window << '\t'
          << (window ? static_cast<double>(single) / window : -1.0) << '\t'
          << (window ? static_cast<double>(choice_sum) / window : -1.0) << '\t' << nr.executors << '\t' << forks << '\t'
          << seconds << '\n';
        require(f.good(), "null_world write failed");
    }
}

// Hand-built checks of the redraw. ids: 0 E0, 1 P0, 2 c0, 3 P0's child, 4 c0's child, 5 unrelated Q,
// 6 the second record's child, 7 an unrelated E neighbor.
void null_fixtures() {
    const int E = encode("RCCCJD"), Q = encode("R..CLD");
    auto person = [](int born, int death, int geno, int mparent) { return Person{born, death, -1, geno, mparent, 0, 1}; };
    std::vector<Person> P{person(0, 80, E, -1), person(0, 80, Q, -1), person(20, 100, E, 0), person(20, 100, Q, 1),
                          person(40, 120, E, 2), person(10, 90, Q, -1), person(95, 175, E, 2), person(10, 90, E, -1)};
    auto fdb = [](int tick, int exe, int child, int prov, int first, std::array<int, 4> nb) {
        Fdb f; f.tick = tick; f.exe = exe; f.child = child; f.prov = prov; f.first = first; f.count = 1; f.nb = nb;
        return f;
    };
    const int reps = 64;
    auto all_ok = [](const std::vector<int>& ids) {
        std::unordered_map<int, char> ok;
        for (int id : ids) ok[id] = 1;
        return ok;
    };
    // Two same-genotype neighbors, P0's child (3) and an unrelated Q (5): each replicate renews
    // exactly when the redraw picks 3, and both picks occur.
    {
        std::vector<Fdb> F{fdb(20, 0, 2, 1, 15, {1, -1, -1, -1}), fdb(95, 2, 6, 3, 90, {3, 5, -1, -1})};
        const NullResult r = score_null(P, F, {0}, E, 100, 4, reps, 7, all_ok);
        std::vector<char> keep{1, 0};
        std::vector<Fdb> Fr = F;
        int agree = 0, picks3 = 0;
        for (int k = 1; k <= reps; ++k) {
            draw(P, F, Fr, k, 7, keep);
            picks3 += Fr[1].prov == 3;
            agree += Fr[0].prov == 1;
        }
        std::cout << "null\ttwo_choices\t" << r.obs[0] << '\t' << r.d1[0] << '\t' << picks3 << '\t' << agree << '\n';
        require(r.obs[0] == 1 && r.d1[0] == picks3 && picks3 > 0 && picks3 < reps && agree == reps,
                "two-choice null fixture failed");
    }
    // A different-genotype neighbor (7, an E) is not a choice: the redraw keeps P0's child.
    {
        std::vector<Fdb> F{fdb(20, 0, 2, 1, 15, {1, -1, -1, -1}), fdb(95, 2, 6, 3, 90, {3, 7, -1, -1})};
        const NullResult r = score_null(P, F, {0}, E, 100, 4, reps, 7, all_ok);
        std::cout << "null\tgenotype_filter\t" << r.obs[0] << '\t' << r.d1[0] << '\n';
        require(r.obs[0] == 1 && r.d1[0] == reps, "genotype-filter null fixture failed");
    }
    // An observed unrelated provider can be redrawn to P0's child: the null can exceed the observation.
    {
        std::vector<Fdb> F{fdb(20, 0, 2, 1, 15, {1, -1, -1, -1}), fdb(95, 2, 6, 5, 90, {5, 3, -1, -1})};
        const NullResult r = score_null(P, F, {0}, E, 100, 4, reps, 7, all_ok);
        std::cout << "null\tnull_above\t" << r.obs[0] << '\t' << r.d1[0] << '\n';
        require(r.obs[0] == 0 && r.d1[0] > 0 && r.d1[0] < reps, "null-above fixture failed");
    }
}
} // namespace

int main(int argc, char** argv) {
    try {
        std::vector<std::string> args(argv + 1, argv + argc);
        if (args.size() == 1 && args[0] == "--fixtures") { fixtures(); null_fixtures(); return 0; }
        Settings s;
        int reps = 100;
        for (size_t i = 0; i < args.size(); ++i) {
            auto next = [&]() -> const std::string& {
                if (i + 1 >= args.size()) throw std::invalid_argument("missing value for " + args[i]);
                return args[++i];
            };
            const auto& a = args[i];
            if (a == "--seed") s.seed = std::stoi(next());
            else if (a == "--size") { s.width = std::stoi(next()); s.height = std::stoi(next()); }
            else if (a == "--grid") { s.step = std::stoi(next()); s.lo = std::stoi(next()); s.hi = std::stoi(next()); s.stop = std::stoi(next()); }
            else if (a == "--min-ticks") s.min_ticks = std::stol(next());
            else if (a == "--reverse") s.reverse = true;
            else if (a == "--reps") reps = std::stoi(next());
            else if (a == "--out") s.out = next();
            else throw std::invalid_argument("unknown argument " + a);
        }
        require(!s.out.empty(), "--out required");
        require(reps > 0, "--reps");
        require(s.lo % s.step == 0 && s.hi % s.step == 0 && s.stop % s.step == 0 && s.lo < s.hi && s.hi <= s.stop, "grid");
        Study study(s);
        study.run();
        run_null(study, reps);
        std::cout << study.hash_stop << '\n';
        return 0;
    } catch (const std::exception& e) {
        std::cerr << "error: " << e.what() << '\n';
        return 1;
    }
}
