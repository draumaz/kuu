#include "TrialState.h"

#include <cassert>
#include <iostream>

using namespace kuu::trial;

int main() {
    constexpr Target base{Image::Base, 2026123002};
    constexpr Target first{Image::First, 2026123003};
    constexpr Target second{Image::Second, 2026123004};
    State initial{base, std::nullopt};
    auto once = *Arm(initial, first);
    assert(!Arm(once, second));
    assert(!Arm(initial, {Image::Base, first.build}));
    assert(!Arm(initial, {Image::First, base.build}));
    assert(!Arm(initial, {Image::Second, base.build - 1}));
    assert(!Arm(initial, {static_cast<Image>(99), first.build}));
    auto reject = [](const State&) { return false; };
    assert(Select(once, base, true, true, reject) == base);
    assert(!ReportHealthy(once, first, 2, 2));
    // Lose the process before health, or after a healthy result but before committing it.
    // Exercise each combination of three boot outcomes on two successive releases.
    for (State start : {initial, State{first, std::nullopt}}) {
        Target candidate = start.confirmed == base ? first : second;
        for (unsigned outcomes = 0; outcomes < 8; ++outcomes) {
            State disk = *Arm(start, candidate);
            uint64_t version = 1;
            auto commit = [&](const State& next) {
                assert(Valid(next));
                disk = next;
                ++version;
                return true;
            };
            for (unsigned boot = 0; boot < kAttempts && disk.pending; ++boot) {
                assert(Select(disk, base, true, true, commit) == candidate);
                assert(disk.confirmed == start.confirmed);
                assert(!ReportHealthy(disk, candidate, version, version - 1));
                assert(!ReportHealthy(disk, start.confirmed, version, version));
                if (outcomes & (1U << boot)) {
                    auto healthy = ReportHealthy(disk, candidate, version, version);
                    assert(healthy);
                    commit(*healthy);
                    assert(!ReportHealthy(disk, candidate, version, version));
                }
            }
            bool consecutive = (outcomes & 3) == 3 || (outcomes & 6) == 6;
            Target expected = consecutive ? candidate : start.confirmed;
            assert(Select(disk, base, true, true, commit) == expected);
            assert(!disk.pending && disk.confirmed == expected);
            assert(Select(disk, base, true, true, reject) == expected);
        }
    }
    auto two = *Arm(State{first, std::nullopt}, second);
    assert(Select(two, base, true, false, reject) == first);
    assert(Select(two, base, false, true, reject) == base);
    assert(Select(two, base, true, true, reject) == first);
    two.pending->attempts = 99;
    assert(Select(two, base, true, true, reject) == base);
    std::cout << "Trial and rollback decisions passed for two upgrades and 16 boot histories\n";
}
