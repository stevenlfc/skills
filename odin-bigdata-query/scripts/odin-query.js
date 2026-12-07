// Load these functions in cua_repl. The live argument is a Playwright-enabled tab.
function odinEditor(live) {
  return live.playwright.locator('.sql .CodeMirror textarea');
}

async function replaceOdinEditor(live, sql) {
  const editor = odinEditor(live);
  await editor.press('Control+a');
  if (sql === '') {
    await editor.press('Backspace');
  } else {
    await live.clipboard.writeText(sql);
    await editor.press('Control+v');
  }
}

async function restoreOdinDraft(live, run) {
  const clipboard = await live.clipboard.read();
  try {
    await replaceOdinEditor(live, run.draft);
  } finally {
    await live.clipboard.write(clipboard);
  }
}

function odinResultTabs(live) {
  return live.playwright.getByRole('tab', {name: /^结果\s*\d+$/});
}

async function startOdinQuery(live, sql) {
  if (!sql?.trim()) throw new Error('SQL 为空');
  const address = new URL(await live.url());
  if (address.hostname !== 'odin.adhoc.ke.com' || address.pathname !== '/selfQuery') {
    throw new Error('请在已登录的 Odin 自助查询页执行');
  }

  const page = live.playwright;
  const run = {resultCount: await odinResultTabs(live).count()};
  const clipboard = await live.clipboard.read();
  try {
    const editor = odinEditor(live);
    const marker = 'odin-draft-' + Date.now();
    await live.clipboard.writeText(marker);
    await editor.press('Control+a');
    await editor.press('Control+c');
    let draft = await live.clipboard.readText();
    if (draft === marker) {
      const visibleText = await page.locator('.sql .CodeMirror-code pre').allTextContents();
      if (visibleText.some(line => line.trim())) {
        throw new Error('无法读取编辑器草稿');
      }
      draft = '';
    }

    run.draft = draft;
    try {
      await replaceOdinEditor(live, sql);
      await page.getByRole('img', {name: 'play-circle', exact: true}).click({timeout: 5000});
    } catch (error) {
      await restoreOdinDraft(live, run);
      throw error;
    }
    return run;
  } finally {
    await live.clipboard.write(clipboard);
  }
}

async function waitForOdinResult(live, run, timeout = 20000) {
  const result = odinResultTabs(live).nth(run.resultCount);
  await result.waitFor({state: 'visible', timeout});
  return {resultTab: await result.innerText()};
}

async function downloadOdinCsv(live) {
  const page = live.playwright;
  const panel = page.getByRole('tabpanel', {name: /^结果\s*\d+$/});
  await panel.getByRole('button', {name: '结果下载', exact: true}).click({timeout: 5000});

  const dialog = page.getByRole('dialog', {name: '导出数据', exact: true});
  try {
    await dialog.waitFor({state: 'visible', timeout: 8000});
  } catch {
    return {status: 'inspect-page'};
  }
  const csv = dialog.getByRole('radio', {name: '导出CSV文件', exact: true});
  await csv.check({timeout: 5000});

  const download = page.waitForEvent('download', {timeout: 20000}).catch(() => null);
  await dialog.getByRole('button', {name: /确\s*定/}).click({timeout: 5000});
  const file = await download;
  const path = file && await file.path({timeout: 5000});
  return path ? {status: 'downloaded', path} : {status: 'inspect-page'};
}
