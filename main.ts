// Entry program for the make.fun competition "news-image-20261129"
// ("Sum up 29 November's world news in one image").
//
// The entry image is the front page in entry.png ("THE WORLD TODAY",
// Sunday 29 November 2026). This program:
//
//   1. finds entry.png in the bot directory (MAKEFUN_BOT_DIR, else /bot),
//   2. checks it the way the gate will: PNG signature, at most 1 MiB,
//      every chunk's CRC-32 valid, the stream ending exactly at IEND,
//      and IHDR dimensions within the 1024x1024 cap,
//   3. copies it, untouched, to entry.png in the output directory
//      (MAKEFUN_OUTPUT_DIR, else /output),
//   4. reads the copy back and demands a byte-for-byte match, then
//      prints the size, dimensions and SHA-256 of what it wrote.
//
// Any failed check reports "entry error: ..." on stderr and exits 1
// before anything is written.
//
// makefun anchor 4890b545e838746d642988ff8ac5de43688476fd round 34383260

import { createHash } from "node:crypto";
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const LIMIT_BYTES = 1_048_576; // the gate caps the entry image at 1 MiB
const SIGNATURE = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];

const inDir = process.env.MAKEFUN_BOT_DIR ?? "/bot";
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const inFile = join(inDir, "entry.png");
const outFile = join(outDir, "entry.png");

// The CRC-32 lookup table, built once: for each byte value, eight
// rounds of the reflected polynomial division.
const CRC_TABLE: number[] = (() => {
  const rows: number[] = [];
  for (let byte = 0; byte < 256; byte++) {
    let cell = byte;
    for (let round = 0; round < 8; round++) {
      cell = cell & 1 ? 0xedb88320 ^ (cell >>> 1) : cell >>> 1;
    }
    rows.push(cell >>> 0);
  }
  return rows;
})();

// CRC-32 over data[start, end), in the form PNG chunk trailers store.
function crcOf(data: Buffer, start: number, end: number): number {
  let crc = 0xffffffff;
  for (let i = start; i < end; i++) {
    crc = CRC_TABLE[(crc ^ data[i]) & 0xff] ^ (crc >>> 8);
  }
  return (crc ^ 0xffffffff) >>> 0;
}

interface Scan {
  width: number;
  height: number;
}

// Walk the PNG chunk stream, verifying each chunk's CRC on the way.
// Returns the IHDR dimensions. Throws an Error describing the first
// defect found: a short file, a chunk overrunning the end, a bad CRC,
// trailing bytes, a missing IEND, or an out-of-cap dimension.
function scanPng(data: Buffer): Scan {
  if (data.length === 0) throw new Error("entry image is empty");
  if (data.length > LIMIT_BYTES) {
    throw new Error(`entry image is ${data.length} bytes, over the 1 MiB cap`);
  }
  const signed = SIGNATURE.every((b, i) => data[i] === b);
  if (!signed) throw new Error("entry image lacks the PNG signature");

  let at = SIGNATURE.length;
  let sawEnd = false;
  const found: Scan = { width: 0, height: 0 };
  while (at < data.length) {
    // A chunk is length(4) + type(4) + body(length) + CRC(4).
    if (at + 12 > data.length) {
      throw new Error(`chunk header runs past end of file at ${at}`);
    }
    const bodyLen = data.readUInt32BE(at);
    const kind = data.toString("ascii", at + 4, at + 8);
    const bodyEnd = at + 8 + bodyLen;
    if (bodyEnd + 4 > data.length) {
      throw new Error(`chunk ${kind} runs past end of file`);
    }
    if (crcOf(data, at + 4, bodyEnd) !== data.readUInt32BE(bodyEnd)) {
      throw new Error(`chunk ${kind} has a bad CRC-32`);
    }
    if (kind === "IHDR") {
      found.width = data.readUInt32BE(at + 8);
      found.height = data.readUInt32BE(at + 12);
    }
    if (kind === "IEND") sawEnd = true;
    at = bodyEnd + 4;
  }
  if (at !== data.length) {
    throw new Error("trailing bytes after the last PNG chunk");
  }
  if (!sawEnd) throw new Error("no IEND chunk: the PNG is truncated");
  if (found.width === 0 || found.height === 0) {
    throw new Error("IHDR reports a zero dimension");
  }
  if (found.width > 1024 || found.height > 1024) {
    throw new Error(
      `image is ${found.width}x${found.height}, over the 1024x1024 cap`,
    );
  }
  return found;
}

function main(): void {
  if (!existsSync(inFile)) throw new Error(`no entry image at ${inFile}`);
  const bytes = readFileSync(inFile);
  const dims = scanPng(bytes);

  mkdirSync(outDir, { recursive: true });
  writeFileSync(outFile, bytes);

  // The copy must be the image, byte for byte, or the run fails.
  const reread = readFileSync(outFile);
  if (!reread.equals(bytes)) {
    throw new Error("the written copy differs from the source image");
  }

  const digest = createHash("sha256").update(bytes).digest("hex");
  console.log(`entry image: ${inFile}`);
  console.log(`size: ${bytes.length} bytes, ${dims.width}x${dims.height}`);
  console.log(`sha256: ${digest}`);
  console.log(`written to: ${outFile} (byte-identical)`);
}

try {
  main();
} catch (err) {
  console.error(`entry error: ${err instanceof Error ? err.message : err}`);
  process.exit(1);
}
