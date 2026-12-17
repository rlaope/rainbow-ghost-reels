"""Compose the ghost-expressions demo: reuse ghost-kaltoe's caption renderer with this beat's lines."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ghost-kaltoe'))
import compose  # noqa: E402

compose.CAPS = [
    (0.15, 3.5, "칭찬 한 번 들었을 뿐인데…"),
    (3.6, 4.95, "아 진짜 왜 눈물이 나 ㅠㅠ"),
    (5.0, 99.0, "안 웃은 사람 0명"),
]

if __name__ == "__main__":
    compose.main(sys.argv[1], sys.argv[2], sys.argv[3])
