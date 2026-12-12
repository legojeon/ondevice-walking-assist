#!/usr/bin/env python3
"""Rubik Pi 보행 보조 파이프라인. 기본은 CLI 출력([SLM]/[CPU])만, --demo 를 주면 웹 시각화를 함께 켭니다."""
import argparse
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--config', type=Path, default=ROOT / 'configs/pipeline.json', help='설정 JSON')
    ap.add_argument('--demo', action='store_true', help='PC 브라우저 시각화 켜기 (기본 꺼짐)')
    ap.add_argument('--port', type=int, help='시각화 포트 (기본 8991)')
    ap.add_argument('--fps', type=int, choices=range(1, 15), metavar='1..14', help='시각화 최대 FPS')
    ap.add_argument('--duration', type=float, help='실행 시간(초). 생략하면 Ctrl+C 까지')
    ap.add_argument('--no-radar', action='store_true', help='레이더 끄기')
    ap.add_argument('--ffnet', action='store_true', help='FFNet 분할 모델 켜기 (기본 꺼짐)')
    args = ap.parse_args()

    overrides = {
        'visualization.enabled': args.demo,
        'visualization.port': args.port,
        'visualization.fps': args.fps,
        'run.duration_s': args.duration,
        'radar.enabled': False if args.no_radar else None,
        'npu.use_ffnet': True if args.ffnet else None,
    }
    program = ROOT / 'build/rpm_pipeline'
    if not os.access(program, os.X_OK):
        ap.exit(1, f'{program} 가 없습니다. cmake -S . -B build -G Ninja && cmake --build build -j4\n')
    argv = [str(program), str(args.config.resolve())]
    argv += [f'{k}={json.dumps(v)}' for k, v in overrides.items() if v is not None]
    os.chdir(ROOT)  # 모델·뷰어 경로는 프로젝트 루트 기준
    os.execv(program, argv)


if __name__ == '__main__':
    main()
