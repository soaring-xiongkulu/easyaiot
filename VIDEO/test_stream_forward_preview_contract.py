"""Contract tests for stream-forward heartbeat preview wiring."""

from pathlib import Path
import unittest


REPO_ROOT = Path(__file__).resolve().parent.parent


class StreamForwardPreviewContractTest(unittest.TestCase):
    def test_heartbeat_drawer_uses_shared_task_stream_resolution(self):
        source = (
            REPO_ROOT
            / 'WEB/src/views/camera/components/StreamForward/ServiceManageDrawer.vue'
        ).read_text(encoding='utf-8')
        self.assertIn('buildTaskStreamDialogRecord(stream, false)', source)
        self.assertIn('await ensureDirectRtspPlayReady(record.device_id)', source)
        self.assertIn('getStreamForwardTaskStreams(taskInfo.value.id)', source)
        self.assertNotIn('const convertRtmpToHttp =', source)

    def test_drawer_player_can_raise_modal_above_drawer(self):
        drawer_source = (
            REPO_ROOT
            / 'WEB/src/views/camera/components/StreamForward/ServiceManageDrawer.vue'
        ).read_text(encoding='utf-8')
        player_source = (
            REPO_ROOT / 'WEB/src/components/VideoPlayer/DialogPlayer.vue'
        ).read_text(encoding='utf-8')
        self.assertIn('<DialogPlayer :zIndex="20000"', drawer_source)
        self.assertIn('defineProps<{ zIndex?: number }>()', player_source)
        self.assertIn(':zIndex="props.zIndex"', player_source)


if __name__ == '__main__':
    unittest.main()
