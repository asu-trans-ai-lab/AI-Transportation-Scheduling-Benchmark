// A traffic light: a floor under every plan that is made stronger by prices, and a walk that uses it.
//
//     g++ -O3 -march=native -fopenmp -o light_prices solvers/light_prices.cpp
//     light_prices FILE QMAX LAST KEEP ROUNDS SECONDS KNOWN TEAM TEAM ...      started by solvers/light_prices.py
//
// The lane groups are split into small teams. For a team alone the best light plan is found exactly, by a walk through phase, time and its queues.
// The teams want different plans. So every team pays a price, or gets one, for each step in which a phase is green. The prices of all teams add up
// to zero for every step and phase: for one common plan nothing changes, and the sum over the teams stays a lower bound for it, whatever the prices
// are. They are raised where a team has green alone and lowered where the others do (Lagrangian relaxation, subgradient steps).
// The same sum, from any node on, then tells the walk of phase_time_walk.cpp which plans cannot be better than the best one known.
// All costs are whole numbers, 1/64 of a step of waiting, so no rounding can make the bound false.
// QMAX: longer queues count as QMAX in the floor while the prices are looked for, and as LAST in the final floor, which the walk uses. KEEP 0: the walk covers every plan. KEEP n: the best n plans of a node stay.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>
#include <omp.h>
using namespace std;

const int BIG = 500000000, UNIT = 64;
typedef array<short, 14> Queues;
int P, T, M, QMAX;                                                      // phases, steps, lane groups
int pause_[16][16], shortest[16][16], lanes_[14];
bool green[14][16];
vector<vector<int>> come;                                               // cars that come, by group and step
vector<vector<int>> after, waits;                                       // queue after a move and waiting on the way, by group; see at()
inline size_t at(int t, int p, int r, int q) { return ((size_t)(t * P + p) * P + r) * (QMAX + 1) + q; }
double now() { return chrono::duration<double>(chrono::steady_clock::now().time_since_epoch()).count(); }

struct Team {
    vector<int> group, most, step;                                      // its lane groups, their longest queue here, step in the number of a state
    int states = 1;
    vector<int> price, V;                                               // price[t * P + p]; V[(t * P + p) * states + s] = least cost from there on
    vector<char> on;                                                    // on[t * P + p]: its own best plan has green there
    long floor = 0;

    void sizes() { most.clear(); step.clear(); states = 1; for (int m : group) { int all = 0; for (int y : come[m]) all += y; most.push_back(min(QMAX, all)); step.push_back(states); states *= most.back() + 1; } }

    int state(const short* q) const { int s = 0; for (size_t j = 0; j < group.size(); j++) s += min((int)q[group[j]], most[j]) * step[j]; return s; }

    void solve() {
        V.assign((size_t)(T * P) * states, BIG);
        vector<int> sum((T + 1) * P, 0);                                // prices added up over time
        for (int t = 0; t < T; t++) for (int p = 0; p < P; p++) sum[(t + 1) * P + p] = sum[t * P + p] + price[t * P + p];
        const int K = group.size();
        for (int t = T - 1; t >= 0; t--) {
            for (int p = 0; p < P; p++) {
                int* mine = &V[(size_t)(t * P + p) * states];
                for (int r = 0; r < P; r++) {
                    const int begin = r == p ? t : t + pause_[p][r], end = r == p ? t + 1 : begin + shortest[p][r];
                    const int pay = sum[min(end, T) * P + r] - sum[min(begin, T) * P + r];
                    const int *y[4], *c[4];
                    for (int j = 0; j < K; j++) y[j] = &after[group[j]][at(t, p, r, 0)], c[j] = &waits[group[j]][at(t, p, r, 0)];
                    const int inner = most[0] + 1, outer = states / inner;
                    vector<int> to(inner), cost(inner);
                    for (int q = 0; q < inner; q++) to[q] = min(y[0][q], most[0]), cost[q] = c[0][q] * UNIT;
                    const int* next = end < T ? &V[(size_t)(end * P + r) * states] : nullptr;
                    for (int o = 0; o < outer; o++) {
                        int base = 0, add = pay; bool left = false;
                        for (int j = 1, z = o; j < K; j++) { int q = z % (most[j] + 1); z /= most[j] + 1; left |= y[j][q] > 0; base += min(y[j][q], most[j]) * step[j]; add += c[j][q] * UNIT; }
                        int* m = mine + (size_t)o * inner;
                        if (next) { const int* x = next + base; for (int q = 0; q < inner; q++) m[q] = min(m[q], x[to[q]] + cost[q] + add); }
                        else if (!left) for (int q = 0; q < inner; q++) if (y[0][q] == 0) m[q] = min(m[q], cost[q] + add);
                    }
                }
                for (int s = 0; s < states; s++) mine[s] = min(mine[s], BIG);
            }
        }
        // the best first phase, then the best plan step by step
        floor = BIG; int p = 0, t = 0; Queues q{}; 
        for (int f = 0; f < P; f++) {
            Queues x{}; int c = 0;
            for (int u = 0; u < shortest[f][f]; u++) { c += price[u * P + f]; for (int m : group) { int z = x[m] + come[m][u]; if (green[m][f]) z -= min(z, lanes_[m]); x[m] = z; c += z * UNIT; } }
            long v = c + V[(size_t)(shortest[f][f] * P + f) * states + state(&x[0])];
            if (v < floor) floor = v, p = f, q = x;
        }
        on.assign(T * P, 0);
        for (t = 0; t < shortest[p][p]; t++) on[t * P + p] = 1;
        while (t < T) {
            int best = BIG + 1, to = p; 
            for (int r = 0; r < P; r++) {
                const int begin = r == p ? t : t + pause_[p][r], end = r == p ? t + 1 : begin + shortest[p][r];
                int c = sum[min(end, T) * P + r] - sum[min(begin, T) * P + r]; Queues z = q; bool left = false;
                for (size_t j = 0; j < group.size(); j++) { size_t k = at(t, p, r, min((int)q[group[j]], most[j])); c += waits[group[j]][k] * UNIT; z[group[j]] = after[group[j]][k]; left |= z[group[j]] > 0; }
                c = end < T ? c + V[(size_t)(end * P + r) * states + state(&z[0])] : left ? BIG : c;
                if (c < best) best = c, to = r;
            }
            const int begin = to == p ? t : t + pause_[p][to], end = to == p ? t + 1 : begin + shortest[p][to];
            for (size_t j = 0; j < group.size(); j++) q[group[j]] = after[group[j]][at(t, p, to, min((int)q[group[j]], most[j]))];
            for (int u = begin; u < min(end, T); u++) on[u * P + to] = 1;
            p = to; t = end;
        }
    }
};

struct Label { int c; Queues q; int from; short p, t; };

int main(int n, char** v) {
    ifstream in(v[1]); QMAX = atoi(v[2]);
    const int LAST = atoi(v[3]); const size_t KEEP = atoll(v[4]); const int ROUNDS = atoi(v[5]); const double SECONDS = atof(v[6]); int known = atoi(v[7]);
    in >> P >> T >> M;
    for (int i = 0; i < P; i++) for (int j = 0; j < P; j++) in >> pause_[i][j];
    for (int i = 0; i < P; i++) for (int j = 0; j < P; j++) in >> shortest[i][j];
    come.assign(M, vector<int>(T));
    for (int m = 0; m < M; m++) { in >> lanes_[m]; for (int p = 0; p < P; p++) { int x; in >> x; green[m][p] = x; } for (int& x : come[m]) in >> x; }
    const double start = now();
    auto tables = [&]() {
    after.assign(M, {}); waits.assign(M, {});
    #pragma omp parallel for
    for (int m = 0; m < M; m++) {
        after[m].resize(at(T, 0, 0, 0)); waits[m].resize(at(T, 0, 0, 0));
        for (int t = 0; t < T; t++) for (int p = 0; p < P; p++) for (int r = 0; r < P; r++) for (int q0 = 0; q0 <= QMAX; q0++) {
            int q = q0, c = 0;
            auto one = [&](int u, bool go) { if (u >= T) return; q += come[m][u]; if (go) q -= min(q, lanes_[m]); c += q; };
            if (p == r) one(t, green[m][p]);
            else { for (int u = t; u < t + pause_[p][r]; u++) one(u, green[m][p] && green[m][r]); for (int u = t + pause_[p][r]; u < t + pause_[p][r] + shortest[p][r]; u++) one(u, green[m][r]); }
            after[m][at(t, p, r, q0)] = q; waits[m][at(t, p, r, q0)] = c;
        }
    }
    };
    tables();
    vector<Team> teams;
    for (int i = 8; i < n; i++) {
        Team g; stringstream s(v[i]); string x;
        while (getline(s, x, ',')) g.group.push_back(stoi(x));
        g.sizes();
        g.price.assign(T * P, 0); teams.push_back(g);
    }
    const int K = teams.size(); long best_floor = -1; vector<vector<int>> best_price(K);
    vector<vector<double>> price(K, vector<double>(T * P, 0)), way = price;
    double theta = 1.2; int still = 0;
    for (int round = 0; round <= ROUNDS; round++) {
        long floor = 0;
        #pragma omp parallel for schedule(dynamic) reduction(+ : floor)
        for (int k = 0; k < K; k++) { teams[k].solve(); floor += teams[k].floor; }
        if (floor > best_floor) { if (floor > best_floor + UNIT * 4) still = 0; best_floor = floor; for (int k = 0; k < K; k++) best_price[k] = teams[k].price; } else still++;
        if (round % 10 == 0 || round == ROUNDS) fprintf(stderr, "round %d: %.1f, best %.1f car steps, %.0f s\n", round, (double)floor / UNIT, (double)best_floor / UNIT, now() - start);
        if (still >= 6) theta *= .6, still = 0;
        if (round == ROUNDS || K < 2 || theta < .01 || now() - start > SECONDS || best_floor > (long)(known - 1) * UNIT) break;
        double norm = 0;
        for (int i = 0; i < T * P; i++) { double mean = 0; for (auto& g : teams) mean += g.on[i]; mean /= K; for (int k = 0; k < K; k++) way[k][i] = teams[k].on[i] - mean + .6 * way[k][i], norm += way[k][i] * way[k][i]; }
        if (norm < 1e-9) break;
        const double step = theta * max(1., (double)known * UNIT - floor) / norm;
        for (int i = 0; i < T * P; i++) { int sum = 0; for (int k = 0; k < K; k++) { price[k][i] += step * way[k][i]; teams[k].price[i] = k + 1 < K ? (int)lround(price[k][i]) : -sum; sum += teams[k].price[i]; } }
    }
    if (LAST != QMAX) { QMAX = LAST; tables(); }
    long last_floor = 0;
    #pragma omp parallel for schedule(dynamic) reduction(+ : last_floor)
    for (int k = 0; k < K; k++) { teams[k].sizes(); teams[k].price = best_price[k]; teams[k].solve(); last_floor += teams[k].floor; }
    fprintf(stderr, "queues up to %d: %.1f\n", LAST, (double)last_floor / UNIT);
    best_floor = max(best_floor, last_floor);
    const long lower = (best_floor + UNIT - 1) / UNIT;
    printf("floor %ld\n", lower); fflush(stdout);
    fprintf(stderr, "lower bound %ld car steps, %.0f s\n", lower, now() - start);
    if (getenv("ROOT")) return 0;

    vector<vector<vector<int>>> node(T + 1, vector<vector<int>>(P)); vector<Label> L; L.reserve(1 << 20);
    long made = 0, kept = 0; int best = known + 1, last = -1; bool whole = true; 
    auto run = [&](Label& x, int a, int b, int p, int r) { for (int t = a; t < min(b, T); t++) for (int m = 0; m < M; m++) { int q = x.q[m] + come[m][t]; if (green[m][p] && (r < 0 || green[m][r])) q -= min(q, lanes_[m]); x.q[m] = q; x.c += q; } };
    auto total = [&](const Label& x, int t, int p) { long z = UNIT - 1; for (auto& g : teams) z += g.V[(size_t)(t * P + p) * g.states + g.state(&x.q[0])]; return x.c + (int)min((long)BIG, z >= 0 ? z / UNIT : 0); };
    auto put = [&](Label x, int t, int p) {
        made++; x.p = p; x.t = min(t, T);
        if (t >= T) { for (int m = 0; m < M; m++) if (x.q[m]) return; if (x.c < best) { best = x.c; L.push_back(x); last = L.size() - 1; } return; }
        if (total(x, t, p) < best) { node[t][p].push_back(L.size()); L.push_back(x); }
    };
    for (int p = 0; p < P; p++) { Label x; x.c = 0; x.q.fill(0); x.from = -1; run(x, 0, shortest[p][p], p, -1); put(x, shortest[p][p], p); }
    for (int t = 0; t < T; t++) for (int p = 0; p < P; p++) {
        auto& w = node[t][p]; if (w.empty()) continue;
        vector<pair<int, int>> order; for (int i : w) { int z = total(L[i], t, p); if (z < best) order.push_back({z, i}); }
        if (KEEP && order.size() > KEEP * 40) { nth_element(order.begin(), order.begin() + KEEP * 40, order.end()); order.resize(KEEP * 40); whole = false; }
        sort(order.begin(), order.end(), [&](auto& a, auto& b) { return L[a.second].c != L[b.second].c ? L[a.second].c < L[b.second].c : L[a.second].q < L[b.second].q; });
        vector<pair<int, int>> k;
        for (auto& [z, i] : order) { bool worse = false; for (auto& [y, j] : k) { bool le = true; for (int m = 0; m < M && le; m++) le = L[j].q[m] <= L[i].q[m]; if (le) { worse = true; break; } } if (!worse) k.push_back({z, i}); }
        if (KEEP && k.size() > KEEP) { nth_element(k.begin(), k.begin() + KEEP, k.end()); k.resize(KEEP); whole = false; }
        kept += k.size();
        for (auto& [z, i] : k) {
            Label x = L[i]; x.from = i; run(x, t, t + 1, p, -1); put(x, t + 1, p);
            for (int r = 0; r < P; r++) if (r != p) { Label y = L[i]; y.from = i; int c = pause_[p][r], g = shortest[p][r]; run(y, t, t + c, p, r); run(y, t + c, t + c + g, r, -1); put(y, t + c + g, r); }
        }
        w.clear(); w.shrink_to_fit();
        if (L.size() > 150000000) { fprintf(stderr, "memory\n"); return 1; }
    }
    fprintf(stderr, "plans made %ld, kept %ld, %.0f s\n", made, kept, now() - start);
    printf("value %d %s\n", last < 0 ? -1 : best, whole ? "every plan covered" : "not every plan covered");
    if (last < 0) return 0;
    vector<array<int, 2>> w; for (int i = last; i >= 0; i = L[i].from) w.push_back({L[i].p, L[i].t}); reverse(w.begin(), w.end());
    int s = 0; for (size_t i = 1; i < w.size(); i++) if (w[i][0] != w[i - 1][0]) { printf("%d %d %d\n", w[i - 1][0], s, w[i - 1][1]); s = w[i - 1][1] + pause_[w[i - 1][0]][w[i][0]]; }
    printf("%d %d %d\n", w.back()[0], s, T);
}
