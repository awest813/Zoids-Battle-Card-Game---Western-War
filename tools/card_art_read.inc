// Avoid stalled guest CD polls on the card draw and battle setup screens.
extern "C" void __real_func_8005B2A8(CPUState* cpu);

namespace {
// Combat loads these artwork pages synchronously into the same scratch buffer.
bool read_combat_art(CPUState* cpu) {
    constexpr uint32_t target = 0x80190000u;
    if (cpu->pc != 0 || cpu->gpr[5] != target) return false;

    const uint32_t caller = cpu->gpr[31];
    const uint32_t sp = cpu->gpr[29];
    const char* path;
    uint32_t page_size, archive_size;
    if (caller == 0x8005DDC4u && cpu->gpr[4] == 0x8001F088u) {
        // The album shares this loader. Only intercept the battle card draw.
        if (!psx_ram_resolve(sp, 0x28u, nullptr) || cpu->read_word(sp + 0x24u) != 0x80073344u)
            return false;
        path = "TIM/ZOIDCARD.TIM";
        page_size = 0x5800u;
        archive_size = 276u * page_size;
    } else if (caller == 0x8005DC1Cu && cpu->gpr[4] == 0x8001F060u) {
        // Battle setup requests entry 81 just after roster confirmation.
        if (!psx_ram_resolve(sp, 0x34u, nullptr) || cpu->read_word(sp + 0x30u) != 0x80071D94u ||
            cpu->gpr[6] != 81u * 0x1800u) return false;
        path = "TIM/ZU.TIM";
        page_size = 0x1800u;
        archive_size = 82u * page_size;
    } else {
        return false;
    }

    const uint32_t offset = cpu->gpr[6];
    if (cpu->gpr[7] != page_size || offset % page_size || offset > archive_size - page_size ||
        !psx_ram_resolve(target, page_size, nullptr)) return false;

    static std::vector<uint8_t> card_cache;
    static std::vector<uint8_t> unit_cache;
    std::vector<uint8_t>& archive = (page_size == 0x5800u) ? card_cache : unit_cache;
    if (archive.size() != archive_size) {
        std::vector<uint8_t> loaded(archive_size);
        uint32_t size = 0;
        if (!psx_mod_read_disc_file(path, loaded.data(), archive_size, &size) || size != archive_size)
            return false;
        archive = std::move(loaded);
    }

    const uint8_t* page = archive.data() + offset;
    for (uint32_t i = 0; i < page_size; i += 4) {
        uint32_t word = static_cast<uint32_t>(page[i]) |
                        (static_cast<uint32_t>(page[i + 1]) << 8) |
                        (static_cast<uint32_t>(page[i + 2]) << 16) |
                        (static_cast<uint32_t>(page[i + 3]) << 24);
        psx_host_write_word(target + i, word);
    }
    // The stock reader returns zero after a successful synchronous transfer.
    cpu->gpr[2] = 0;
    cpu->pc = cpu->gpr[31];
    const char* capture = std::getenv("PSX_XLATE_CAPTURE");
    if (capture && capture[0] == '1')
        std::fprintf(stderr, "[xlate] read combat artwork page %u from %s\n",
                     offset / page_size, path);
    return true;
}
}

extern "C" void __wrap_func_8005B2A8(CPUState* cpu) {
    if (!read_combat_art(cpu)) __real_func_8005B2A8(cpu);
}
