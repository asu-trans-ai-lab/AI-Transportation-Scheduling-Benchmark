# Methods that learn

A method that learns needs many days, not one. `metro-05-time-station` makes them: the timetable is the real one, and the delays are drawn anew for each day.

```
python grade.py solver learning/tunnel_prices.py metro-05-time-station --days 50 --seed 900001
```

- **Seeds below 900,000** are open: train on them as you like.
- **Seeds from 900,000 on** are for comparison. Say which you used.
- **No solved example is needed.** A method that writes its plan and its prices is graded on both sides, so the gap between them is proven on every day, also on a day that nobody has solved.

## The example: `tunnel_prices.py`

A small neural network (numpy only) reads one day and says what each minute of the shared track should cost. From these prices follow both sides: a lower bound, and an order of the trains. It learned from 200 days (seeds 1 to 200) in 2 minutes.

On 50 other days (seeds 900,001 to 900,050), one thread, 100% = the best value of the day by an exact dynamic program:

| Method | Plan above the best | Bound below the best | Time a day |
| --- | --- | --- | --- |
| the rule of practice: first come, first served ([`first_come.py`](../solvers/first_come.py)), all prices 0 | 0.72% | 8.02% | 0 ms |
| classic price search (subgradient), 100 steps | 0.25% | 1.06% | 534 ms |
| classic price search, 400 steps | 0.11% | 0.18% | 2,099 ms |
| the network | 0.17% | 0.14% | 2 ms |
| the network, then 20 steps | 0.06% | 0.05% | 99 ms |

The plan of the price methods is the better one of two: their own order, and first come, first served.

**Read the plan against the rule of practice, not against zero.** The rule is 0.72% above the best and the network 0.17%: it closes about three quarters of what the rule leaves open.

When the delays differ from those it learned from (60% of the trains late by up to 20 minutes), its bound falls to 1.49% below the best, and its plan (0.43% above) is hardly better than the rule (0.46%).

**Read this with care.** At this size an exact dynamic program in C++ also needs about 2 ms, so nobody needs the network here. The example shows how such a method is trained, handed in and measured. A whole line with several shared tracks is where it could matter.
