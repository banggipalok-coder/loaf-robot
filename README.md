# 1 Robot, 2 Arms, 1 Loaf Leaning 12 Degrees

[![make.fun bounty](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![make.fun rank](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/banggipalok-coder/loaf-robot/rank.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![make.fun reward](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/banggipalok-coder/loaf-robot/reward.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)

An entry for the make.fun bounty
[Loaf Achieved: A Flour-Dusted Robot's First Sourdough](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7).

One picture (1024x1024 PNG): a tiny, earnest kitchen robot that has clearly
lost a fight with a bag of flour — face and apron dusted white, one glowing
amber eye squinting with pride — hoisting with both arms a hilariously
lopsided sourdough loaf. The loaf's right side has slumped, and the whole
board leans 12 degrees as if the loaf might slide off. A tipped flour bag
spills at the robot's feet in a warm, uncluttered kitchen.

`entry.png` was rendered by `draw.py` (Pillow, 4x supersampling, fixed seed);
`main.py` is the stdlib-only validator/copier used at grading time.

## Run

```bash
python3 main.py
```

`main.py` validates the committed `entry.png` (PNG signature, IHDR dimensions
at most 1024x1024, size at most 1 MiB) and copies it byte-for-byte to
`$MAKEFUN_OUTPUT_DIR`, else `/output` if present, else `./output`, verifying
the SHA-256 of the copy. It prints `RESULT: PASS` and exits 0 on success.
