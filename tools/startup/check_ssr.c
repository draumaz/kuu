// Test the effective policy with the original Duo's vendor and ODM rules.
// Paths observed on kernel #183, independent of the policy under test.
#include <sepol/policydb/services.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/stat.h>

static const char *const subsystems[] = {
    "9800000.qcom,npu/subsys0", "soc:qcom,ipa_fws/subsys1",
    "soc:qcom,kgsl-hyp/subsys2", "4080000.qcom,mss/subsys3",
    "5c00000.qcom,ssc/subsys4", "188101c.qcom,spss/subsys5",
    "17300000.qcom,lpass/subsys6", "8300000.qcom,turing/subsys7",
    "aae0000.qcom,venus/subsys8",
};

static const char *const domains[] = {
    "vendor_hal_gnss_qti", "vendor_netmgrd", "vendor_per_mgr",
    "vendor_per_proxy", "vendor_port-bridge", "vendor_rmt_storage",
    "vendor_wcnss_service",
};

#define CHECK(expr) do { if (!(expr)) { \
    fprintf(stderr, "Policy check failed at line %d (%s)\n", __LINE__, #expr); \
    return 2; \
} } while (0)

int main(int argc, char **argv) {
    CHECK(argc == 2);
    FILE *file = fopen(argv[1], "rb");
    struct stat st;
    CHECK(file && fstat(fileno(file), &st) == 0 && st.st_size > 0);
    void *data = mmap(NULL, st.st_size, PROT_READ, MAP_PRIVATE, fileno(file), 0);
    CHECK(data != MAP_FAILED);
    CHECK(sepol_load_policy(data, st.st_size) == 0);
    munmap(data, st.st_size);
    fclose(file);

    sepol_security_class_t cls;
    sepol_access_vector_t read, open, getattr, write;
    CHECK(sepol_string_to_security_class("file", &cls) == 0);
    CHECK(sepol_string_to_av_perm(cls, "read", &read) == 0);
    CHECK(sepol_string_to_av_perm(cls, "open", &open) == 0);
    CHECK(sepol_string_to_av_perm(cls, "getattr", &getattr) == 0);
    CHECK(sepol_string_to_av_perm(cls, "write", &write) == 0);
    const sepol_access_vector_t discovery = read | open | getattr;
    const sepol_access_vector_t mask = discovery | write;
    unsigned failures = 0, total = 0;
    for (size_t i = 0; i < sizeof(subsystems) / sizeof(*subsystems); i++) {
        for (int state = 0; state <= 1; state++) {
            char path[256];
            snprintf(path, sizeof(path), "/devices/platform/soc/%s/%s",
                     subsystems[i], state ? "state" : "name");
            sepol_security_id_t target;
            CHECK(sepol_genfs_sid("sysfs", path, cls, &target) == 0);
            for (size_t j = 0; j < sizeof(domains) / sizeof(*domains); j++) {
                char context[128];
                snprintf(context, sizeof(context), "u:r:%s:s0", domains[j]);
                sepol_security_id_t source;
                CHECK(sepol_context_to_sid(context, strlen(context) + 1, &source) == 0);
                struct sepol_av_decision av;
                CHECK(sepol_compute_av(source, target, cls, mask, &av) == 0);
                total++;
                if ((av.allowed & mask) != (state ? 0 : discovery)) {
                    fprintf(stderr, "Unexpected access for %s on %s (mask %#x)\n",
                            domains[j], path, av.allowed & mask);
                    failures++;
                }
            }
        }
    }
    printf("%u of %u subsystem access checks failed\n", failures, total);
    return failures != 0;
}
