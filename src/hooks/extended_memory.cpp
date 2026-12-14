// DQ9 Extended's extra heaps: see config/hooks/dq9_arm9_ov029.toml.
#include "title_hooks.h"
#include "state.h"

// Before Extended's check for nds-bootstrap's DSi mode: true (load overlay
// 35) when 0x02800000..0x02FFFFFF has RAM of its own.
NDS_TITLE_HOOK bool Dq9ExtendedUpperRam() {
    return bus_upper_main_ram();
}
