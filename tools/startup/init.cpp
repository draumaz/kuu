// Use the real action guard with fake properties, services and filesystem results.
#include <fcntl.h>
#include <sys/stat.h>
#include <unistd.h>

#include <cassert>
#include <cerrno>
#include <iostream>
#include <map>
#include <string>
#include <utility>
#include <vector>

using namespace std;
using EventTrigger = string;
using PropertyChange = pair<string, string>;
using Props = map<string, string>;
static Props props;
static int stat_error, dir_error, calls;

struct Service {
    string origin = "/vendor/etc/init/hw/init.qcom.rc";
    string label = "u:r:qti-testscripts:s0";
    vector<string> cmd = {"/system/bin/sh", "/product/etc/init.qcom.testscripts.sh"};
    string filename() const { return origin; }
    string seclabel() const { return label; }
    vector<string> args() const { return cmd; }
} named;

struct ServiceList {
    bool valid = true;
    static ServiceList& GetInstance() {
        static ServiceList s;
        return s;
    }
    Service* FindService(const string& s) {
        assert(s == "qti-testscripts");
        return valid ? &named : nullptr;
    }
};

namespace android::base {
struct unique_fd {
    int fd;
    explicit unique_fd(int n) : fd(n) {}
    int get() { return fd; }
};
string GetProperty(string key, string d) {
    return props.count(key) ? props.at(key) : d;
}
}  // namespace android::base

static int test_dir(const char* dir, int flags) {
    ++calls;
    assert(flags == (O_DIRECTORY | O_PATH | O_CLOEXEC));
    if (dir_error) {
        errno = dir_error;
        return -1;
    }
    if (string(dir) == "/vendor/bin") return 3;
    assert(string(dir) == "/product/etc");
    return 4;
}

static int test_stat(int dir, const char* name, struct stat*, int flags) {
    ++calls;
    assert(flags == AT_SYMLINK_NOFOLLOW);
    if (dir == 3)
        assert(string(name) == "init.qti.ufs.debug.sh");
    else
        assert(dir == 4 && string(name) == "init.qcom.testscripts.sh");
    errno = stat_error;
    return stat_error ? -1 : 0;
}

#define open test_dir
#define fstatat test_stat
#include "factory.inc"

#undef open
#undef fstatat

static void factoryActions() {
    using Args = vector<string>;
    props = {{"ro.hardware", "surfaceduo"},
             {"ro.product.device", "duo"},
             {"ro.product.vendor.device", "duo"}};
    auto& hw = props["ro.hardware"];
    auto& product = props["ro.product.device"];
    auto& vendorDevice = props["ro.product.vendor.device"];
    string ufs = "/vendor/etc/init/hw/init.qti.ufs.rc";
    string qcom = "/vendor/etc/init/hw/init.qcom.rc";
    Props boot = {{"sys.boot_completed", "1"}};
    Args execUfs = {"exec", "u:r:vendor-qti-testscripts:s0", "--", "/vendor/bin/sh",
                    "/vendor/bin/init.qti.ufs.debug.sh"};
    Args startTests = {"start", "qti-testscripts"};
    int checks = 0;
    auto both = [&](bool expected) {
        assert(SkipDuoFactoryAction(ufs, "init", {}, execUfs) == expected);
        checks++;
        assert(SkipDuoFactoryAction(qcom, "", boot, startTests) == expected);
        checks++;
    };
    stat_error = ENOENT;
    // The vendor identity is available at "on init" before rw-system copies it.
    product = "tdgsi_arm64_ab";
    both(true);
    product = "";
    both(true);
    product = "duo";
    vendorDevice = "";
    both(false);
    vendorDevice = "duo2";
    both(false);
    vendorDevice = "duo";
    // Only a missing file in an accessible directory permits skipping a command.
    for (int err : {0, EACCES, ENOTDIR, EPERM, EIO, ELOOP, ENOENT}) {
        stat_error = err;
        both(err == ENOENT);
    }
    for (int err : {ENOENT, EACCES, EIO, ENOTDIR}) {
        dir_error = err;
        both(false);
    }
    dir_error = 0;
    calls = 0;
    auto reject = [&](string file, string event, Props props, Args cmd) {
        assert(!SkipDuoFactoryAction(file, event, props, cmd));
        checks++;
    };
    hw = "unknown";
    both(false);
    hw = "";
    both(false);
    hw = "surfaceduo";
    for (size_t i = 0; i < execUfs.size(); ++i) {
        auto c = execUfs;
        c[i] += "1";
        reject(ufs, "init", {}, c);
    }
    for (size_t i = 0; i < startTests.size(); ++i) {
        auto c = startTests;
        c[i] += "1";
        reject(qcom, "", boot, c);
    }
    reject(ufs, "init", {}, {});
    reject(qcom, "", {}, startTests);
    reject(qcom, "", {{"sys.boot_completed", "*"}}, startTests);
    reject(qcom, "", {{"sys.boot_completed", "1"}, {"more", "stuff"}}, startTests);
    reject(qcom, "boot", boot, startTests);
    reject(qcom, "", boot, {"start", "qcom-post-boot"});
    reject(ufs, "early-init", {}, execUfs);
    reject(ufs, "init", boot, execUfs);
    reject(ufs + "x", "init", {}, execUfs);
    reject(qcom + "x", "", boot, startTests);
    ServiceList::GetInstance().valid = false;
    reject(qcom, "", boot, startTests);
    ServiceList::GetInstance().valid = true;
    named.origin = ufs;
    reject(qcom, "", boot, startTests);
    named = Service{};
    named.label += "x";
    reject(qcom, "", boot, startTests);
    named = Service{};
    named.cmd[0] += "x";
    reject(qcom, "", boot, startTests);
    named = Service{};
    named.cmd[1] += "x";
    reject(qcom, "", boot, startTests);
    named = Service{};
    named.cmd.push_back("x");
    reject(qcom, "", boot, startTests);
    named = Service{};
    // Reject near misses before any filesystem access.
    assert(!calls);
    both(true);
    assert(calls == 4);
    cout << checks << " exact/near-miss cases passed" << endl;
}

// The property matchers and both RC triggers are taken from the Android build.
struct Action {
    string event_trigger_;
    Props property_triggers_;
    bool CheckPropertyTriggers(const string& name = "", const string& value = "") const;
    bool CheckEvent(const PropertyChange& pc) const;
    bool CheckEvent(const EventTrigger& event) const;
};
#include "triggers.inc"

static void densityTriggers() {
    int checks = 0;
    for (string device : {"duo", "duo2", ""})
        for (string hw : {"surfaceduo", "other", ""})
            for (string density : {"400", "480", ""})
                for (string boot : {"", "123"}) {
                    props = {{"ro.product.device", device},
                             {"ro.hardware", hw},
                             {"ro.sf.lcd_density", density},
                             {"ro.boottime.surfaceflinger", boot}};
                    bool skip =
                        device == "duo" && hw == "surfaceduo" && density == "400" && boot.empty();
                    assert(mark.CheckEvent("early-boot") == skip);
                    assert(!mark.CheckEvent("boot"));
                    assert(!mark.CheckEvent(PropertyChange{"", ""}));
                    if (mark.CheckEvent("early-boot")) props["ro.system.kuu.density_ready"] = "1";
                    assert(restart.CheckEvent(PropertyChange{"", ""}) ==
                           (!skip && !density.empty()));
                    assert(restart.CheckEvent(PropertyChange{"ro.sf.lcd_density", "400"}) == !skip);
                    assert(
                        !restart.CheckEvent(PropertyChange{"vendor.display.lcd_density", "480"}));
                    assert(!restart.CheckEvent(PropertyChange{"ro.system.kuu.density_ready", "1"}));
                    checks++;
                }
    cout << checks << " trigger combinations passed" << endl;
}

int main() {
    factoryActions();
    densityTriggers();
}
