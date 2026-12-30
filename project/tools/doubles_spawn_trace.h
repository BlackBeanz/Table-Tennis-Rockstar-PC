#pragma once
// Host-only trace. No guest memory reads/writes, no actor calls, no guest state changes.
#include <atomic>
#include <cstdint>
#include <cstdio>
#include <chrono>
#include <mutex>

namespace pong_doubles_lab {
inline std::mutex file_mutex;
inline const auto epoch = std::chrono::steady_clock::now();
inline std::atomic<unsigned> match_epoch{0};
inline std::atomic<bool> match_seen{false};
inline std::FILE* trace_file() noexcept {
    static std::FILE* const file = []() noexcept {
        auto* f = std::fopen("Pong-DoublesSpawn-Trace.tsv", "w");
        if (f) {
            std::fputs("elapsed_ms\tmatch_epoch\tfunction\tcall_count\tr3\tr4\tr5\tr6\n", f);
            std::fflush(f);
        }
        return f;
    }();
    return file;
}

template<std::uint32_t Address>
inline void record(std::uint32_t r3, std::uint32_t r4, std::uint32_t r5, std::uint32_t r6) noexcept {
    static std::atomic<unsigned> calls{0};
    static std::atomic<unsigned> observed_epoch{~0u};
    static std::atomic<unsigned> epoch_samples{0};
    static std::atomic<std::uint32_t> last_r3{0};
    const unsigned count = calls.fetch_add(1, std::memory_order_relaxed) + 1;
    // These two observations are breadcrumbs, not definitive game state.
    if constexpr (Address == 0x82160698u) {
        if (!match_seen.exchange(true)) match_epoch.fetch_add(1);
    } else if constexpr (Address == 0x822FBD50u) {
        match_seen.store(false);
    }
    const unsigned phase = match_epoch.load(std::memory_order_relaxed);
    if (observed_epoch.exchange(phase) != phase) epoch_samples.store(0);
    const auto previous = last_r3.exchange(r3, std::memory_order_relaxed);
    // Log early calls, sparse count milestones and a bounded number of changed arguments.
    bool log = count <= 12 || (count <= 8192 && (count & (count - 1)) == 0);
    if ((previous != r3 || !epoch_samples.load()) && epoch_samples.fetch_add(1) < 20 && phase <= 12) log = true;
    if (!log) return;
    const auto ms = std::chrono::duration_cast<std::chrono::milliseconds>(
        std::chrono::steady_clock::now() - epoch).count();
    std::lock_guard<std::mutex> lock(file_mutex);
    if (auto* f = trace_file()) {
        std::fprintf(f, "%lld\t%u\t0x%08X\t%u\t0x%08X\t0x%08X\t0x%08X\t0x%08X\n",
                     static_cast<long long>(ms), phase, static_cast<unsigned>(Address), count,
                     static_cast<unsigned>(r3), static_cast<unsigned>(r4),
                     static_cast<unsigned>(r5), static_cast<unsigned>(r6));
        std::fflush(f);
    }
}
} // namespace pong_doubles_lab
