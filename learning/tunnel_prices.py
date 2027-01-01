"""Learns the prices of the track minutes for the tunnel question, from days without any solved example (pip install numpy).

    python learning/tunnel_prices.py train 200 60              200 days, 60 rounds; about 2 minutes; writes learning/tunnel_prices.npz
    python grade.py solver learning/tunnel_prices.py metro-05-time-station --days 20 --seed 900001

A small neural network looks at the trains around a minute and says what this minute of the track should cost.

The dual side.   With these prices every branch takes its cheapest passage of all its trains, in its order. That sum minus the prices is a lower
                 bound, whatever the prices are (Lagrangian relaxation). Training only pushes this number up: no best plan is ever shown.
The primal side. The trains line up in the order of the minutes that they like at these prices, each as early as it can.

It writes the plan to ANSWER.csv and the prices to prices.csv next to it. The judge grades both.
"""
import csv
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
GAP, WAIT, AROUND, SCALE = 2, 90, 10, 100.0


class Day:
    def __init__(self, folder):
        rows = list(csv.DictReader(open(Path(folder) / "train.csv", newline="", encoding="utf-8")))
        names = sorted({r["branch"] for r in rows})
        rows = [r for b in names for r in rows if r["branch"] == b]
        self.trip = [r["trip_id"] for r in rows]
        self.ready = np.array([int(r["ready_minute"]) for r in rows])
        self.plan = np.array([int(r["planned_minute"]) for r in rows])
        self.riders = np.array([float(r["riders_on_board"]) for r in rows])
        self.line = [[i for i, r in enumerate(rows) if r["branch"] == b] for b in names]
        self.start = int(self.plan.min()) - 2
        self.size = int(self.ready.max()) + WAIT + 4 - self.start

    def passage(self, order):
        """order of the branches, such as 0 1 1 0 -> value, minutes"""
        turn, last, value, at = [iter(x) for x in self.line], -99, 0.0, {}
        for b in order:
            i = next(turn[b])
            last = max(int(self.ready[i]), last + GAP)
            value += self.riders[i] * (last - self.plan[i])
            at[i] = last
        return value, at

    def first_come(self):
        k, order = [0] * len(self.line), []
        while any(k[b] < len(x) for b, x in enumerate(self.line)):
            b = min((b for b, x in enumerate(self.line) if k[b] < len(x)), key=lambda b: self.ready[self.line[b][k[b]]])
            order.append(b)
            k[b] += 1
        return order

    def dual(self, price):
        """prices of the minutes, 0 or more -> lower bound, its slope, the minute that every train likes"""
        total, slope, like = -price.sum(), -np.ones(self.size), np.zeros(len(self.trip), int)
        pay = np.convolve(price, np.ones(GAP))[:self.size]              # minute t pays the prices of t - gap + 1 ... t
        minutes = np.arange(self.size) + self.start
        for line in self.line:
            best, choice = np.zeros(self.size), []                      # best[t]: cheapest passage so far, the last train by minute t
            for n, i in enumerate(line):
                cost = self.riders[i] * (minutes - self.plan[i]) + pay
                if n:
                    cost[GAP:] += best[:-GAP]
                    cost[:GAP] = np.inf
                cost[minutes < self.ready[i]] = np.inf
                best = np.minimum.accumulate(cost)
                choice.append(np.maximum.accumulate(np.where((cost <= best) & np.isfinite(cost), np.arange(self.size), 0)))
            total += best[-1]
            t = self.size - 1
            for i, c in zip(reversed(line), reversed(choice)):
                t = c[t]
                like[i] = t + self.start
                slope[max(0, t - GAP + 1):t + 1] += 1
                t -= GAP
        return total, slope, like

    def see(self):
        """what the network sees of each minute: trains and riders that become ready, and the queue under first come, first served, 10 minutes around"""
        f = np.zeros((4, self.size))
        np.add.at(f[0], self.ready - self.start, 1)
        np.add.at(f[1], self.ready - self.start, self.riders / 300)
        for i, t in self.passage(self.first_come())[1].items():
            f[2, self.ready[i] - self.start:t - self.start] += 1
            f[3, self.ready[i] - self.start:t - self.start] += self.riders[i] / 300
        wide = np.pad(f, ((0, 0), (AROUND, AROUND)))
        return np.concatenate([wide[:, AROUND + s:AROUND + s + self.size] for s in range(-AROUND, AROUND + 1)]).T


class Network:
    """two hidden layers of 64; the same network for every minute"""

    def __init__(self, inputs=None, file=None):
        if file:
            z = np.load(file)
            self.w, self.b, self.mean, self.width = [z[f"w{k}"] for k in range(3)], [z[f"b{k}"] for k in range(3)], z["mean"], z["width"]
            return
        dice, sizes = np.random.default_rng(0), [inputs, 64, 64, 1]
        self.w = [dice.normal(0, 1 / np.sqrt(a), (a, b)) for a, b in zip(sizes, sizes[1:])]
        self.b = [np.zeros(b) for b in sizes[1:]]
        self.b[-1][:] = -1
        self.moment = [[np.zeros_like(p), np.zeros_like(p)] for p in self.w + self.b]
        self.steps = 0

    def price(self, x):
        self.layers = [(x - self.mean) / self.width]
        for w, b in zip(self.w[:-1], self.b[:-1]):
            self.layers.append(np.maximum(0, self.layers[-1] @ w + b))
        self.out = (self.layers[-1] @ self.w[-1] + self.b[-1])[:, 0]
        return SCALE * np.logaddexp(0, self.out)

    def learn(self, slope, rate):
        """one step up the slope of the lower bound (Adam)"""
        d, up_w, up_b = (slope * SCALE / (1 + np.exp(-self.out)))[:, None], [], []
        for k in (2, 1, 0):
            up_w.insert(0, self.layers[k].T @ d)
            up_b.insert(0, d.sum(0))
            d = (d @ self.w[k].T) * (self.layers[k] > 0)
        self.steps += 1
        for p, g, m in zip(self.w + self.b, up_w + up_b, self.moment):
            m[0] = .9 * m[0] + .1 * g
            m[1] = .999 * m[1] + .001 * g * g
            p += rate * (m[0] / (1 - .9 ** self.steps)) / (np.sqrt(m[1] / (1 - .999 ** self.steps)) + 1e-8)

    def save(self, file):
        np.savez_compressed(file, **{f"w{k}": w.astype(np.float32) for k, w in enumerate(self.w)}, **{f"b{k}": b.astype(np.float32) for k, b in enumerate(self.b)}, mean=self.mean, width=self.width)


def train(count, rounds):
    sys.path.insert(0, str(HERE.parent / "judge"))
    import core
    import days
    test, clock = core.Test(HERE.parent / "tests" / "metro-05-time-station"), time.time()
    with tempfile.TemporaryDirectory() as d:
        all_days = []
        for seed in range(1, count + 1):                                # the open seeds
            days.new_day(test, seed, Path(d) / str(seed))
            all_days.append(Day(Path(d) / str(seed)))
    seen = [x.see() for x in all_days]
    net = Network(seen[0].shape[1])
    net.mean, net.width = np.mean([s.mean(0) for s in seen], 0), np.mean([s.std(0) for s in seen], 0) + 1e-6
    dice = np.random.default_rng(1)
    for r in range(rounds):
        bounds = []
        for k in dice.permutation(count):
            low, slope, _ = all_days[k].dual(net.price(seen[k]))
            net.learn(slope, 2e-3 * (1 - r / rounds) + 1e-5)
            bounds.append(low)
        if r % 10 == 9:
            print(f"round {r + 1}: mean lower bound {np.mean(bounds):,.0f}, {time.time() - clock:.0f} s", flush=True)
    net.save(HERE / "tunnel_prices.npz")


def answer(folder, out):
    day, net = Day(folder), Network(file=HERE / "tunnel_prices.npz")
    price = np.round(net.price(day.see()), 4)
    _, _, like = day.dual(price)
    order = [b for _, _, b in sorted((like[i], day.ready[i], b) for b, x in enumerate(day.line) for i in x)]
    value, at = min((day.passage(o) for o in (order, day.first_come())), key=lambda v: v[0])                   # the better of the two orders
    with open(out, "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows([("trip_id", "minute"), *((day.trip[i], t) for i, t in at.items())])
    with open(Path(out).parent / "prices.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows([("minute", "price"), *((day.start + k, f"{p:.4f}") for k, p in enumerate(price) if p > 0 and day.start + k >= 0)])


if __name__ == "__main__":
    if sys.argv[1] == "train":
        train(int(sys.argv[2]), int(sys.argv[3]))
    else:
        answer(sys.argv[1], sys.argv[2])
