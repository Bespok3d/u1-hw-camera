"""A snapshot asked for after the camera sat unwatched shows that moment, not an old picture.

While nobody reads, the capture loop takes one frame per idle wait, so the camera's queue fills with
frames up to a few seconds old and the next snapshot got the oldest of them. The capture now hands
the whole queue back after each idle wait, so the next frame it reads was taken after the wake.

The capture header needs Linux camera headers, so these pin the rule to the places that need it.
"""

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CAPTURE_HEADER = (
    REPO_ROOT / "src/v4l2-mpp/common/capture-common/v4l2_capture.h"
).read_text(encoding="utf-8")
USB_CAPTURE = (
    REPO_ROOT / "src/v4l2-mpp/apps/capture-v4l2-jpeg-mpp/main.c"
).read_text(encoding="utf-8")
BUILT_IN_CAPTURE = (
    REPO_ROOT / "src/v4l2-mpp/apps/capture-v4l2-raw-mpp/main.c"
).read_text(encoding="utf-8")

IDLE_WAIT = r"sock_wait_fds\(socks, idle_ms\);\s*"


def test_the_capture_can_drop_every_queued_frame() -> None:
    drop_rule = re.search(
        r"static int v4l2_capture_drop_queued_frames\(v4l2_capture_t \*ctx\)\s*\{(.*?)\n\}",
        CAPTURE_HEADER,
        re.DOTALL,
    )
    assert drop_rule, "the capture header lost the rule that empties the camera queue"
    drop_body = drop_rule.group(1)
    assert "v4l2_capture_read_frame(ctx, &queued_buffer, planes)) > 0)" in drop_body, (
        "the drain must stop once the camera has no finished frame left"
    )
    assert "v4l2_capture_release_frame(ctx, &queued_buffer)" in drop_body
    assert "return dequeue_result;" in drop_body


def test_the_usb_capture_drops_old_frames_after_each_idle_wait() -> None:
    assert re.search(
        IDLE_WAIT + r"if \(v4l2_capture_drop_queued_frames\(&v4l2\) < 0\)\s*goto error_stop;",
        USB_CAPTURE,
    )


def test_the_built_in_capture_drops_old_frames_only_when_it_owns_the_camera() -> None:
    assert re.search(
        IDLE_WAIT
        + r"if \(!frame_sock && v4l2_capture_drop_queued_frames\(&v4l2\) < 0\)\s*goto error_stop;",
        BUILT_IN_CAPTURE,
    )
