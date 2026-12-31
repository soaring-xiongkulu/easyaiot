#include "capture/ZipStore.h"

#include <cstring>
#include <ctime>
#include <vector>

namespace runtime {
namespace capture {
namespace {

uint32_t crcTable[256];
bool crcReady = false;

void ensureCrcTable() {
    if (crcReady) {
        return;
    }
    for (uint32_t i = 0; i < 256; ++i) {
        uint32_t value = i;
        for (int bit = 0; bit < 8; ++bit) {
            value = (value & 1u) ? (0xEDB88320u ^ (value >> 1)) : (value >> 1);
        }
        crcTable[i] = value;
    }
    crcReady = true;
}

uint32_t crcUpdate(uint32_t crc, const uint8_t* data, size_t len) {
    ensureCrcTable();
    uint32_t value = crc;
    for (size_t i = 0; i < len; ++i) {
        value = crcTable[(value ^ data[i]) & 0xffu] ^ (value >> 8);
    }
    return value;
}

void dosTimestamp(uint32_t& dosTime, uint32_t& dosDate) {
    std::time_t now = std::time(nullptr);
    std::tm tm{};
    localtime_r(&now, &tm);
    dosTime = static_cast<uint32_t>((tm.tm_hour << 11) | (tm.tm_min << 5) | (tm.tm_sec / 2));
    dosDate = static_cast<uint32_t>(((tm.tm_year + 1900 - 1980) << 9) | ((tm.tm_mon + 1) << 5) | tm.tm_mday);
}

}  // namespace

ZipStoreWriter::~ZipStoreWriter() {
    if (fp_) {
        std::fclose(fp_);
        fp_ = nullptr;
        std::remove(tmpPath_.c_str());
    }
}

bool ZipStoreWriter::open(const std::string& tmpPath) {
    abort();
    tmpPath_ = tmpPath;
    fp_ = std::fopen(tmpPath.c_str(), "wb");
    offset_ = 0;
    entries_.clear();
    return fp_ != nullptr;
}

void ZipStoreWriter::abort() {
    if (fp_) {
        std::fclose(fp_);
        fp_ = nullptr;
        std::remove(tmpPath_.c_str());
    }
    entries_.clear();
    offset_ = 0;
}

bool ZipStoreWriter::writeRaw(const void* data, size_t len) {
    if (!fp_) {
        return false;
    }
    if (len == 0) {
        return true;
    }
    size_t written = std::fwrite(data, 1, len, fp_);
    if (written != len) {
        return false;
    }
    offset_ += len;
    return true;
}

bool ZipStoreWriter::writeU16(uint16_t value) {
    uint8_t buffer[2] = {static_cast<uint8_t>(value & 0xff),
                         static_cast<uint8_t>((value >> 8) & 0xff)};
    return writeRaw(buffer, sizeof(buffer));
}

bool ZipStoreWriter::writeU32(uint32_t value) {
    uint8_t buffer[4] = {static_cast<uint8_t>(value & 0xff),
                         static_cast<uint8_t>((value >> 8) & 0xff),
                         static_cast<uint8_t>((value >> 16) & 0xff),
                         static_cast<uint8_t>((value >> 24) & 0xff)};
    return writeRaw(buffer, sizeof(buffer));
}

bool ZipStoreWriter::addFile(const std::string& memberName, const std::string& sourcePath) {
    if (!fp_) {
        return false;
    }
    FILE* src = std::fopen(sourcePath.c_str(), "rb");
    if (!src) {
        return false;
    }
    uint64_t size = 0;
    uint32_t crc = 0xFFFFFFFFu;
    std::vector<uint8_t> buffer(64 * 1024);
    size_t read = 0;
    while ((read = std::fread(buffer.data(), 1, buffer.size(), src)) > 0) {
        crc = crcUpdate(crc, buffer.data(), read);
        size += read;
    }
    std::fclose(src);
    crc ^= 0xFFFFFFFFu;

    Entry entry;
    entry.name = memberName;
    entry.crc = crc;
    entry.size = size;
    entry.offset = offset_;
    dosTimestamp(entry.dosTime, entry.dosDate);

    // local file header
    if (!writeU32(0x04034b50) || !writeU16(20) || !writeU16(0) || !writeU16(0) ||
        !writeU16(entry.dosTime) || !writeU16(static_cast<uint16_t>(entry.dosDate)) ||
        !writeU32(crc) || !writeU32(static_cast<uint32_t>(size)) ||
        !writeU32(static_cast<uint32_t>(size)) ||
        !writeU16(static_cast<uint16_t>(entry.name.size())) || !writeU16(0)) {
        return false;
    }
    if (!writeRaw(entry.name.data(), entry.name.size())) {
        return false;
    }

    src = std::fopen(sourcePath.c_str(), "rb");
    if (!src) {
        return false;
    }
    uint64_t copied = 0;
    while ((read = std::fread(buffer.data(), 1, buffer.size(), src)) > 0) {
        if (!writeRaw(buffer.data(), read)) {
            std::fclose(src);
            return false;
        }
        copied += read;
    }
    std::fclose(src);
    if (copied != size) {
        return false;
    }
    entries_.push_back(entry);
    return true;
}

bool ZipStoreWriter::finish(const std::string& finalPath) {
    if (!fp_) {
        return false;
    }
    uint64_t centralStart = offset_;
    for (const auto& entry : entries_) {
        if (!writeU32(0x02014b50) || !writeU16(20) || !writeU16(20) || !writeU16(0) ||
            !writeU16(0) || !writeU16(entry.dosTime) ||
            !writeU16(static_cast<uint16_t>(entry.dosDate)) ||
            !writeU32(entry.crc) || !writeU32(static_cast<uint32_t>(entry.size)) ||
            !writeU32(static_cast<uint32_t>(entry.size)) ||
            !writeU16(static_cast<uint16_t>(entry.name.size())) || !writeU16(0) ||
            !writeU16(0) || !writeU16(0) || !writeU16(0) || !writeU32(0) ||
            !writeU32(static_cast<uint32_t>(entry.offset))) {
            abort();
            return false;
        }
        if (!writeRaw(entry.name.data(), entry.name.size())) {
            abort();
            return false;
        }
    }
    uint64_t centralSize = offset_ - centralStart;
    if (!writeU32(0x06054b50) || !writeU16(0) || !writeU16(0) ||
        !writeU16(static_cast<uint16_t>(entries_.size())) ||
        !writeU16(static_cast<uint16_t>(entries_.size())) ||
        !writeU32(static_cast<uint32_t>(centralSize)) ||
        !writeU32(static_cast<uint32_t>(centralStart)) || !writeU16(0)) {
        abort();
        return false;
    }
    if (std::fflush(fp_) != 0) {
        abort();
        return false;
    }
    std::fclose(fp_);
    fp_ = nullptr;
    if (std::rename(tmpPath_.c_str(), finalPath.c_str()) != 0) {
        std::remove(tmpPath_.c_str());
        return false;
    }
    tmpPath_.clear();
    return true;
}

}  // namespace capture
}  // namespace runtime