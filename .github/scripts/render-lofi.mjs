import { mkdir, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const engine = pathToFileURL(resolve(process.argv[2], 'dist/index.js'));
const { fetchProfile, renderNamedCard } = await import(engine.href);
const projects = {
  deskcards: '把待办叠成彩色卡片，停在 Windows 桌面一角。',
  'BuildAgent-Civil': '让多个智能体协作计算工程量、估算造价和安排工期。',
  'code-qa-pycharm-plugin': '在 PyCharm 里选中代码，按 Ctrl+Alt+J 向 DeepSeek 提问。',
  'dsh-paper-theme': '给 DeepSeek Harness 换上米纸底色和衬线标题。',
};
const config = {
  username: 'Baurt-Li',
  name: 'Baurt-Li',
  theme: 'pixel',
  tagline: 'Desktop tools & civil engineering AI',
  stack: ['dotnet', 'python', 'langgraph', 'fastapi', 'vuedotjs', 'typescript', 'kotlin'],
};

const profile = await fetchProfile(config.username, {
  token: process.env.GITHUB_TOKEN,
  featured: Object.keys(projects),
  noAvatar: true,
});
if (profile.source !== 'full' || !profile.calendar.length) {
  throw new Error('The contribution calendar is unavailable. Retaining the previous skyline.');
}
const cards = new Map(['header', 'stats', 'languages', 'stack'].map(name => [name, name]));
for (const [i, repo] of profile.repos.entries()) {
  repo.description = projects[repo.name] ?? repo.description;
  cards.set(repo.name, `repo-${i + 1}`);
}
if (!Object.keys(projects).every(name => cards.has(name))) {
  throw new Error('One or more featured repositories could not be loaded.');
}

const directory = 'assets/lofi';
await mkdir(directory, { recursive: true });
for (const [file, card] of cards) {
  const svg = await renderNamedCard(profile, config, card);
  await writeFile(`${directory}/${file}.svg`, svg);
}
console.log(`Generated ${cards.size} Lofi Night cards from ${profile.stats.contributions} contributions.`);
