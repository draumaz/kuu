// Exercise the actual SMB5 policy with simulated charger reads and votes.
// The fixture starts after the PC's suspend request has survived unplug.
#include <assert.h>
#include <errno.h>
#include <stdbool.h>
#include <stdio.h>

#define IS_ENABLED(config) (config)
#define pr_info_ratelimited(...) ((void)0)
#define smblib_err(...) ((void)0)
#define smblib_dbg(...) ((void)0)
#define pr_err(...) ((void)0)
#define smblib_notify_device_mode(...) ((void)0)
#define is_flash_active(chg) false
#define TYPEC_HIGH_CURRENT_UA 3000000
#define USBIN_25MA 25000
#define USBIN_500MA 500000
#define FLOAT_OPTIONS_MASK 3
#define FORCE_FLOAT_SDP_CFG_BIT 1

enum { POWER_SUPPLY_TYPE_UNKNOWN, POWER_SUPPLY_TYPE_USB, POWER_SUPPLY_TYPE_USB_CDP,
       POWER_SUPPLY_TYPE_USB_DCP, POWER_SUPPLY_TYPE_USB_PD, QTI_POWER_SUPPLY_TYPE_USB_FLOAT,
       QTI_POWER_SUPPLY_TYPE_USB_HVDCP, QTI_POWER_SUPPLY_TYPE_USB_HVDCP_3,
       QTI_POWER_SUPPLY_TYPE_USB_HVDCP_3P5 };
enum { SDP_CHARGER_BIT = 1, CDP_CHARGER_BIT, FLOAT_CHARGER_BIT, DCP_CHARGER_BIT,
       OCP_CHARGER_BIT };
enum { QTI_POWER_SUPPLY_CONNECTOR_TYPEC = 1, QTI_POWER_SUPPLY_TYPEC_SINK_AUDIO_ADAPTER,
       QTI_POWER_SUPPLY_TYPEC_SOURCE_DEFAULT = 6, QTI_POWER_SUPPLY_TYPEC_SOURCE_MEDIUM,
       QTI_POWER_SUPPLY_TYPEC_SOURCE_HIGH };
enum { SW_ICL_MAX_VOTER, USB_PSY_VOTER, PD_SUSPEND_SUPPORTED_VOTER, PROTECTION, COUNT };
struct apsd_result { int bit, val; };
union power_supply_propval { int intval; };
struct smb_charger {
    int connector_type, typec_mode, real_charger_type, float_cfg, ps_change_lock;
    bool pd_active, pd_hard_reset, pr_swap_in_progress, otg_present, typec_legacy;
    bool typec_legacy_use_rp_icl, qc3p5_detected, system_suspend_supported, use_extcon;
    int usb_icl_votable[COUNT];
    struct apsd_result result;
    int present;
};
static struct smb_charger c;
static int clears;
static bool fail_sw_vote;
static inline void mutex_lock(int *lock) { assert(!*lock); *lock = 1; }
static inline void mutex_unlock(int *lock) { assert(*lock); *lock = 0; }
static int smblib_get_prop_typec_mode(struct smb_charger *chg) { return chg->typec_mode; }
static int smblib_get_prop_usb_present(struct smb_charger *chg, union power_supply_propval *p)
{
    if (chg->present < 0)
        return -EIO;
    p->intval = chg->present;
    return 0;
}
static const struct apsd_result *smblib_get_apsd_result(struct smb_charger *chg)
{
    return &chg->result;
}
static int get_client_vote(int *v, int id) { return v[id]; }
static bool is_client_vote_enabled(int *v, int id) { return v[id] >= 0; }
static int vote(int *v, int id, bool on, int value)
{
    assert(id >= 0 && id < COUNT && id != PROTECTION);
    if (id == SW_ICL_MAX_VOTER && fail_sw_vote)
        return -EIO;
    if (id == USB_PSY_VOTER && !on) {
        assert(c.ps_change_lock && v[id] == 2000);
        ++clears;
    }
    v[id] = on ? value : -EINVAL;
    return 0;
}
#include "handlers.h"

static int effective(void)
{
    int limit = -EINVAL;
    for (int i = 0; i < COUNT; ++i) {
        int n = c.usb_icl_votable[i];
        if (n >= 0 && (limit < 0 || n < limit))
            limit = n;
    }
    return limit;
}

static void setup(int request)
{
    c = (struct smb_charger) {
        .present = 1, .connector_type = QTI_POWER_SUPPLY_CONNECTOR_TYPEC,
        .typec_mode = QTI_POWER_SUPPLY_TYPEC_SOURCE_HIGH,
        .real_charger_type = POWER_SUPPLY_TYPE_USB,
        .result = { DCP_CHARGER_BIT, POWER_SUPPLY_TYPE_USB_DCP }
    };
    for (int i = 0; i < COUNT; ++i)
        c.usb_icl_votable[i] = -EINVAL;
    clears = 0;
    fail_sw_vote = false;
    if (request >= 0) {
        assert(!smblib_set_prop_sdp_current_max(&c, request));
        assert(!c.ps_change_lock && effective() == request);
    }
}

int main(void)
{
    const bool fixed = CONFIG_SURFACE_FIRMWARE && !BASELINE;
    const int requests[] = { -EINVAL, 0, 1999, 2000, 2001, 25000, 100000, 500000, 900000 };
    const struct apsd_result ports[] = {
        { 0, POWER_SUPPLY_TYPE_UNKNOWN }, { SDP_CHARGER_BIT, POWER_SUPPLY_TYPE_USB },
        { CDP_CHARGER_BIT, POWER_SUPPLY_TYPE_USB_CDP },
        { FLOAT_CHARGER_BIT, QTI_POWER_SUPPLY_TYPE_USB_FLOAT },
        { 99, QTI_POWER_SUPPLY_TYPE_USB_HVDCP }, { DCP_CHARGER_BIT, POWER_SUPPLY_TYPE_USB_DCP },
        { OCP_CHARGER_BIT, POWER_SUPPLY_TYPE_USB_DCP }
    };
    int cases = 0;
    for (unsigned p = 0; p < sizeof(ports) / sizeof(*ports); ++p) {
        for (unsigned r = 0; r < sizeof(requests) / sizeof(*requests); ++r) {
            for (int mode = 6; mode <= 8; ++mode) {
                setup(requests[r]);
                c.result = ports[p];
                c.typec_mode = mode;
                smblib_handle_apsd_done(&c, false);
                assert(!clears);
                smblib_handle_apsd_done(&c, true);
                smblib_handle_apsd_done(&c, true);
                bool retire = fixed && mode >= 7 && requests[r] == 2000 &&
                              c.result.val == POWER_SUPPLY_TYPE_USB_DCP;
                assert(clears == retire && !c.ps_change_lock);
                if (requests[r] >= 0)
                    assert(c.usb_icl_votable[USB_PSY_VOTER] == (retire ? -EINVAL : requests[r]));
                if (retire)
                    assert(effective() == (mode == 8 ? 3000000 : 1500000));
                ++cases;
            }
        }
    }
    for (int n = 0; n < 13; ++n) {
        setup(2000);
        switch (n) {
        case 0: c.present = 0; break;
        case 1: c.present = -1; break;
        case 2: c.connector_type = 0; break;
        case 3: c.pd_active = true; break;
        case 4: c.pd_hard_reset = true; break;
        case 5: c.pr_swap_in_progress = true; break;
        case 6: c.otg_present = true; break;
        case 7: c.typec_legacy = true; break;
        case 8: c.typec_mode = QTI_POWER_SUPPLY_TYPEC_SINK_AUDIO_ADAPTER; break;
        case 9: c.qc3p5_detected = true; break;
        case 10: fail_sw_vote = true; break;
        case 11: fail_sw_vote = true; c.usb_icl_votable[SW_ICL_MAX_VOTER] = 100000; break;
        case 12: c.typec_mode = 0; break;
        }
        smblib_handle_apsd_done(&c, true);
        assert(!clears && !c.ps_change_lock && effective() == 2000);
        ++cases;
    }
    for (int limit = 0; limit <= 500000; limit += 500000) {
        setup(2000);
        c.usb_icl_votable[PROTECTION] = limit;
        smblib_handle_apsd_done(&c, true);
        assert(clears == fixed && c.usb_icl_votable[PROTECTION] == limit);
        assert(effective() == (fixed || limit == 0 ? limit : 2000));
        ++cases;
    }
    // 2904: both attaches raised the Rp vote to 3 A. That message
    // describes just one voter. These are alternative input histories,
    // not observations of the winning voter on the phone.
    setup(-EINVAL);
    c.usb_icl_votable[SW_ICL_MAX_VOTER] = SDP_CURRENT_UA;
    smblib_handle_apsd_done(&c, true);
    assert(c.usb_icl_votable[SW_ICL_MAX_VOTER] == 3000000);
    assert(effective() == 3000000);
    ++cases;

    setup(USBIN_500MA);
    c.usb_icl_votable[SW_ICL_MAX_VOTER] = SDP_100_MA;
    smblib_handle_apsd_done(&c, true);
    assert(c.usb_icl_votable[SW_ICL_MAX_VOTER] == 3000000);
    assert(c.usb_icl_votable[USB_PSY_VOTER] == USBIN_500MA);
    assert(effective() == USBIN_500MA && clears == 0);
    ++cases;

    setup(-EINVAL);
    c.usb_icl_votable[PROTECTION] = USBIN_500MA;
    smblib_handle_apsd_done(&c, true);
    assert(c.usb_icl_votable[SW_ICL_MAX_VOTER] == 3000000);
    assert(!is_client_vote_enabled(c.usb_icl_votable, USB_PSY_VOTER));
    assert(effective() == USBIN_500MA && clears == 0);
    ++cases;

    // Injecting a late power-supply request tests the SMB5 setter only.
    // DWC3 normally filters non-data chargers before issuing this call.
    setup(-EINVAL);
    smblib_handle_apsd_done(&c, true);
    assert(effective() == 3000000);
    assert(!smblib_set_prop_sdp_current_max(&c, USBIN_500MA));
    assert(!is_client_vote_enabled(c.usb_icl_votable, SW_ICL_MAX_VOTER));
    assert(effective() == USBIN_500MA);
    ++cases;

    printf("%d attach cases passed (Surface %d, baseline %d)\n", cases,
           CONFIG_SURFACE_FIRMWARE, BASELINE);
    return 0;
}
