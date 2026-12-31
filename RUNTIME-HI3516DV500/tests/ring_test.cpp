#include "BoundedRing.h"

#include <atomic>
#include <cassert>
#include <thread>

using easyaiot::hisi::BoundedRing;

int main() {
    BoundedRing<int> ring(3);
    for (int value = 1; value <= 3; ++value) {
        bool dropped = false;
        assert(ring.pushDropOldest(value, &dropped));
        assert(!dropped);
    }
    bool dropped = false;
    assert(ring.pushDropOldest(4, &dropped));
    assert(dropped);
    int value = 0;
    assert(ring.pop(value));
    assert(value == 2);
    int burst = 0;
    std::atomic<bool> stop{false};
    std::thread producer([&] {
        for (int i = 0; i < 10000; ++i) {
            ring.pushDropOldest(i);
            ++burst;
        }
        stop.store(true);
    });
    while (!stop.load() || ring.size() > 0) {
        if (ring.pop(value)) {
            assert(value >= 0);
        }
    }
    producer.join();
    assert(burst == 10000);
    ring.close();
    assert(!ring.pushDropOldest(5));
    while (ring.pop(value)) {}
    assert(!ring.pop(value));
    return 0;
}
