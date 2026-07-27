#!/usr/bin/env node

import assert from "node:assert/strict";
import { promises as fs } from "node:fs";
import os from "node:os";
import path from "node:path";

import { lintMarkdownFile, runCli } from "./lint_engineering_docs.mjs";

const tempRoot = await fs.mkdtemp(path.join(os.tmpdir(), "engineering-doc-lint-"));

try {
  const currentDir = path.join(tempRoot, "docs", "current");
  const imageDir = path.join(tempRoot, "docs", "images");
  await fs.mkdir(currentDir, { recursive: true });
  await fs.mkdir(imageDir, { recursive: true });
  await fs.writeFile(path.join(imageDir, "used.svg"), "<svg></svg>", "utf8");
  await fs.writeFile(path.join(imageDir, "orphan.svg"), "<svg></svg>", "utf8");

  const goodFile = path.join(currentDir, "good.md");
  await fs.writeFile(
    goodFile,
    [
      "# Good",
      "",
      "## 当前结论",
      "",
      "当前方案通过。",
      "",
      "![结果图](../images/used.svg)",
      "",
      "读图：先看左侧，越低越好。",
      "",
      "## 当前方法",
      "",
      "方法说明。",
    ].join("\n"),
    "utf8",
  );
  const good = await lintMarkdownFile(goodFile);
  assert.equal(good.diagnostics.filter((item) => item.severity === "error").length, 0);
  assert.equal(good.diagnostics.filter((item) => item.severity === "warning").length, 0);

  const badFile = path.join(currentDir, "bad.md");
  const badLines = [
    "# Bad",
    "",
    "## 2026-01-01 first",
    "## 2026-01-02 second",
    "## 2026-01-03 third",
    "## 2026-01-04 fourth",
    "## 2026-01-05 fifth",
    "## 2026-01-06 sixth",
    "",
    "![](../images/missing.svg)",
  ];
  while (badLines.length < 150) badLines.push("历史正文。");
  badLines.push("## 先看结论", "", "太晚。", "", "## 当前结论", "", "重复。");
  badLines.push("# 第二个一级标题", "", "##### 跳级标题", "", "[这里](missing.md)");
  while (badLines.length < 320) badLines.push("更多历史正文。");
  await fs.writeFile(badFile, badLines.join("\n"), "utf8");

  const bad = await lintMarkdownFile(badFile);
  const rules = new Set(bad.diagnostics.map((item) => item.rule));
  for (const expected of [
    "current-conclusion-early",
    "duplicate-conclusion-entry",
    "late-look-first",
    "dated-current-structure",
    "chronology-primary-structure",
    "oversized-current-document",
    "empty-image-alt",
    "missing-image",
    "missing-reading-guide",
    "single-h1",
    "heading-depth",
    "heading-level-skip",
    "vague-link-text",
    "missing-local-link",
  ]) {
    assert.ok(rules.has(expected), `missing expected diagnostic: ${expected}`);
  }

  let output = "";
  const originalWrite = process.stdout.write;
  process.stdout.write = (chunk) => {
    output += String(chunk);
    return true;
  };
  let exitCode;
  try {
    exitCode = await runCli([
      "--json",
      "--image-root",
      imageDir,
      "--list-unreferenced-images",
      path.join(tempRoot, "docs"),
    ]);
  } finally {
    process.stdout.write = originalWrite;
  }
  assert.equal(exitCode, 1);
  const report = JSON.parse(output);
  assert.ok(report.unreferencedImages.some((item) => item.endsWith("orphan.svg")));
  assert.ok(!report.unreferencedImages.some((item) => item.endsWith("used.svg")));

  process.stdout.write("lint_engineering_docs tests passed\n");
} finally {
  await fs.rm(tempRoot, { recursive: true, force: true });
}
