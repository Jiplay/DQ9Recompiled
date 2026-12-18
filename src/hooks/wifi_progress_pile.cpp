// The Nintendo WFC connection screen's progress pile, under DQ9 Extended.
// See config/hooks/dq9_arm9_ov004.toml.
//
// The bottom screen shows the connection's progress (ov31's object, +0x384,
// 20.12 fixed point, up to 120) as pieces piling up in 12 columns of up to
// 10. Each frame ov4 0x021571F4 adds the pieces the progress gained since
// the last frame: for each one it picks a column at random, walks to one
// with fewer than 10 pieces and counts the piece there, then finds the
// piece's widget (id 1400 + its number) in the scene and drops it in. When
// the widget is missing it returns at once, without saving the progress it
// has drawn up to, so the next frame counts the same pieces again. When all
// 120 places are counted, the walk to a free column never ends: the game
// freezes.
//
// The scene makes its 120 piece widgets in an arena of fixed size that
// also holds the item catalogue. DQ9 Extended's added items make the
// catalogue bigger, and only 69 pieces fit: from 70 (of 120) the pile
// overcounts and the game freezes before the download. The hook, at the top
// of the per-piece loop, skips a piece whose widget is missing, and every
// piece once all 120 places are counted, so the function saves the progress
// and returns. The pile then shows 69 pieces; the connection goes on.
#include "title_hooks.h"

namespace {

// ov4 bss: the word at +8 is the pile.
constexpr uint32_t kPilePtr = 0x021707D8u + 8u;
constexpr uint32_t kPileColumns = 0x1Cu;   // u8 x 12: pieces counted per column
constexpr uint32_t kPileDrawn = 0x28u;     // u32: the progress drawn so far
constexpr uint32_t kColumns = 12u;
constexpr uint8_t kColumnHeight = 10u;
constexpr uint32_t kFirstPieceId = 1400u;  // 0x578

// The scene's widgets (ov23): a list at scene+0x118, next at +0x18, the
// type at +4 (u16) and the id at +6 (u16). A piece is type 0.
constexpr uint32_t kSceneWidgets = 0x118u;
constexpr uint32_t kWidgetType = 0x04u;
constexpr uint32_t kWidgetId = 0x06u;
constexpr uint32_t kWidgetNext = 0x18u;
constexpr int kMaxWidgets = 4096;

// Main RAM, with the DSi-size part DQ9 Extended's heaps use (game.toml
// [memory] upper_main_ram).
bool InMainRam(uint32_t a) { return a >= 0x02000000u && a < 0x03000000u; }

// What the game's lookup (0x021F6880, then the type test 0x021F6F10) finds.
bool PieceThere(uint32_t scene, uint32_t id) {
    uint32_t w = bus_read_u32(scene + kSceneWidgets);
    for (int n = 0; n < kMaxWidgets && InMainRam(w); ++n) {
        if (bus_read_u16(w + kWidgetId) == id) return bus_read_u16(w + kWidgetType) == 0;
        w = bus_read_u32(w + kWidgetNext);
    }
    return false;
}

}  // namespace

// At 0x02157220, the loop's first instruction (r5 = the scene, r6 = the
// piece's number since the drawn progress). True skips the piece.
NDS_TITLE_HOOK bool Dq9WifiPileSkipPiece(uint32_t* r5, uint32_t* r6) {
    const uint32_t pile = bus_read_u32(kPilePtr);
    if (!InMainRam(pile) || !InMainRam(*r5)) return false;
    bool room = false;
    for (uint32_t c = 0; c < kColumns && !room; ++c)
        room = bus_read_u8(pile + kPileColumns + c) < kColumnHeight;
    if (!room) return true;
    const uint32_t id = kFirstPieceId + bus_read_u32(pile + kPileDrawn) + *r6;
    return id > 0xFFFFu || !PieceThere(*r5, id);
}
