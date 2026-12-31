#ifndef RUNTIME_CAPTURE_ZIP_STORE_H
#define RUNTIME_CAPTURE_ZIP_STORE_H

#include <cstdint>
#include <cstdio>
#include <string>
#include <vector>

namespace runtime {
namespace capture {

/**
 * 极简 zip 写入器：仅 STORED（不压缩）。
 * JPEG 再压缩只省 2~5% 体积，却要多花 CPU，因此固定 store。
 * finish() 写中央目录并原子改名为最终文件，避免上传器读到半个包。
 */
class ZipStoreWriter {
public:
    ~ZipStoreWriter();

    bool open(const std::string& tmpPath);
    bool addFile(const std::string& memberName, const std::string& sourcePath);
    bool finish(const std::string& finalPath);
    void abort();

    size_t entryCount() const { return entries_.size(); }
    uint64_t totalBytes() const { return offset_; }

private:
    struct Entry {
        std::string name;
        uint32_t crc{0};
        uint32_t dosTime{0};
        uint32_t dosDate{0};
        uint64_t size{0};
        uint64_t offset{0};
    };

    bool writeRaw(const void* data, size_t len);
    bool writeU16(uint16_t value);
    bool writeU32(uint32_t value);

    FILE* fp_{nullptr};
    std::vector<Entry> entries_;
    uint64_t offset_{0};
    std::string tmpPath_;
};

}  // namespace capture
}  // namespace runtime

#endif  // RUNTIME_CAPTURE_ZIP_STORE_H