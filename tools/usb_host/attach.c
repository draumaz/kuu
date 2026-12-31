#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <errno.h>
#include <stdbool.h>
#define IS_ENABLED(x) 1
#define IS_BUILTIN(x) 1
#define READ_ONCE(x) (x)
#define BIT(x) (1U << (x))
#define GENMASK(hi, lo) ((BIT((hi) + 1) - 1) & ~(BIT(lo) - 1))
#define TYPEC_BASE 0
typedef uint8_t u8;
#include "registers.h"
enum {
    PR_NONE,
    PR_SRC,
    PR_SINK,
    USBPD_REV_30,
    POWER_SUPPLY_PROP_PRESENT,
    POWER_SUPPLY_PROP_VOLTAGE_NOW,
    POWER_SUPPLY_TYPE_UNKNOWN,
    POWER_SUPPLY_TYPE_USB,
    QTI_POWER_SUPPLY_CONNECTOR_TYPEC,
    SRC_MODE,
    LPD_STAGE_COMMIT,
    PE_SRC_STARTUP,
    PE_SNK_STARTUP
};
union power_supply_propval {
    int intval;
};
struct smb_charger {
    int sink_src_mode, pr_swap_in_progress, moisture_present, lpd_stage;
};
struct smb5 {
    struct smb_charger chg;
} chip;
struct power_supply {
    int of_node, *desc;
} psy;
struct usbpd {
    int spec_rev, send_pr_swap, send_dr_swap, pd_tx, vdm_tx, current_pr,
        in_pr_swap, vbus_enabled, vconn_enabled, typec_mode;
    struct power_supply *usb_psy;
    int *iio_channels[POWER_SUPPLY_IIO_PROP_MAX];
    int *vbus, *vconn;
    struct {
        int parent;
    } dev;
} pd;
struct rx_msg;
static int conn, connfail, connactive;
static int usb_psy_desc, regulator, active, starts, err, fail_reg, readfail,
    drop, volts, post, regfail, present, attempts;
static u8 regs[32];
#define usbpd_err(...)
#define usbpd_dbg(...)
#define usbpd_info(...)
#define usbpd_warn(...)
#define pr_info(...)
#define of_property_read_bool(n, p) (n)
#define IS_ERR(x) (!(x))
#define msleep(x) ((void)0)
#define usleep_range(x, y) ((void)0)
struct smb5 *power_supply_get_drvdata(struct power_supply *p) { return &chip; }
#define devm_regulator_get(p, n) (&conn)
int smblib_read(struct smb_charger *chg, int reg, u8 *x) {
    *x = regs[reg];
    return reg == readfail ? -EIO : 0;
}
int power_supply_get_property(struct power_supply *p, int prop,
                              union power_supply_propval *v) {
    v->intval =
        prop == POWER_SUPPLY_PROP_PRESENT ? present : (active ? post : volts);
    return (prop == fail_reg || (active && err)) ? -EIO : 0;
}
int regulator_enable(int *r) {
    if (r == &conn) {
        if (connfail)
            return -EIO;
        connactive = 1;
        return 0;
    }
    attempts++;
    if (regfail)
        return -EIO;
    active = 1;
    if (drop)
        regs[TYPE_C_MISC_STATUS_REG] = 0;
    return 0;
}
int regulator_disable(int *r) {
    if (r == &conn) {
        connactive = 0;
        return 0;
    }
    active = 0;
    return 0;
}
void usbpd_set_state(struct usbpd *p, int state) {
    if (state == PE_SRC_STARTUP)
        starts++;
}
int usbpd_set_psy_iio_property(struct usbpd *p, int prop,
                               union power_supply_propval *v) {
    return 0;
}
int iio_read_channel_processed(int *p, int *out) {
    *out = *p;
    return 0;
}
#include "policy.h"
static void init(void) {
    chip.chg = (struct smb_charger){.sink_src_mode = SRC_MODE};
    psy = (struct power_supply){.of_node = 1, .desc = &usb_psy_desc};
    pd = (struct usbpd){.usb_psy = &psy, .vbus = &regulator};
    regs[TYPE_C_STATE_MACHINE_STATUS_REG] = TYPEC_ATTACH_DETACH_STATE_BIT;
    regs[TYPE_C_SRC_STATUS_REG] = SRC_RD_OPEN_BIT;
    regs[TYPE_C_MISC_STATUS_REG] = SNK_SRC_MODE_BIT | CC_ATTACHED_BIT |
                                   TYPEC_TCCDEBOUNCE_DONE_STATUS_BIT |
                                   TYPEC_WATER_DETECTION_STATUS_BIT;
    connfail = connactive = active = starts = attempts = err = fail_reg =
        readfail = drop = volts = regfail = present = 0;
    post = 5000000;
}
static int prop(int id) {
    union power_supply_propval v = {0};
    assert(!usbpd_get_psy_iio_property(&pd, id, &v));
    return v.intval;
}
static void prepare(void) {
    init();
    pd.typec_mode = prop(POWER_SUPPLY_PROP_TYPEC_MODE);
    usbpd_process_typec_mode(&pd, pd.typec_mode);
    assert(pd.current_pr == PR_SRC);
}
static void check(int success, int tried) {
    handle_state_unknown(&pd, NULL);
    assert(starts == success);
    assert(active == success);
    assert(pd.vbus_enabled == success);
    assert(tried == attempts);
}
int main(void) {
    int total = 0;
    for (int misc = 0; misc < 256; misc++)
        for (int src = 0; src < 32; src++) {
            init();
            regs[TYPE_C_MISC_STATUS_REG] = misc;
            regs[TYPE_C_SRC_STATUS_REG] = src;
            int ok = ((misc & 0x59) == 0x49 && (src == 8 || src == 4));
            int mode = pd.typec_mode = prop(POWER_SUPPLY_PROP_TYPEC_MODE);
            usbpd_process_typec_mode(&pd, mode);
            assert((pd.current_pr == PR_SRC) == ok);
            if (ok)
                assert(mode == (src == 4
                                    ? QTI_POWER_SUPPLY_TYPEC_SINK_POWERED_CABLE
                                    : QTI_POWER_SUPPLY_TYPEC_SINK));
            assert(prop(POWER_SUPPLY_PROP_TYPEC_CC_ORIENTATION) ==
                   (ok ? 1 + ((misc >> 1) & 1) : 0));
            total++;
        }
    for (int i = 0; i < 10; i++) {
        prepare();
        switch (i) {
        case 0:
            chip.chg.moisture_present = 1;
            break;
        case 1:
            chip.chg.lpd_stage = LPD_STAGE_COMMIT;
            break;
        case 2:
            chip.chg.pr_swap_in_progress = 1;
            break;
        case 3:
            chip.chg.sink_src_mode = 0;
            break;
        case 4:
            regs[TYPE_C_STATE_MACHINE_STATUS_REG] = 0;
            break;
        case 5:
            readfail = TYPE_C_MISC_STATUS_REG;
            break;
        case 6:
            readfail = TYPE_C_STATE_MACHINE_STATUS_REG;
            break;
        case 7:
            readfail = TYPE_C_SRC_STATUS_REG;
            break;
        case 8:
            psy.desc = NULL;
            break;
        case 9:
            regs[TYPE_C_SRC_STATUS_REG] = 0;
            break;
        }
        assert(prop(POWER_SUPPLY_PROP_TYPEC_MODE) ==
               QTI_POWER_SUPPLY_TYPEC_NONE);
        check(0, 0);
    }
    prepare();
    check(1, 1);
    present = 1;
    regs[TYPE_C_MISC_STATUS_REG] = 0;
    assert(prop(POWER_SUPPLY_PROP_TYPEC_MODE) == QTI_POWER_SUPPLY_TYPEC_NONE);
    for (int i = 0; i < 6; i++) {
        init();
        regs[TYPE_C_SRC_STATUS_REG] = SRC_RD_RA_VCONN_BIT;
        pd.typec_mode = prop(POWER_SUPPLY_PROP_TYPEC_MODE);
        usbpd_process_typec_mode(&pd, pd.typec_mode);
        if (i == 1)
            connfail = 1;
        if (i == 2)
            drop = 1;
        if (i == 3)
            present = 1;
        if (i == 4)
            regs[TYPE_C_SRC_STATUS_REG] = SRC_RD_OPEN_BIT;
        if (i == 5)
            regfail = 1;
        check(i == 0, i == 0 || i == 2 || i == 5);
        assert(pd.vconn_enabled == (i == 0) && connactive == (i == 0));
    }
    prepare();
    volts = 800001;
    check(0, 0);
    prepare();
    volts = 800000;
    post = 4750000;
    check(1, 1);
    prepare();
    present = 1;
    check(0, 0);
    prepare();
    pd.in_pr_swap = 1;
    check(0, 0);
    prepare();
    fail_reg = POWER_SUPPLY_PROP_VOLTAGE_NOW;
    check(0, 0);
    prepare();
    fail_reg = POWER_SUPPLY_PROP_PRESENT;
    check(0, 0);
    prepare();
    regfail = 1;
    check(0, 1);
    prepare();
    drop = 1;
    check(0, 1);
    prepare();
    post = 4749999;
    check(0, 1);
    prepare();
    err = 1;
    check(0, 1);
    init();
    psy.of_node = 0;
    assert(prop(POWER_SUPPLY_PROP_TYPEC_MODE) == QTI_POWER_SUPPLY_TYPEC_NONE);
    present = 1;
    assert(prop(POWER_SUPPLY_PROP_TYPEC_MODE) ==
           QTI_POWER_SUPPLY_TYPEC_SOURCE_DEFAULT);
    init();
    chip.chg.sink_src_mode = 0;
    present = 1;
    assert(prop(POWER_SUPPLY_PROP_TYPEC_MODE) ==
           QTI_POWER_SUPPLY_TYPEC_SOURCE_DEFAULT);
    int real = QTI_POWER_SUPPLY_TYPEC_SOURCE_HIGH;
    pd.iio_channels[POWER_SUPPLY_PROP_TYPEC_MODE] = &real;
    assert(prop(POWER_SUPPLY_PROP_TYPEC_MODE) == real);
    printf("%d CC/status combinations plus source, error, detach and fallback "
           "tests passed.\n",
           total);
}
