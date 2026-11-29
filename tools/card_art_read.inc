// Drawing a card immediately after battle dialogue can strand the guest in
// its CD polling loop. Use the mounted image for this one artwork request.
extern "C" void __real_func_8005B2A8(CPUState* cpu);

namespace {
bool read_drawn_card(CPUState* cpu) {
    constexpr uint32_t target = 0x80190000u;
    constexpr uint32_t page_size = 0x5800u;
    constexpr uint32_t archive_size = 276u * page_size;
    if (cpu->pc != 0 || cpu->gpr[31] != 0x8005DDC4u ||
        cpu->gpr[4] != 0x8001F088u || cpu->gpr[5] != target ||
        cpu->gpr[7] != page_size) return false;

    // The card image loader also serves the album. Check its saved return
    // address to distinguish the draw screen before touching the buffer.
    const uint32_t sp = cpu->gpr[29];
    const uint32_t offset = cpu->gpr[6];
    if (!psx_ram_resolve(sp, 0x28u, nullptr) || cpu->read_word(sp + 0x24u) != 0x80073344u ||
        offset % page_size || offset > archive_size - page_size ||
        !psx_ram_resolve(target, page_size, nullptr)) return false;

    std::vector<uint8_t> archive(archive_size);
    uint32_t size = 0;
    if (!psx_mod_read_disc_file("TIM/ZOIDCARD.TIM", archive.data(), archive_size, &size) ||
        size != archive_size) return false;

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
        std::fprintf(stderr, "[xlate] read draw artwork page %u from TIM/ZOIDCARD.TIM\n",
                     offset / page_size);
    return true;
}
}

extern "C" void __wrap_func_8005B2A8(CPUState* cpu) {
    if (!read_drawn_card(cpu)) __real_func_8005B2A8(cpu);
}
