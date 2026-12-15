// The confirmation before closing the game (ndsrecomp runner/src/
// close_prompt.h): what a close asks about, and whether it may offer a quick
// save instead of only quitting.
//
// The prompter runs on the frontend's thread while the guest does not, so it
// cannot read guest RAM: the field state is sampled every frame instead (the
// pad update's hook, mouse_menus.cpp's Dq9MessageTopClick), into the atomics
// below. What a close asks about then follows from that sample alone, so
// nothing here changes guest behaviour -- it only answers a question the
// frontend asked, and quits or saves when it does.
//
// * In battle, on the title or in a movie: all of it would be lost, so the
//   prompt offers nothing but Quit.
// * Anywhere in the overworld: the game's quick save can resume it, so the
//   prompt offers that too.
#include <algorithm>
#include <atomic>
#include <cstdint>
#include <cstring>
#include <functional>
#include <vector>

#include "close_prompt.h"
#include "io.h"
#include "dq9_scene.h"
#include "lang.h"
#include "title_hooks.h"

void Dq9FieldCall(uint32_t target, std::vector<uint32_t> args,
                  std::function<void(uint32_t r0)> then);  // language.cpp

namespace {


// The camp menu's Save page runs the game's own quick save as a state machine
// (ov camp 0x02169EFC, state 100): 0x020AAD2C(state, buffer, 0, 1) once per
// pass until it returns 1, `state` being 8 zeroed bytes (0x020A9EB4).
constexpr uint32_t kSaveStep = 0x020AAD2Cu;
constexpr uint32_t kSaveBuffer = 0x0211E33Cu;  // its dword_216A2F4
constexpr uint32_t kHeap = 0x02114E20u;        // the save's own heap
constexpr uint32_t kHeapAlloc = 0x02012D98u;   // (heap, size): memory or 0
constexpr uint32_t kHeapFree = 0x02012DB4u;    // (heap, memory)

// The church's book and quill (data/ani/pen.pac, docs/re/models.md "The book
// and quill"), shown while the quick save runs instead of the spinner. The
// pack is a Nitro cell pack (NCER + NCGR + NCLR) with an animation bank
// (NANR): the sequence's frames name a cell each and a duration in 1/60 s.
// Read from the cartridge here, decoded once, as rectangles of one colour (a
// row's run of equal pixels); no copy of the art is kept in the sources.
constexpr char kBookFile[] = "data/ani/pen.pac";
constexpr int kBookSequence = 1;  // 0 is a trail of sparks, 1 the book
constexpr int kBookScale = 2;

struct Book {
    bool tried = false;
    int w = 0, h = 0;
    std::vector<NdsCloseFrame> frames;
};

uint32_t Le(const uint8_t* p, int bytes) {
    uint32_t v = 0;
    for (int i = bytes - 1; i >= 0; --i) v = (v << 8) | p[i];
    return v;
}

const uint8_t* Find(const uint8_t* d, uint32_t size, const char* tag) {
    for (uint32_t i = 0; i + 4 <= size; ++i)
        if (std::memcmp(d + i, tag, 4) == 0) return d + i;
    return nullptr;
}

// One cell: its pixels (0 = clear) on a canvas, and where its top left lies.
struct Cell {
    int x0 = 0, y0 = 0, w = 0, h = 0;
    std::vector<uint32_t> argb;
};

bool DecodeCells(const uint8_t* d, uint32_t size, std::vector<Cell>* out) {
    static const int kSize[4][4][2] = {{{8, 8}, {16, 16}, {32, 32}, {64, 64}},
                                       {{16, 8}, {32, 8}, {32, 16}, {64, 32}},
                                       {{8, 16}, {8, 32}, {16, 32}, {32, 64}},
                                       {{8, 8}, {8, 8}, {8, 8}, {8, 8}}};
    const uint8_t* kbec = Find(d, size, "KBEC");
    const uint8_t* rahc = Find(d, size, "RAHC");
    const uint8_t* ttlp = Find(d, size, "TTLP");
    if (!kbec || !rahc || !ttlp) return false;
    const uint8_t* tiles = rahc + 8 + Le(rahc + 28, 4);
    const uint32_t tile_bytes = Le(rahc + 24, 4);
    const uint8_t* colours = ttlp + 8 + Le(ttlp + 20, 4);
    if (tiles + tile_bytes > d + size || colours > d + size) return false;
    const int count = int(Le(kbec + 8, 2));
    const bool extended = Le(kbec + 10, 2) != 0;
    const uint32_t first = Le(kbec + 12, 4), mapping = Le(kbec + 16, 4);
    const int step = mapping < 4 ? (1 << mapping) : 1;
    const int entry = extended ? 16 : 8;
    const uint8_t* entries = kbec + 8 + first;
    const uint8_t* objects = entries + entry * count;
    for (int n = 0; n < count; ++n) {
        const int nobj = int(Le(entries + entry * n, 2));
        const uint8_t* objs = objects + Le(entries + entry * n + 4, 4);
        struct Obj { int x, y, w, h, tile, bank; };
        std::vector<Obj> list;
        for (int k = 0; k < nobj; ++k) {
            const uint32_t a0 = Le(objs + 6 * k, 2), a1 = Le(objs + 6 * k + 2, 2),
                           a2 = Le(objs + 6 * k + 4, 2);
            int x = int(a1 & 511), y = int(a0 & 255);
            if (x > 255) x -= 512;
            if (y > 127) y -= 256;
            list.push_back({x, y, kSize[a0 >> 14 & 3][a1 >> 14 & 3][0],
                            kSize[a0 >> 14 & 3][a1 >> 14 & 3][1],
                            int(a2 & 0x3FF) * step, int(a2 >> 12)});
        }
        Cell cell;
        if (!list.empty()) {
            int x1 = -100000, y1 = -100000;
            cell.x0 = cell.y0 = 100000;
            for (const Obj& o : list) {
                cell.x0 = std::min(cell.x0, o.x);
                cell.y0 = std::min(cell.y0, o.y);
                x1 = std::max(x1, o.x + o.w);
                y1 = std::max(y1, o.y + o.h);
            }
            cell.w = x1 - cell.x0;
            cell.h = y1 - cell.y0;
            cell.argb.assign(size_t(cell.w) * size_t(cell.h), 0u);
            for (const Obj& o : list)
                for (int ty = 0; ty < o.h / 8; ++ty)
                    for (int tx = 0; tx < o.w / 8; ++tx) {
                        const uint32_t base = 32u * uint32_t(o.tile + ty * (o.w / 8) + tx);
                        for (int i = 0; i < 64; ++i) {
                            const uint32_t at = base + uint32_t(i / 2);
                            const uint8_t b = at < tile_bytes ? tiles[at] : 0;
                            const int v = (i & 1) ? b >> 4 : b & 15;
                            if (!v) continue;
                            const uint32_t c = Le(colours + 32 * o.bank + 2 * v, 2);
                            const uint32_t r = (c & 31) * 255 / 31, g = (c >> 5 & 31) * 255 / 31,
                                           bl = (c >> 10 & 31) * 255 / 31;
                            cell.argb[size_t(o.y - cell.y0 + ty * 8 + i / 8) * size_t(cell.w) +
                                      size_t(o.x - cell.x0 + tx * 8 + i % 8)] =
                                0xFF000000u | r << 16 | g << 8 | bl;
                        }
                    }
        }
        out->push_back(std::move(cell));
    }
    return true;
}

Book& book() {
    static Book b;
    if (b.tried) return b;
    b.tried = true;
    const uint8_t* d = nullptr;
    uint32_t size = 0;
    if (!nds_io_cartridge_file(kBookFile, &d, &size) || size < 64) return b;
    std::vector<Cell> cells;
    const uint8_t* knba = Find(d, size, "KNBA");
    if (!knba || !DecodeCells(d, size, &cells)) return b;
    const uint8_t* k = knba + 8;
    const int nseq = int(Le(k, 2));
    if (kBookSequence >= nseq) return b;
    const uint32_t seq_at = Le(k + 4, 4), frame_at = Le(k + 8, 4), data_at = Le(k + 12, 4);
    const uint8_t* seq = k + seq_at + 16 * kBookSequence;
    const uint32_t count = Le(seq, 4), start = Le(seq + 12, 4) / 8;
    struct Step { int cell, ms; };
    std::vector<Step> steps;
    int x0 = 100000, y0 = 100000, x1 = -100000, y1 = -100000;
    for (uint32_t j = start; j < start + count; ++j) {
        const uint8_t* f = k + frame_at + 8 * j;
        const size_t cell = Le(k + data_at + Le(f, 4), 2);
        if (cell >= cells.size() || cells[cell].argb.empty()) return b;
        steps.push_back({int(cell), int(Le(f + 4, 2)) * 1000 / 60});
        // The box of the pixels that show (a cell has clear padding), over all
        // the frames, so the picture is centred and does not jump.
        const Cell& c = cells[cell];
        for (int y = 0; y < c.h; ++y)
            for (int x = 0; x < c.w; ++x)
                if (c.argb[size_t(y) * size_t(c.w) + size_t(x)]) {
                    x0 = std::min(x0, c.x0 + x);
                    y0 = std::min(y0, c.y0 + y);
                    x1 = std::max(x1, c.x0 + x + 1);
                    y1 = std::max(y1, c.y0 + y + 1);
                }
    }
    if (steps.empty()) return b;
    for (const Step& st : steps) {
        const Cell& c = cells[size_t(st.cell)];
        NdsCloseFrame frame;
        frame.ms = st.ms;
        for (int y = 0; y < c.h; ++y)
            for (int x = 0; x < c.w;) {
                const uint32_t colour = c.argb[size_t(y) * size_t(c.w) + size_t(x)];
                int run = 1;
                while (x + run < c.w &&
                       c.argb[size_t(y) * size_t(c.w) + size_t(x + run)] == colour)
                    ++run;
                if (colour) frame.rects.push_back({c.x0 - x0 + x, c.y0 - y0 + y, run, 1, colour});
                x += run;
            }
        b.frames.push_back(std::move(frame));
    }
    b.w = x1 - x0;
    b.h = y1 - y0;
    // Centre on the book, the pixels every frame has, and not on the quill that
    // swings out of one side: the canvas grows to be symmetric about it.
    std::vector<int> hits(size_t(b.w) * size_t(b.h), 0);
    for (const NdsCloseFrame& f : b.frames)
        for (const NdsClosePromptRect& r : f.rects)
            for (int x = r.x; x < r.x + r.w; ++x) ++hits[size_t(r.y) * size_t(b.w) + size_t(x)];
    int lo = b.w, hi = -1;
    for (int y = 0; y < b.h; ++y)
        for (int x = 0; x < b.w; ++x)
            if (hits[size_t(y) * size_t(b.w) + size_t(x)] == int(b.frames.size())) {
                lo = std::min(lo, x);
                hi = std::max(hi, x + 1);
            }
    if (hi > lo) {
        const int mid2 = lo + hi;  // twice the book's centre
        const int half = std::max(mid2, 2 * b.w - mid2);  // twice the half width
        const int shift = half / 2 + half % 2 - mid2 / 2;  // book centre -> canvas centre
        for (NdsCloseFrame& f : b.frames)
            for (NdsClosePromptRect& r : f.rects) r.x += shift;
        b.w = 2 * ((half + 1) / 2);
    }
    return b;
}

// The game is running and the overworld is idle (nothing of it open), each a
// sample of one frame: written by the CPU thread (Dq9CloseGuard), read by the
// frontend's prompter.
struct Sample {
    std::atomic<bool> running{false};
    std::atomic<bool> idle{false};
};

Sample& sample() {
    static Sample s;
    return s;
}

// The quick save asked for: seen by the CPU thread, which performs it (and
// says when) once it can call into the game. See Dq9CloseGuard.
std::atomic<bool> g_save_requested{false};

constexpr bool kQuickSaveWired = true;

// Anywhere in the overworld: the field itself running, with no title, battle,
// movie or opening over it. Menus, boxes and the party's own movement do not
// matter -- the game's quick save is itself offered from the camp menu.
bool OverworldIdle() {
    if (!dq9::GameModeRunning()) return false;
    if (dq9::TitleScreen()) return false;
    if (dq9::InBattle()) return false;
    if (dq9::MoviePlaying()) return false;
    if (dq9::NewGameOpening()) return false;
    return dq9::FieldLoaded();
}

// The prompt the frontend draws, from the last sample: what is lost either
// way, and in the overworld whether a quick save can be made first.
bool Dq9ClosePrompt(NdsClosePrompt* prompt) {
    const Sample& s = sample();
    if (!s.running.load(std::memory_order_acquire)) return false;

    prompt->confirm = dq9::Tr("close", "quit", dq9::TextLanguage());
    prompt->cancel = dq9::Tr("close", "keep_playing", dq9::TextLanguage());
    prompt->saving = dq9::Tr("close", "saving", dq9::TextLanguage());
    const Book& b = book();
    if (!b.frames.empty()) {
        prompt->frames = b.frames;
        prompt->frame_w = b.w;
        prompt->frame_h = b.h;
        prompt->frame_scale = kBookScale;
    }
    prompt->lines.push_back(dq9::Tr("close", "lost", dq9::TextLanguage()));

    const bool idle = s.idle.load(std::memory_order_acquire);
    if (!idle || !kQuickSaveWired) {
        prompt->offer_save = false;
        return true;
    }
    // A quick save, so the game can be resumed later.
    prompt->offer_save = true;
    prompt->save = dq9::Tr("close", "quick_save", dq9::TextLanguage());
    prompt->again.push_back(dq9::Tr("close", "sure", dq9::TextLanguage()));
    prompt->lines.push_back(
        dq9::Tr("close", "resume_later", dq9::TextLanguage()));
    return true;
}

// The frontend asks for a quick save before closing: the CPU thread sees it and
// performs it at its own next safe frame.
void Dq9CloseSave() { g_save_requested.store(true, std::memory_order_release); }

// The quick save's progress, on the CPU thread: nothing, waiting for its state
// block, or stepping.
enum class SaveRun { Idle, Allocating, Stepping, StepQueued };
SaveRun g_run = SaveRun::Idle;
uint32_t g_state_block = 0;

void SaveDone() {
    g_run = SaveRun::Idle;
    g_state_block = 0;
    nds_close_prompt_ready();
}

const bool kRegistered = (nds_close_prompt_set(&Dq9ClosePrompt),
                          nds_close_prompt_set_save(&Dq9CloseSave), true);

}  // namespace

// Every field frame's guest state, for the prompter above. Called from the pad
// update's hook (mouse_menus.cpp).
void Dq9CloseGuard() {
    sample().running.store(dq9::GameModeRunning(), std::memory_order_release);
    sample().idle.store(OverworldIdle(), std::memory_order_release);
}

// Once per field pass, on the CPU thread (language.cpp's driver): the quick
// save asked for by the prompt, a step of the game's own code at a time.
void Dq9CloseSavePlan() {
    switch (g_run) {
        case SaveRun::Idle:
            if (!g_save_requested.exchange(false, std::memory_order_acq_rel)) return;
            g_run = SaveRun::Allocating;
            Dq9FieldCall(kHeapAlloc, {kHeap, 8u}, [](uint32_t block) {
                if (block == 0) {
                    SaveDone();
                    return;
                }
                g_state_block = block;
                bus_write_u32(block, 0u);
                bus_write_u32(block + 4u, 0u);
                g_run = SaveRun::Stepping;
            });
            break;
        case SaveRun::Stepping:
            g_run = SaveRun::StepQueued;
            Dq9FieldCall(kSaveStep, {g_state_block, kSaveBuffer, 0u, 1u},
                         [](uint32_t finished) {
                             if (finished != 1u) {
                                 g_run = SaveRun::Stepping;
                                 return;
                             }
                             Dq9FieldCall(kHeapFree, {kHeap, g_state_block},
                                          [](uint32_t) { SaveDone(); });
                         });
            break;
        default:
            break;
    }
}
