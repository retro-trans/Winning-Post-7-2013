"""Sample PSP movies for local text review."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import shutil
import struct
import subprocess

from game_image import Disc, ROOT, default_iso


def psmf_structure(data):
    """Count the streams in a stock PSMF, including private packets."""
    pack_size = 2048
    pack_prefix = b"\x00\x00\x01\xba"
    packet_prefix = b"\x00\x00\x01"
    if len(data) < pack_size or data[:4] != b"PSMF":
        raise ValueError("Expected a PSMF header")
    start, size = struct.unpack_from(">II", data, 8)
    if start < pack_size or start % pack_size or size % pack_size or start + size > len(data):
        raise ValueError("Invalid PSMF stream extent")
    packet_counts = Counter()
    private_packets = sha256()
    private_bytes = 0
    for pack in range(start, start + size, pack_size):
        end = pack + pack_size
        if data[pack:pack + 4] != pack_prefix:
            raise ValueError(f"Missing program-stream pack at {pack:#x}")
        cursor = pack + 14 + (data[pack + 13] & 7)
        while cursor < end:
            if cursor + 4 > end or data[cursor:cursor + 3] != packet_prefix:
                raise ValueError(f"Missing packet start at {cursor:#x}")
            stream = data[cursor + 3]
            if stream == 0xB9:
                next_packet = cursor + 4
            else:
                if cursor + 6 > end:
                    raise ValueError(f"Truncated packet header at {cursor:#x}")
                length, = struct.unpack_from(">H", data, cursor + 4)
                next_packet = cursor + 6 + length
                if next_packet > end:
                    raise ValueError(f"Packet crosses the pack boundary at {cursor:#x}")
            if stream == 0xBD:
                private_packets.update(data[cursor:next_packet])
                private_bytes += next_packet - cursor
            packet_counts[stream] += 1
            cursor = next_packet
    return {
        "stream_offset": start,
        "stream_bytes": size,
        "pack_count": size // pack_size,
        "packet_counts_by_stream_id": {f"{key:02x}": value for key, value in sorted(packet_counts.items())},
        "private_stream_1_packet_bytes": private_bytes,
        "private_stream_1_packet_sha256": private_packets.hexdigest() if private_bytes else None,
    }


def time_index(source, frame_step):
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_frames", "-show_streams",
         "-show_entries", "frame=best_effort_timestamp:stream=time_base,width,height",
         "-of", "json", str(source)],
        check=True, capture_output=True, text=True, encoding="utf-8",
    )
    metadata = json.loads(result.stdout)
    stream, = metadata["streams"]
    timestamps = [frame["best_effort_timestamp"] for frame in metadata["frames"]]
    if not timestamps or any(first >= second for first, second in zip(timestamps, timestamps[1:])):
        raise ValueError(f"Unexpected decoded video timestamps in {source.name}")
    time_base = Fraction(stream["time_base"])
    return {
        "movie": source.name,
        "width": stream["width"], "height": stream["height"], "time_base": str(time_base),
        "source_frames": len(timestamps),
        "frames": [
            {"file": f"{source.stem}-{sample_number:05d}.png", "frame": index,
             "pts": timestamps[index], "seconds": float((timestamps[index] - timestamps[0]) * time_base)}
            for sample_number, index in enumerate(range(0, len(timestamps), frame_step), 1)
        ],
    }


def sample(disc, member, movies, frames, interval, frame_step=None):
    name = PurePosixPath(member).name
    source = movies / name
    data = disc.read(member)
    source.write_bytes(data)
    filter_expression = f"select=not(mod(n\\,{frame_step}))" if frame_step else f"fps=1/{interval}"
    timing = time_index(source, frame_step) if frame_step else None
    if timing is not None:
        timing["psmf"] = psmf_structure(data)
    result = subprocess.run(
        ["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-i", str(source),
         "-an", "-vf", filter_expression, "-fps_mode", "vfr", "-threads", "1",
         str(frames / f"{source.stem}-%05d.png")],
        check=False, capture_output=True, text=True, errors="replace",
    )
    if result.returncode:
        raise ValueError(f"{name}: {result.stderr.strip()}")
    written = {file.name for file in frames.glob(f"{source.stem}-*.png")}
    if timing:
        expected = {frame["file"] for frame in timing["frames"]}
        if written != expected:
            raise ValueError(f"{name}: exported PNGs differ from the decoded frame index")
        (frames / f"{source.stem}-frames.json").write_text(json.dumps(timing, indent=2) + "\n", encoding="utf-8")
    return name, len(written)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--iso", type=Path, default=default_iso())
    sampling = cli.add_mutually_exclusive_group()
    sampling.add_argument("--interval", type=int, default=1, help="Seconds between frames")
    sampling.add_argument("--frame-step", type=int, help="Export every N decoded frames with a timestamp index")
    cli.add_argument("--movie", action="append", help="Sample only this PMF filename or ISO path, repeatable")
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    if args.interval < 1 or args.frame_step is not None and args.frame_step < 1:
        cli.error("The sampling interval must be positive")
    disc = Disc(args.iso)
    members = [name for name in disc.files if name.endswith(".PMF")]
    if args.movie:
        selected = []
        for item in args.movie:
            matches = [path for path in members if item.upper() in (path, PurePosixPath(path).name)]
            if len(matches) != 1:
                cli.error(f"Expected one movie matching {item!r}")
            selected.append(matches[0])
        members = list(dict.fromkeys(selected))
    mode = f"{args.frame_step} decoded frames" if args.frame_step else f"{args.interval} second(s)"
    print(f"{len(members)} movies, sampled every {mode}.", flush=True)
    if not args.write:
        return
    if not shutil.which("ffmpeg"):
        cli.error("ffmpeg must be on PATH")
    if args.frame_step and not shutil.which("ffprobe"):
        cli.error("ffprobe must be on PATH for frame indexes")
    movies = ROOT / "work/source/movies"
    suffix = f"{args.frame_step}f" if args.frame_step else f"{args.interval}s"
    frames = ROOT / f"work/source/movie-frames-{suffix}"
    movies.mkdir(parents=True, exist_ok=True)
    frames.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as executor:
        futures = [executor.submit(sample, disc, member, movies, frames, args.interval, args.frame_step)
                   for member in members]
        total = 0
        for future in futures:
            name, count = future.result()
            total += count
            print(f"{name}: {count} frames", flush=True)
    print(f"{total} sampled frames at {frames}.")


if __name__ == "__main__":
    main()
