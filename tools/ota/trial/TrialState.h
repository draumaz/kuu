// Host-tested decision logic for an eventual first-stage file-backed system trial.
// No device, storage, boot-control or property access. These are NOT bootloader slots.
#pragma once

#include <cstdint>
#include <optional>

namespace kuu::trial {

enum class Image : uint8_t { Base, First, Second };

struct Target {
    Image image;
    uint64_t build;
    bool operator==(const Target&) const = default;
};

struct Pending {
    Target target;
    unsigned attempts = 0;
    unsigned healthy = 0;
    bool awaitingHealth = false;
    bool operator==(const Pending&) const = default;
};

struct State {
    Target confirmed;
    std::optional<Pending> pending;
    bool operator==(const State&) const = default;
};

// Only signature-verified, read-back checked targets with matching boot are candidates.
// The persistent generation must be monotonically increasing across all state changes.
constexpr unsigned kAttempts = 3;
constexpr unsigned kHealthyBoots = 2;

inline bool Valid(Target t) {
    return (t.image == Image::Base || t.image == Image::First || t.image == Image::Second) &&
           t.build >= 2026123001ULL && t.build <= 9999999999ULL;
}

inline bool Valid(const State& state) {
    if (!Valid(state.confirmed)) return false;
    if (!state.pending) return true;
    const Pending& p = *state.pending;
    return Valid(p.target) && p.target.image != Image::Base &&
           p.target.image != state.confirmed.image && p.target.build > state.confirmed.build &&
           p.attempts <= kAttempts && p.healthy < kHealthyBoots &&
           p.healthy + static_cast<unsigned>(p.awaitingHealth) <= p.attempts;
}

inline std::optional<State> Arm(const State& state, Target candidate) {
    if (state.pending) return std::nullopt;
    State next{state.confirmed, Pending{candidate}};
    if (!Valid(next)) return std::nullopt;
    return next;
}

// Called once per actual boot by the verified base. Persist the attempt BEFORE switch-root.
// A failed metadata write can never authorize a trial. The caller must independently
// validate each selected image and fall back to the physical base on mapping failure.
template <typename Persist>
Target Select(const State& state, Target base, bool confirmedValid, bool trialValid,
              Persist persist) {
    if (!Valid(state) || !confirmedValid) return base;
    if (!state.pending) return state.confirmed;
    State next = state;
    Pending& p = *next.pending;
    if (!trialValid || p.attempts >= kAttempts) {
        next.pending.reset();
        persist(next);
        return state.confirmed;
    }
    if (p.awaitingHealth) p.healthy = 0;  // Previous attempt never reached health.
    ++p.attempts;
    p.awaitingHealth = true;
    return persist(next) ? p.target : state.confirmed;
}

// Only the health monitor may acknowledge the current boot generation. Persist by
// compare-and-swap. Stale callbacks, duplicate reports and wrong images cannot promote.
inline std::optional<State> ReportHealthy(const State& state, Target running,
                                          uint64_t generation, uint64_t reportedGeneration) {
    if (!Valid(state) || !state.pending || !state.pending->awaitingHealth ||
        running != state.pending->target || generation == 0 || generation != reportedGeneration)
        return std::nullopt;
    State next = state;
    next.pending->awaitingHealth = false;
    if (++next.pending->healthy == kHealthyBoots) {
        next.confirmed = running;
        next.pending.reset();
    }
    return next;
}
}  // namespace kuu::trial
