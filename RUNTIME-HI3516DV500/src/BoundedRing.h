#pragma once

#include <condition_variable>
#include <cstddef>
#include <deque>
#include <mutex>

namespace easyaiot::hisi {

template <typename T>
class BoundedRing {
public:
    explicit BoundedRing(std::size_t capacity) : capacity_(capacity ? capacity : 1) {}

    bool pushDropOldest(T value, bool* dropped = nullptr) {
        std::unique_lock<std::mutex> lock(mutex_);
        if (closed_) return false;
        bool didDrop = false;
        while (queue_.size() >= capacity_) {
            queue_.pop_front();
            didDrop = true;
        }
        queue_.push_back(std::move(value));
        if (dropped) *dropped = didDrop;
        lock.unlock();
        notEmpty_.notify_one();
        return true;
    }

    bool push(T value) {
        std::unique_lock<std::mutex> lock(mutex_);
        notFull_.wait(lock, [this] { return closed_ || queue_.size() < capacity_; });
        if (closed_) return false;
        queue_.push_back(std::move(value));
        lock.unlock();
        notEmpty_.notify_one();
        return true;
    }

    bool pop(T& out) {
        std::unique_lock<std::mutex> lock(mutex_);
        notEmpty_.wait(lock, [this] { return closed_ || !queue_.empty(); });
        if (queue_.empty()) return false;
        out = std::move(queue_.front());
        queue_.pop_front();
        lock.unlock();
        notFull_.notify_one();
        return true;
    }

    void close() {
        {
            std::lock_guard<std::mutex> lock(mutex_);
            closed_ = true;
        }
        notEmpty_.notify_all();
        notFull_.notify_all();
    }

    std::size_t size() const {
        std::lock_guard<std::mutex> lock(mutex_);
        return queue_.size();
    }

private:
    std::size_t capacity_;
    mutable std::mutex mutex_;
    std::condition_variable notEmpty_;
    std::condition_variable notFull_;
    std::deque<T> queue_;
    bool closed_ = false;
};

}  // namespace easyaiot::hisi
