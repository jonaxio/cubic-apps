// Browser checks for the shipping configuration page; firmware routes have Lua tests.
const {chromium} = require(process.env.CHIIKAWA_PLAYWRIGHT || 'playwright');
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const root = path.resolve(__dirname, '..');

(async () => {
  const browser = await chromium.launch({headless: true,
    ...(process.env.CHIIKAWA_CHROMIUM ? {executablePath: process.env.CHIIKAWA_CHROMIUM} : {})});
  const page = await browser.newPage({viewport: {width: 1100, height: 1000}});
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  let saved = {language: 'en', pet: 'hachiware', quiet: false, party_enabled: true, show_caption: true,
    party_wait: 60, party_duration: 12, signature_interval: 30};
  let posts = 0, action = null, failSave = false, online = true;
  await page.route('http://chiikawa.test/**', async route => {
    const pathname = new URL(route.request().url()).pathname;
    const json = (status, value) => route.fulfill({status, contentType: 'application/json', body: JSON.stringify(value)});
    if (pathname.endsWith('/api/settings')) {
      if (!online) return json(503, {ok: false, error: 'app_stopped'});
      if (route.request().method() === 'POST') {
        posts++;
        if (failSave) return json(500, {ok: false, error: 'save_failed'});
        saved = route.request().postDataJSON();
      }
      return json(200, {ok: true, settings: saved, version: '1.5.0', artwork_available: true});
    }
    if (pathname.endsWith('/api/action')) {
      action = route.request().postDataJSON().action;
      if (action === 'party' && saved.quiet) return json(409, {ok: false, error: 'quiet_mode'});
      return json(200, {ok: true});
    }
    if (pathname.endsWith('/icon.png')) return route.fulfill({contentType: 'image/png', body: fs.readFileSync(path.join(root, 'package/main.png'))});
    return route.fulfill({contentType: 'text/html; charset=utf-8', body: fs.readFileSync(path.join(root, 'package/settings.html'))});
  });
  await page.goto('http://chiikawa.test/chiikawa/');
  await page.waitForFunction(() => !document.querySelector('#fields').disabled);
  assert(await page.locator('[value=hachiware]').isChecked());
  assert(await page.locator('#show_caption').isChecked());
  await page.screenshot({path: path.join(root, 'preview/settings-desktop.png'), fullPage: true});
  assert.equal(await page.locator('#language').inputValue(), 'en');
  assert.equal(await page.locator('#save').textContent(), 'Save settings');
  await page.setViewportSize({width: 375, height: 812});
  await page.screenshot({path: path.join(root, 'preview/settings-mobile.png'), fullPage: true});
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth), false);
  await page.locator('#language').selectOption('zh-CN');
  assert.equal(await page.locator('#save').textContent(), '保存设置');
  assert.equal(posts, 0);
  await page.locator('#show_caption').uncheck();
  await page.locator('[value=chiikawa]').check();
  await page.locator('#party_wait').fill('90');
  await page.locator('#save').click();
  await page.waitForFunction(() => document.querySelector('#message').textContent.includes('已保存'));
  assert.equal(saved.language, 'zh-CN');
  assert.equal(saved.show_caption, false);
  assert.equal(saved.pet, 'chiikawa');
  assert.equal(saved.party_wait, 90);
  assert.equal(typeof saved.party_wait, 'number');
  await page.reload();
  await page.waitForFunction(() => !document.querySelector('#fields').disabled);
  assert.equal(await page.locator('#show_caption').isChecked(), false);
  await page.locator('[data-action=signature]').click();
  await page.waitForFunction(() => document.querySelector('#message').textContent.includes('收到'));
  assert.equal(action, 'signature');
  await page.locator('#quiet').check();
  await page.locator('#save').click();
  await page.waitForFunction(() => document.querySelector('#message').textContent.includes('已保存'));
  await page.locator('[data-action=party]').click();
  await page.waitForFunction(() => document.querySelector('#message').textContent.includes('请先关闭安静模式'));
  const previousPosts = posts;
  await page.locator('#party_duration').fill('99');
  await page.locator('#save').click();
  assert.equal(posts, previousPosts);
  await page.locator('#party_duration').fill('12');
  failSave = true;
  await page.locator('#party_wait').fill('100');
  await page.locator('#save').click();
  await page.waitForFunction(() => document.querySelector('#message').textContent.includes('保存失败'));
  assert.equal(await page.locator('#party_wait').inputValue(), '100');
  assert.equal(saved.party_wait, 90);
  failSave = false;
  await page.locator('#retry').click();
  await page.waitForFunction(() => !document.querySelector('#fields').disabled);
  await page.setViewportSize({width: 375, height: 812});
  await page.screenshot({path: path.join(root, 'preview/zh-CN/settings-mobile.png'), fullPage: true});
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth), false);
  await page.setViewportSize({width: 1100, height: 1000});
  await page.screenshot({path: path.join(root, 'preview/zh-CN/settings-desktop.png'), fullPage: true});
  online = false;
  await page.locator('#retry').click();
  await page.waitForFunction(() => document.querySelector('#connection').textContent.includes('暂未连接'));
  assert.equal(await page.locator('#fields').evaluate(element => element.disabled), true);
  assert(await page.locator('#save').isDisabled());
  assert.equal(await page.locator('#retry').isDisabled(), false);
  online = true;
  await page.locator('#retry').click();
  await page.waitForFunction(() => !document.querySelector('#fields').disabled);
  await page.locator('#language').selectOption('en');
  await page.locator('#save').click();
  await page.waitForFunction(() => document.querySelector('#message').textContent.includes('Saved'));
  assert.equal(saved.language, 'en');
  assert.deepEqual(errors, []);
  await browser.close();
  console.log('Web UI passed: persistence, caption toggle, numeric validation, actions, save failure, reconnect, 375px layout.');
})().catch(error => { console.error(error); process.exit(1); });
