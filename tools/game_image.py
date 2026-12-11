"""Read and patch the NPJH50747 ISO filesystem and archive extents."""

from dataclasses import dataclass, replace
from pathlib import Path, PurePosixPath
import shutil
import struct


SECTOR = 2048
UMD_CAPACITY = 1_800_000_000
EBOOT = "PSP_GAME/SYSDIR/EBOOT.BIN"
MESSAGE = "PSP_GAME/USRDIR/WP7MSG.DAT"
ARCHIVE_HEADER = "PSP_GAME/USRDIR/DATA.UNH"
ARCHIVE_DATA = "PSP_GAME/USRDIR/DATA.UNB"
ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class File:
    path: str
    lba: int
    size: int
    directory_record: int

    @property
    def offset(self):
        return self.lba * SECTOR


class Disc:
    def __init__(self, path):
        self.path = Path(path)
        self.size = self.path.stat().st_size
        self.files = {}
        self.extents = {16 * SECTOR, 17 * SECTOR, self.size}
        with self.path.open("rb") as image:
            image.seek(16 * SECTOR)
            descriptor = image.read(SECTOR)
            if descriptor[:7] != b"\x01CD001\x01" or descriptor[128:132] != b"\0\x08\x08\0":
                raise ValueError("Expected an ISO 9660 primary descriptor and 2048-byte sectors")
            self.volume_sectors = (struct.unpack_from("<I", descriptor, 80)[0],
                                   struct.unpack_from(">I", descriptor, 84)[0])
            self.single_descriptor = image.read(7) == b"\xffCD001\x01"
            for position, encoding in [(140, "<I"), (144, "<I"), (148, ">I"), (152, ">I")]:
                lba, = struct.unpack_from(encoding, descriptor, position)
                if lba:
                    self.extents.add(lba * SECTOR)
            self._walk(image, descriptor[156:], "")

    def _walk(self, image, directory, prefix):
        lba, size = struct.unpack_from("<I4xI", directory, 2)
        location = lba * SECTOR
        self.extents.add(location)
        if location + size > self.size:
            raise ValueError("Directory extends past the end of the image")
        image.seek(location)
        entries = image.read(size)
        cursor = 0
        while cursor < size:
            length = entries[cursor]
            if length == 0:
                cursor = (cursor // SECTOR + 1) * SECTOR
                continue
            record = entries[cursor:cursor + length]
            record_location = location + cursor
            cursor += length
            name = record[33:33 + record[32]]
            if name in (b"\x00", b"\x01"):
                continue
            name = name.decode("ascii").split(";")[0]
            if len(PurePosixPath(name).parts) != 1 or name in ("", ".", "..") or "\\" in name:
                raise ValueError(f"Invalid ISO member name {name!r}")
            path = prefix + name
            file_lba, file_size = struct.unpack_from("<I4xI", record, 2)
            if record[25] & 2:
                self._walk(image, record, path + "/")
                continue
            if file_lba * SECTOR + file_size > self.size or record[25] & 128 or path in self.files:
                raise ValueError(f"Unsupported or invalid extent for {path}")
            self.files[path] = File(path, file_lba, file_size, record_location)
            self.extents.add(file_lba * SECTOR)

    def read(self, path, start=0, size=None):
        entry = self.files[path]
        if size is None:
            size = entry.size - start
        if not 0 <= start <= start + size <= entry.size:
            raise ValueError(f"Read outside {path}")
        with self.path.open("rb") as image:
            image.seek(entry.offset + start)
            return image.read(size)

    def replacement_plan(self, replacements, *, append_message=False):
        plan = []
        for path, blob in replacements.items():
            file = self.files[path]
            if sum(other.offset == file.offset for other in self.files.values()) != 1:
                raise ValueError(f"{path} shares its extent with another file")
            capacity = min(offset for offset in self.extents if offset > file.offset) - file.offset
            if len(blob) > capacity:
                if path != MESSAGE or not append_message:
                    raise ValueError(f"{path} needs {len(blob)} bytes but only {capacity} are available")
                sectors, partial = divmod(self.size, SECTOR)
                if partial or self.volume_sectors != (sectors, sectors) or not self.single_descriptor:
                    raise ValueError("Appending WP7MSG requires a single ISO 9660 volume with no trailing data")
                added_sectors = (len(blob) + SECTOR - 1) // SECTOR
                if (sectors + added_sectors) * SECTOR > UMD_CAPACITY:
                    raise ValueError("Expanded image exceeds the dual-layer UMD capacity")
                file = replace(file, lba=sectors)
            plan.append((file, blob))
        return plan

    def build(self, output, replacements, member_patches=(), *, append_message=False):
        output = Path(output)
        plan = self.replacement_plan(replacements, append_message=append_message)
        patches = []
        for path, offset, data in member_patches:
            entry = self.files[path]
            if path in replacements or not 0 <= offset < offset + len(data) <= entry.size:
                raise ValueError(f"Invalid in-place patch in {path} at {offset:#x}")
            patches.append((entry.offset + offset, data))
        patches.sort(key=lambda patch: patch[0])
        if any(start + len(data) > following for (start, data), (following, _) in zip(patches, patches[1:])):
            raise ValueError("In-place ISO patches overlap")
        if output.exists() or output.resolve() == self.path.resolve():
            raise FileExistsError(output)
        partial = output.with_suffix(".partial")
        with self.path.open("rb") as source, partial.open("xb") as target:
            shutil.copyfileobj(source, target, 8 * 1024 * 1024)
            for entry, blob in plan:
                target.seek(entry.offset)
                target.write(blob)
                if entry.offset == self.size:
                    # Only WP7MSG may use the new final extent. The old data
                    # stays in place and other files keep their original LBAs.
                    padding = -len(blob) % SECTOR
                    target.write(bytes(padding))
                    sectors = (entry.offset + len(blob) + padding) // SECTOR
                    target.seek(16 * SECTOR + 80)
                    target.write(struct.pack("<I", sectors) + struct.pack(">I", sectors))
                    target.seek(entry.directory_record + 2)
                    target.write(struct.pack("<I", entry.lba) + struct.pack(">I", entry.lba))
                target.seek(entry.directory_record + 10)
                target.write(struct.pack("<I", len(blob)) + struct.pack(">I", len(blob)))
            for offset, data in patches:
                target.seek(offset)
                target.write(data)
        partial.rename(output)


def default_iso():
    return ROOT / "Winning Post 7 2013 (Japan) (v1.02).iso"
