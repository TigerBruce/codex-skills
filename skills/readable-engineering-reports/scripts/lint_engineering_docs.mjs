#!/usr/bin/env node

import { promises as fs } from "node:fs";
import path from "node:path";
import process from "node:process";
import { pathToFileURL } from "node:url";

const IMAGE_EXTENSIONS = new Set([".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp"]);
const DEFAULTS = Object.freeze({
  conclusionLine: 120,
  maxCurrentLines: 300,
  maxDatedH2: 5,
  imageGuideWindow: 15,
});

function normalizePath(value) {
  return path.resolve(value).replaceAll("\\", "/");
}

async function statOrNull(target) {
  try {
    return await fs.stat(target);
  } catch (error) {
    if (error?.code === "ENOENT") return null;
    throw error;
  }
}

async function collectFiles(inputs, extension = ".md") {
  const found = [];
  const visit = async (target) => {
    const stat = await statOrNull(target);
    if (!stat) throw new Error(`path does not exist: ${target}`);
    if (stat.isFile()) {
      if (path.extname(target).toLowerCase() === extension) found.push(path.resolve(target));
      return;
    }
    if (!stat.isDirectory()) return;
    const entries = await fs.readdir(target, { withFileTypes: true });
    entries.sort((a, b) => a.name.localeCompare(b.name));
    for (const entry of entries) {
      if (entry.name === ".git" || entry.name === "node_modules") continue;
      await visit(path.join(target, entry.name));
    }
  };
  for (const input of inputs) await visit(path.resolve(input));
  return [...new Set(found)].sort();
}

function parseHeadings(lines) {
  const headings = [];
  let inFence = false;
  let fenceMark = "";
  for (let index = 0; index < lines.length; index += 1) {
    const line = lines[index];
    const fence = line.match(/^\s*(```+|~~~+)/);
    if (fence) {
      if (!inFence) {
        inFence = true;
        fenceMark = fence[1][0];
      } else if (fence[1][0] === fenceMark) {
        inFence = false;
        fenceMark = "";
      }
      continue;
    }
    if (inFence) continue;
    const match = line.match(/^(#{1,6})\s+(.+?)\s*#*\s*$/);
    if (!match) continue;
    headings.push({
      level: match[1].length,
      text: match[2].trim(),
      line: index + 1,
    });
  }
  return headings;
}

function parseImages(lines) {
  const images = [];
  let inFence = false;
  let fenceMark = "";
  for (let index = 0; index < lines.length; index += 1) {
    const line = lines[index];
    const fence = line.match(/^\s*(```+|~~~+)/);
    if (fence) {
      if (!inFence) {
        inFence = true;
        fenceMark = fence[1][0];
      } else if (fence[1][0] === fenceMark) {
        inFence = false;
        fenceMark = "";
      }
      continue;
    }
    if (inFence) continue;
    const pattern = /!\[([^\]]*)\]\(([^)]+)\)/g;
    for (const match of line.matchAll(pattern)) {
      let target = match[2].trim();
      if (target.startsWith("<") && target.endsWith(">")) target = target.slice(1, -1);
      target = target.split(/\s+["']/)[0];
      images.push({ alt: match[1].trim(), target, line: index + 1 });
    }
  }
  return images;
}

function parseLinks(lines) {
  const links = [];
  let inFence = false;
  let fenceMark = "";
  for (let index = 0; index < lines.length; index += 1) {
    const line = lines[index];
    const fence = line.match(/^\s*(```+|~~~+)/);
    if (fence) {
      if (!inFence) {
        inFence = true;
        fenceMark = fence[1][0];
      } else if (fence[1][0] === fenceMark) {
        inFence = false;
        fenceMark = "";
      }
      continue;
    }
    if (inFence) continue;
    const pattern = /(?<!!)\[([^\]]+)\]\(([^)]+)\)/g;
    for (const match of line.matchAll(pattern)) {
      let target = match[2].trim();
      if (target.startsWith("<") && target.endsWith(">")) target = target.slice(1, -1);
      target = target.split(/\s+["']/)[0];
      links.push({ text: match[1].trim(), target, line: index + 1 });
    }
  }
  return links;
}

function diagnostic(severity, rule, file, line, message, data = undefined) {
  return { severity, rule, file, line, message, ...(data === undefined ? {} : { data }) };
}

function isCurrentDocument(file) {
  const normalized = normalizePath(file).toLowerCase();
  return normalized.includes("/docs/current/");
}

function isConclusionHeading(heading) {
  return /(?:^|[\s：:])(?:一句话结论|先看结论|当前能下的结论|当前结论|结论边界|结论)(?:$|[\s：:])/u.test(
    heading.text,
  );
}

function isPrimaryConclusionHeading(heading) {
  return heading.level <= 3 && isConclusionHeading(heading);
}

function isDatedH2(heading) {
  return heading.level === 2 && /^20\d{2}-\d{2}-\d{2}(?:\s|$)/.test(heading.text);
}

function hasReadingGuide(lines, imageLine, windowSize) {
  const start = imageLine;
  const end = Math.min(lines.length, imageLine + windowSize);
  for (let index = start; index < end; index += 1) {
    const line = lines[index].trim();
    if (/^(#{1,6})\s/.test(line)) break;
    if (/(?:读图|看图|图中|该图|从图|先看|左图|右图)/u.test(line)) return true;
  }
  return false;
}

function localImagePath(markdownFile, target) {
  if (!target || /^(?:https?:|data:|#)/i.test(target)) return null;
  const decoded = decodeURIComponent(target.replaceAll("\\", "/"));
  if (/^[a-zA-Z]:\//.test(decoded) || decoded.startsWith("/")) return path.resolve(decoded);
  return path.resolve(path.dirname(markdownFile), decoded);
}

function localLinkPath(markdownFile, target) {
  if (!target || /^(?:https?:|mailto:|tel:|data:)/i.test(target) || target.startsWith("#")) {
    return null;
  }
  const withoutAnchor = target.split("#", 1)[0].split("?", 1)[0];
  if (!withoutAnchor) return null;
  const decoded = decodeURIComponent(withoutAnchor.replaceAll("\\", "/"));
  if (/^[a-zA-Z]:\//.test(decoded) || decoded.startsWith("/")) return path.resolve(decoded);
  return path.resolve(path.dirname(markdownFile), decoded);
}

export async function lintMarkdownFile(file, options = {}) {
  const config = { ...DEFAULTS, ...options };
  const text = await fs.readFile(file, "utf8");
  const lines = text.replaceAll("\r\n", "\n").split("\n");
  const headings = parseHeadings(lines);
  const images = parseImages(lines);
  const links = parseLinks(lines);
  const diagnostics = [];
  const current = options.current ?? isCurrentDocument(file);

  const h1 = headings.filter((heading) => heading.level === 1);
  if (h1.length !== 1) {
    diagnostics.push(
      diagnostic(
        "error",
        "single-h1",
        file,
        h1[1]?.line ?? 1,
        `document must contain exactly one H1 heading; found ${h1.length}`,
      ),
    );
  }
  let previousHeading = null;
  for (const heading of headings) {
    if (heading.level > 4) {
      diagnostics.push(
        diagnostic(
          "warning",
          "heading-depth",
          file,
          heading.line,
          `heading level ${heading.level} exceeds the four-level review limit`,
        ),
      );
    }
    if (previousHeading && heading.level > previousHeading.level + 1) {
      diagnostics.push(
        diagnostic(
          "warning",
          "heading-level-skip",
          file,
          heading.line,
          `heading jumps from H${previousHeading.level} to H${heading.level}`,
        ),
      );
    }
    previousHeading = heading;
  }

  const conclusions = headings.filter(isPrimaryConclusionHeading);
  const earlyConclusions = conclusions.filter((heading) => heading.line <= config.conclusionLine);
  if (current && earlyConclusions.length === 0) {
    diagnostics.push(
      diagnostic(
        "error",
        "current-conclusion-early",
        file,
        1,
        `current document has no conclusion heading in the first ${config.conclusionLine} lines`,
      ),
    );
  }
  if (current && conclusions.length > 1) {
    diagnostics.push(
      diagnostic(
        "error",
        "duplicate-conclusion-entry",
        file,
        conclusions[1].line,
        `current document has ${conclusions.length} conclusion entry headings`,
        { lines: conclusions.map((heading) => heading.line) },
      ),
    );
  }
  for (const heading of headings) {
    if (/(?:先看结论|一句话结论)/u.test(heading.text) && heading.line > config.conclusionLine) {
      diagnostics.push(
        diagnostic(
          "error",
          "late-look-first",
          file,
          heading.line,
          `"${heading.text}" appears after line ${config.conclusionLine}`,
        ),
      );
    }
  }

  const datedH2 = headings.filter(isDatedH2);
  if (current && datedH2.length > config.maxDatedH2) {
    diagnostics.push(
      diagnostic(
        "error",
        "dated-current-structure",
        file,
        datedH2[config.maxDatedH2].line,
        `current document has ${datedH2.length} dated H2 sections; maximum before restructuring is ${config.maxDatedH2}`,
      ),
    );
  }
  const h2 = headings.filter((heading) => heading.level === 2);
  if (current && h2.length > 0 && datedH2.length > h2.length / 2) {
    diagnostics.push(
      diagnostic(
        "error",
        "chronology-primary-structure",
        file,
        datedH2[0]?.line ?? 1,
        `dated H2 sections are the majority (${datedH2.length}/${h2.length})`,
      ),
    );
  }
  if (current && lines.length > config.maxCurrentLines) {
    diagnostics.push(
      diagnostic(
        "warning",
        "oversized-current-document",
        file,
        1,
        `current document has ${lines.length} lines; review trigger is ${config.maxCurrentLines}`,
      ),
    );
  }

  const exactHeadingMap = new Map();
  for (const heading of headings) {
    const key = `${heading.level}:${heading.text.toLocaleLowerCase()}`;
    const seen = exactHeadingMap.get(key) ?? [];
    seen.push(heading.line);
    exactHeadingMap.set(key, seen);
  }
  for (const [key, headingLines] of exactHeadingMap) {
    if (headingLines.length <= 1) continue;
    diagnostics.push(
      diagnostic(
        "warning",
        "duplicate-heading",
        file,
        headingLines[1],
        `duplicate heading "${key.slice(key.indexOf(":") + 1)}"`,
        { lines: headingLines },
      ),
    );
  }

  const resolvedImages = [];
  for (const image of images) {
    if (!image.alt) {
      diagnostics.push(
        diagnostic("warning", "empty-image-alt", file, image.line, "image has empty alt text"),
      );
    }
    const resolved = localImagePath(file, image.target);
    if (resolved) {
      resolvedImages.push(resolved);
      if (!(await statOrNull(resolved))) {
        diagnostics.push(
          diagnostic(
            "error",
            "missing-image",
            file,
            image.line,
            `image target does not exist: ${image.target}`,
          ),
        );
      }
      if (path.isAbsolute(image.target)) {
        diagnostics.push(
          diagnostic(
            "warning",
            "absolute-image-path",
            file,
            image.line,
            "local image uses an absolute path; repository documents should prefer relative paths",
          ),
        );
      }
    }
    if (!hasReadingGuide(lines, image.line, config.imageGuideWindow)) {
      diagnostics.push(
        diagnostic(
          "warning",
          "missing-reading-guide",
          file,
          image.line,
          `no reading guide found within ${config.imageGuideWindow} lines after image`,
        ),
      );
    }
  }

  for (const link of links) {
    if (/^(?:这里|点此|点击这里|更多|详情|链接)$/u.test(link.text)) {
      diagnostics.push(
        diagnostic(
          "warning",
          "vague-link-text",
          file,
          link.line,
          `link text is not meaningful out of context: "${link.text}"`,
        ),
      );
    }
    const resolved = localLinkPath(file, link.target);
    if (resolved && !(await statOrNull(resolved))) {
      diagnostics.push(
        diagnostic(
          "error",
          "missing-local-link",
          file,
          link.line,
          `local link target does not exist: ${link.target}`,
        ),
      );
    }
  }

  return {
    file: path.resolve(file),
    current,
    lines: lines.length,
    headingCount: headings.length,
    datedH2Count: datedH2.length,
    images: resolvedImages,
    diagnostics,
  };
}

async function collectImages(root) {
  const found = [];
  const visit = async (target) => {
    const stat = await statOrNull(target);
    if (!stat) throw new Error(`image root does not exist: ${target}`);
    if (stat.isFile()) {
      if (IMAGE_EXTENSIONS.has(path.extname(target).toLowerCase())) found.push(path.resolve(target));
      return;
    }
    const entries = await fs.readdir(target, { withFileTypes: true });
    entries.sort((a, b) => a.name.localeCompare(b.name));
    for (const entry of entries) {
      if (entry.name === ".git" || entry.name === "node_modules") continue;
      await visit(path.join(target, entry.name));
    }
  };
  await visit(path.resolve(root));
  return found;
}

function parseArgs(argv) {
  const options = { ...DEFAULTS, inputs: [], json: false, failOnWarning: false };
  for (let index = 0; index < argv.length; index += 1) {
    const arg = argv[index];
    if (arg === "--json") options.json = true;
    else if (arg === "--fail-on-warning") options.failOnWarning = true;
    else if (arg === "--list-unreferenced-images") options.listUnreferencedImages = true;
    else if (arg === "--image-root") options.imageRoot = argv[++index];
    else if (arg === "--conclusion-line") options.conclusionLine = Number(argv[++index]);
    else if (arg === "--max-current-lines") options.maxCurrentLines = Number(argv[++index]);
    else if (arg === "--max-dated-h2") options.maxDatedH2 = Number(argv[++index]);
    else if (arg === "--image-guide-window") options.imageGuideWindow = Number(argv[++index]);
    else if (arg === "--help" || arg === "-h") options.help = true;
    else if (arg.startsWith("-")) throw new Error(`unknown option: ${arg}`);
    else options.inputs.push(arg);
  }
  return options;
}

function usage() {
  return [
    "Usage:",
    "  node lint_engineering_docs.mjs [options] <file-or-directory>...",
    "",
    "Options:",
    "  --json                         emit machine-readable JSON",
    "  --fail-on-warning              return non-zero when warnings exist",
    "  --conclusion-line N            current conclusion visibility gate (default 120)",
    "  --max-current-lines N          current-document review trigger (default 300)",
    "  --max-dated-h2 N               dated H2 gate for docs/current (default 5)",
    "  --image-guide-window N         lines searched for a reading guide (default 15)",
    "  --image-root PATH              image tree used for unreferenced inventory",
    "  --list-unreferenced-images     list candidates; never deletes files",
  ].join("\n");
}

export async function runCli(argv) {
  const options = parseArgs(argv);
  if (options.help) {
    process.stdout.write(`${usage()}\n`);
    return 0;
  }
  if (options.inputs.length === 0) throw new Error("at least one file or directory is required");
  if (options.listUnreferencedImages && !options.imageRoot) {
    throw new Error("--list-unreferenced-images requires --image-root");
  }

  const markdownFiles = await collectFiles(options.inputs);
  const results = [];
  for (const file of markdownFiles) results.push(await lintMarkdownFile(file, options));
  const diagnostics = results.flatMap((result) => result.diagnostics);
  const referencedImages = new Set(
    results.flatMap((result) => result.images).map((image) => normalizePath(image).toLowerCase()),
  );
  let unreferencedImages = [];
  if (options.listUnreferencedImages) {
    const inventory = await collectImages(options.imageRoot);
    unreferencedImages = inventory.filter(
      (image) => !referencedImages.has(normalizePath(image).toLowerCase()),
    );
  }

  const summary = {
    files: results.length,
    errors: diagnostics.filter((item) => item.severity === "error").length,
    warnings: diagnostics.filter((item) => item.severity === "warning").length,
    unreferencedImageCandidates: unreferencedImages.length,
  };
  if (options.json) {
    process.stdout.write(`${JSON.stringify({ summary, diagnostics, unreferencedImages }, null, 2)}\n`);
  } else {
    for (const item of diagnostics) {
      process.stdout.write(
        `${item.severity.toUpperCase()} ${item.rule} ${item.file}:${item.line} ${item.message}\n`,
      );
    }
    for (const image of unreferencedImages) {
      process.stdout.write(`CANDIDATE unreferenced-image ${image}\n`);
    }
    process.stdout.write(
      `SUMMARY files=${summary.files} errors=${summary.errors} warnings=${summary.warnings} unreferenced_image_candidates=${summary.unreferencedImageCandidates}\n`,
    );
  }
  if (summary.errors > 0 || (options.failOnWarning && summary.warnings > 0)) return 1;
  return 0;
}

const isMain = process.argv[1] && pathToFileURL(path.resolve(process.argv[1])).href === import.meta.url;
if (isMain) {
  runCli(process.argv.slice(2))
    .then((code) => {
      process.exitCode = code;
    })
    .catch((error) => {
      process.stderr.write(`ERROR ${error.message}\n`);
      process.exitCode = 2;
    });
}
