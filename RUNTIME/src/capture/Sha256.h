#ifndef RUNTIME_CAPTURE_SHA256_H
#define RUNTIME_CAPTURE_SHA256_H

#include <string>

namespace runtime {
namespace capture {

// 返回 64 位小写十六进制；文件不可读时返回空串
std::string sha256File(const std::string& path);

}  // namespace capture
}  // namespace runtime

#endif  // RUNTIME_CAPTURE_SHA256_H