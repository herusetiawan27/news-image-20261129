// main.ts — entry for make.fun competition "news-image-20261129"
// ("Sum up 29 November's world news in one image").
//
// What this program does with the front page in entry.png
// ("THE WORLD TODAY", Sunday 29 November 2026):
//
//   - read it from the bot directory (MAKEFUN_BOT_DIR, or /bot),
//   - prove it is a whole PNG the gate will accept: right magic bytes,
//     at most 1 MiB, and a valid CRC-32 on every chunk, ending in IEND,
//   - copy it unchanged to MAKEFUN_OUTPUT_DIR/entry.png (or /output),
//   - read the copy back and require it to match byte for byte,
//   - print the size, dimensions and SHA-256 of what it wrote.
//
// A failed check prints to stderr and exits 1; nothing is written then.
//
// makefun anchor 4890b545e838746d642988ff8ac5de43688476fd round 34383260

import { createHash } from "node:crypto";
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const MAX_BYTES = 1_048_576; // the gate's 1 MiB cap on the entry image
const MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

const sourceDir = process.env.MAKEFUN_BOT_DIR ?? "/bot";
const targetDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const sourceFile = join(sourceDir, "entry.png");
const targetFile = join(targetDir, "entry.png");

function fail(reason: string): never {
  console.error(`entry error: ${reason}`);
  process.exit(1);
}

// CRC-32, table driven, over bytes [from, to) of the buffer.
const table = new Uint32Array(256);
for (let value = 0; value < 256; value++) {
  let entry = value;
  for (let bit = 0; bit < 8; bit++) {
    entry = entry & 1 ? 0xedb88320 ^ (entry >>> 1) : entry >>> 1;
  }
  table[value] = entry >>> 0;
}

function checksum(data: Buffer, from: number, to: number): number {
  let crc = 0xffffffff;
  for (let at = from; at < to; at++) {
    crc = table[(crc ^ data[at]) & 0xff] ^ (crc >>> 8);
  }
  return (crc ^ 0xffffffff) >>> 0;
}

interface PngInfo {
  width: number;
  height: number;
}

// Walk the chunk stream and confirm the file is a complete PNG.
// Returns the dimensions from IHDR; throws (via fail) on any defect.
function inspect(data: Buffer): PngInfo {
  if (data.length === 0) fail("entry image is empty");
  if (data.length > MAX_BYTES) {
    fail(`entry image is ${data.length} bytes, over the 1 MiB cap`);
  }
  if (!data.subarray(0, MAGIC.length).equals(MAGIC)) {
    fail("entry image lacks the PNG signature");
  }

  // Chunks are: 4-byte length, 4-byte type, data, 4-byte CRC.
  // The walk must consume the file exactly, and see an IEND chunk.
  let cursor = MAGIC.length;
  let closed = false;
  const info: PngInfo = { width: 0, height: 0 };
  while (cursor < data.length) {
    if (cursor + 12 > data.length) {
      fail(`chunk header runs past end of file at ${cursor}`);
    }
    const size = data.readUInt32BE(cursor);
    const kind = data.toString("ascii", cursor + 4, cursor + 8);
    const bodyEnd = cursor + 8 + size;
    if (bodyEnd + 4 > data.length) fail(`chunk ${kind} runs past end of file`);
    if (checksum(data, cursor + 4, bodyEnd) !== data.readUInt32BE(bodyEnd)) {
      fail(`chunk ${kind} has a bad CRC-32`);
    }
    if (kind === "IHDR") {
      info.width = data.readUInt32BE(cursor + 8);
      info.height = data.readUInt32BE(cursor + 12);
    }
    if (kind === "IEND") closed = true;
    cursor = bodyEnd + 4;
  }
  if (cursor !== data.length) fail("trailing bytes after the last PNG chunk");
  if (!closed) fail("no IEND chunk: the PNG is truncated");
  if (info.width === 0 || info.height === 0) {
    fail("IHDR reports a zero dimension");
  }
  if (info.width > 1024 || info.height > 1024) {
    fail(`image is ${info.width}x${info.height}, over the 1024x1024 cap`);
  }
  return info;
}

if (!existsSync(sourceFile)) fail(`no entry image at ${sourceFile}`);
const bytes = readFileSync(sourceFile);
const info = inspect(bytes);

mkdirSync(targetDir, { recursive: true });
writeFileSync(targetFile, bytes);

const written = readFileSync(targetFile);
if (!written.equals(bytes)) fail("the written copy differs from the source image");

// SHA-256 of the image, so a run's output can be matched against the
// file in the repository without comparing bytes by eye.
const fingerprint = createHash("sha256").update(bytes).digest("hex");
console.log(`entry image: ${sourceFile}`);
console.log(`size: ${bytes.length} bytes, ${info.width}x${info.height}`);
console.log(`sha256: ${fingerprint}`);
console.log(`written to: ${targetFile} (byte-identical)`);
