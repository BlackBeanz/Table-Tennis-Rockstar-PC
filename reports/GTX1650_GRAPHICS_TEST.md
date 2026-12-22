# GTX 1650 graphics experiment

Reference: Ryzen 5 5600X, GTX 1650, 16 GB RAM, 3440x1440 display. User-confirmed baseline: 1920x1080 at 60 FPS.

Build in a separate checkout with your own verified ISO using the upstream setup procedure. Disable automatic upstream updates in the experimental launcher. Never replace the working installation until validated.

## Test matrix

Keep the same arena, players, camera and 60 FPS target. Warm up for 30 seconds, then record 120 seconds of active play. Enable frame logging and use F10. Copy dist/frametimes.csv after each run (it is overwritten on startup).

| Run | Output | Scale | AA | Post |
|---|---|---|---|---|
| A | 1920x1080 | 1x | FXAA | FSR |
| B | 3440x1440 | 1x | FXAA | FSR |
| C | 3440x1440 | 1x | Off | FSR |
| D | 3440x1440 | 1x | FXAA | Bilinear |
| E | 2560x1080 | 1x | FXAA | FSR |
| F | 3440x1440 | 2x | FXAA | FSR |

Record average, p99 and worst frame interval, GPU utilization and visual artifacts. Target 16.67 ms average and stable gameplay speed. Stop if rendering artifacts or gameplay slowdowns occur. Compare with Auto for original behavior only if desired.

The launcher-only controls require a restart. Fractional scales, dynamic resolution and individual game effects are not implemented. No Windows compilation or hardware test has been performed by the author of this experiment.
