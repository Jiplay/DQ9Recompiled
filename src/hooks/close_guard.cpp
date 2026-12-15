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
#include <atomic>
#include <cstdint>
#include <functional>
#include <vector>

#include "close_prompt.h"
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
