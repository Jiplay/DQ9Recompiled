// The title RAM window (runner nds_bus_map_title_ram): guest RAM in the GBA
// slot range, which neither the game nor DQ9 Extended uses. There is one
// window, so every hook maps the same base and size (mapping it again is a
// no-op; a different size would clear it) and keeps to its own part:
//
//   [0x000000, 0x310000)  inn guests (inn_guests.cpp)
//   [0x310000, 0x3F0000)  field monsters' battle models (detailed_models.cpp)
//   [0x3F0000, 0x400000)  accepted quests past 8 (quest_limit.cpp)
//
// The window is guest state: savestates carry it, a reset zeroes it.
#pragma once

#include <cstdint>

#include "io.h"

namespace dq9::title_ram {

constexpr uint32_t kBase = 0x08000000u;
constexpr uint32_t kSize = 0x400000u;

constexpr uint32_t kInnGuests = kBase;
constexpr uint32_t kInnGuestsEnd = kBase + 0x310000u;

constexpr uint32_t kDetailedModels = kInnGuestsEnd;
constexpr uint32_t kDetailedModelsEnd = kBase + 0x3F0000u;

constexpr uint32_t kQuests = kDetailedModelsEnd;
constexpr uint32_t kQuestsEnd = kBase + kSize;

static_assert(kInnGuestsEnd <= kDetailedModels, "inn guests overlap the models");
static_assert(kDetailedModelsEnd <= kQuests, "the models overlap the quests");

inline bool Map() { return nds_bus_map_title_ram(kBase, kSize); }

}  // namespace dq9::title_ram
