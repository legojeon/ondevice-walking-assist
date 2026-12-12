"""Dedicated child process for the optional full UART track records."""
import json
import signal
import sys
from time import monotonic_ns

from fusion import Track
from radar import existing_parser, track_records


def main(root, device, profile):
    uart = existing_parser(root)

    # The existing FrameStream resolves plot_data in its own module. Override
    # only in this child to retain the otherwise discarded acceleration fields.
    def fusion_data(number, tlvs):
        arrived = monotonic_ns()
        rows = []
        for record in track_records(tlvs, uart):
            track = Track.from_record(record)
            if track is None:
                continue
            rows.append([track.id, *track.position, *(track.velocity or (None,) * 3),
                         *(track.acceleration or (None,) * 3)])
        return {'frame': number, 'observed_ns': arrived, 'tracks': rows}

    uart.plot_data = fusion_data
    signal.signal(signal.SIGTERM, uart.interrupt)
    try:
        uart.stream_uart(device, 0, profile=profile)
    except (KeyboardInterrupt, BrokenPipeError):
        return 0
    except (RuntimeError, OSError) as error:
        print(f'UART: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(*sys.argv[1:]))
