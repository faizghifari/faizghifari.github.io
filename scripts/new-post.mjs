// Create a draft blog post:  npm run new-post -- "My title"
import { existsSync, writeFileSync } from 'node:fs';

const title = process.argv.slice(2).join(' ').trim();
const slug = title.toLowerCase().normalize('NFKD').replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
if (!slug) {
  console.error('Usage: npm run new-post -- "My title"');
  process.exit(1);
}

const file = new URL(`../src/content/blog/${slug}.md`, import.meta.url);
if (existsSync(file)) {
  console.error(`Already exists: src/content/blog/${slug}.md`);
  process.exit(1);
}

const now = new Date();
const date = [now.getFullYear(), now.getMonth() + 1, now.getDate()].map(n => String(n).padStart(2, '0')).join('-');

writeFileSync(file, `---
title: ${JSON.stringify(title)}
description: ""
date: ${date}
tags: []
draft: true
---

Write here.
`);
console.log(`Created src/content/blog/${slug}.md (draft: set draft to false to publish)`);
