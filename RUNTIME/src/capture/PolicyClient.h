#ifndef RUNTIME_CAPTURE_POLICY_CLIENT_H
#define RUNTIME_CAPTURE_POLICY_CLIENT_H

#include <json/json.h>

#include <functional>
#include <map>
#include <string>
#include <vector>

#include "capture/CaptureTypes.h"

namespace runtime {
namespace capture {

struct TicketObject {
    std::string objectKey;
    long long bytes{0};
    std::string contentType;
};

/**
 * 控制面客户端（libcurl）：策略拉取、事件窗口轮询、上传凭证、限速 PUT。
 * 契约与 Python 版 SENTINEL/snap_capture/transport.py 完全一致。
 */
class PolicyClient {
public:
    PolicyClient(std::string baseUrl, int nodeId, std::string token);

    // 解析策略 JSON（云端响应 data，或本地缓存文件）；供 fetchPolicy 与本地缓存复用
    static bool parsePolicyJson(const Json::Value& data, CapturePolicy& out, std::string& error);

    bool fetchPolicy(CapturePolicy& out, std::string& error);
    bool fetchActiveEvents(std::vector<std::string>& deviceIds, std::string& error);
    bool requestTicket(const std::string& kind, const std::string& deviceId,
                       const std::vector<TicketObject>& objects,
                       std::map<std::string, std::string>& urls, std::string& error);
    bool complete(const Json::Value& payload, std::string& error);
    bool putFile(const std::string& uploadUrl, const std::string& path,
                 long bytesPerSecond, std::string& error,
                 const std::function<bool()>* shouldAbort = nullptr,
                 bool* aborted = nullptr);

private:
    bool getJson(const std::string& path, Json::Value& data, std::string& error);
    bool postJson(const std::string& path, const Json::Value& payload, Json::Value& data,
                  std::string& error);
    bool unwrap(const std::string& body, int httpStatus, const std::string& path,
                Json::Value& data, std::string& error) const;

    std::string baseUrl_;
    int nodeId_{0};
    std::string token_;
};

}  // namespace capture
}  // namespace runtime

#endif  // RUNTIME_CAPTURE_POLICY_CLIENT_H