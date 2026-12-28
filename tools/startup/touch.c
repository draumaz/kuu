// Model the bootloader field and the kernel helpers used by the Duo reader.
#include <assert.h>
#include <ctype.h>
#include <errno.h>
#include <stdio.h>
#include <string.h>

#define MAX_VERSION_LEN 16
typedef unsigned char u8;
static struct {
    u8 TouchFWVersion[MAX_VERSION_LEN];
} data, *XblHlosHob = &data;
static int err, reads;

static int xbl_hlos_hob_init(void) {
    return err;
}

static u8 readb_relaxed(const u8* p) {
    assert(p >= data.TouchFWVersion && p < data.TouchFWVersion + 16);
    assert(p == data.TouchFWVersion + reads);
    ++reads;
    return *p;
}

static char* strim(char* s) {
    size_t n = strlen(s);
    while (n && isspace((unsigned char)s[n - 1])) s[--n] = 0;
    while (isspace((unsigned char)*s)) s++;
    return s;
}

static int strscpy(char* p, const char* s, size_t n) {
    if (!n) return -E2BIG;
    int k = snprintf(p, n, "%s", s);
    return (unsigned)k >= n ? -E2BIG : k;
}

#define pr_info(...) ((void)0)
#include "firmware.inc"

static void check(const char* src, const char* expected, int expected_reads) {
    memset(data.TouchFWVersion, 0xff, 16);
    memcpy(data.TouchFWVersion, src, strlen(src) < 16 ? strlen(src) + 1 : 16);
    memset(touch_fw_version, 0xdd, sizeof(touch_fw_version));
    reads = 0;
    publish();
    assert(strcmp(touch_fw_version, expected) == 0);
    assert(reads == expected_reads);
}

int main(void) {
    err = -ENODEV;
    check("bad", "0", 0);
    err = 0;
    check("1.2.3.4", "1.2.3.4", 8);
    check("10.20.31\r\nz", "10.20.31", 9);
    check("1234567890ABCDEFx", "1234567890ABCDEF", 16);
    check("", "0", 1);
    check("   ", "0", 4);
    check("  1.2.3  ", "1.2.3", 10);
    check("\xff", "0", 1);
    check("\n", "0", 1);
    check("2.0\x01z", "0", 4);
    check("Z\nignored", "Z", 2);
    // Exercise every byte value at every offset, including an unterminated field.
    for (int k = 0; k < 16; k++)
        for (int i = 0; i < 256; i++) {
            memset(data.TouchFWVersion, 'X', 16);
            data.TouchFWVersion[k] = i;
            reads = 0;
            publish();
            assert(reads <= 16);
            assert(strlen(touch_fw_version) <= 16);
            if ((i < 32 || i > 126) && i != 0 && i != 13 && i != 10)
                assert(!strcmp(touch_fw_version, "0"));
            if (i == 0 || i == 13 || i == 10) assert(reads == k + 1);
        }
    puts("11 reader cases and 4096 byte-position checks passed");
}
