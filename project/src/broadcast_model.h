#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>

namespace tabletennis::broadcast {
struct Scalar {
  int type = -1;
  int value = -1;
  // The existing frontend code writes an integer payload with type tag 3.
  bool integer() const { return type == 3; }
};
struct Sample {
  Scalar p1, p2, match_scores, games_per_match, server, mode, game_point, match_point;
  bool valid() const {
    return p1.integer() && p2.integer() && p1.value >= 0 && p1.value <= 999 &&
           p2.value >= 0 && p2.value <= 999;
  }
};
struct Layout {
  float x, y, scale;
};
// Keep the design inside the same centered 16:9 safe region as the legacy UI.
// Uniform scaling and margins, independent of the render resolution.
inline Layout ScoreLayout(float width, float height) {
  if (!(width > 0 && height > 0) || !std::isfinite(width) || !std::isfinite(height))
    return {0,0,0};
  const float w = std::min(width,height*16.f/9.f), h = w*9.f/16.f;
  const float s = h/720.f;
  return {(width-w)*0.5f + 24*s, (height+h)*0.5f - 24*s - 124*s, s};
}
inline bool Fresh(int64_t now, int64_t stamp, int64_t limit = 400) {
  return stamp > 0 && now >= stamp && now-stamp <= limit;
}
}
