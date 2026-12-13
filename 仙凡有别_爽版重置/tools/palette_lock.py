#!/usr/bin/env python3
"""后期锁色：Reinhard LAB 色彩迁移，把成片的色彩统计拉向原片母版（治色调/饱和度漂移）。
用法: python3 tools/palette_lock.py <输入图> <参考母版> <输出图> [strength 0-1 默认0.6]
"""
import sys
import cv2
import numpy as np


def reinhard_transfer(src_bgr, ref_bgr, strength=0.6):
    src = cv2.cvtColor(src_bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
    ref = cv2.cvtColor(ref_bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
    out = src.copy()
    for c in range(3):
        s_mean, s_std = src[:, :, c].mean(), src[:, :, c].std() + 1e-6
        r_mean, r_std = ref[:, :, c].mean(), ref[:, :, c].std() + 1e-6
        t = (src[:, :, c] - s_mean) / s_std * r_std + r_mean
        out[:, :, c] = src[:, :, c] * (1 - strength) + t * strength
    out = np.clip(out, 0, 255).astype(np.uint8)
    return cv2.cvtColor(out, cv2.COLOR_LAB2BGR)


if __name__ == "__main__":
    inp, ref, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    strength = float(sys.argv[4]) if len(sys.argv) > 4 else 0.6
    src = cv2.imread(inp)
    r = cv2.imread(ref)
    if src is None or r is None:
        sys.exit("input or reference unreadable")
    if src.shape[:2] != r.shape[:2]:
        r = cv2.resize(r, (src.shape[1], src.shape[0]))
    cv2.imwrite(outp, reinhard_transfer(src, r, strength), [cv2.IMWRITE_PNG_COMPRESSION, 3])
    print(f"palette-locked -> {outp} (strength={strength})")
