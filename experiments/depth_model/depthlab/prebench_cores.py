"""전처리 시간의 CPU 코어 의존성 확인: taskset -c 0-3|4-6|7 python3 prebench_cores.py MODEL..."""
import sys, time, numpy as np
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))
from common import QnnDepth, FRAMES, VIDEOS
fr = np.load(FRAMES / f'{VIDEOS[0]}.npy', mmap_mode='r')
for mid in sys.argv[1:]:
    m = QnnDepth(mid); xs = []
    for i in range(60):
        rgb = np.ascontiguousarray(fr[i]); t = time.perf_counter(); m.preprocess(rgb); xs.append((time.perf_counter() - t) * 1e3)
    print(mid, 'pre p50 %.2f ms' % np.median(xs[10:])); m.close()
