// Quiz flow checks against a production preview. Same environment variables as verify-browser.cjs.
const { chromium } = require(process.env.QUIZ_PLAYWRIGHT_PATH || 'playwright');
const assert = require('node:assert/strict');
const base = process.env.QUIZ_TEST_URL || 'http://localhost:3000';
(async () => {
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  const open = async route => {
    const context = await browser.newContext({ viewport: { width: 390, height: 700 }, serviceWorkers: 'block' });
    const page = await context.newPage();
    page.setDefaultTimeout(20000);
    page.on('dialog', dialog => dialog.accept());
    if (route) await page.goto(`${base}/#${route}`);
    return page;
  };
  const answer = async page => {
    await page.locator('.option-button').first().click();
    await page.locator('#nextBtn').click();
  };
  const progress = async page => (await page.locator('.progress-text').textContent()).trim();
  const answered = page => page.locator('.option-button[disabled]').count();
  const finish = async page => {
    for (let i = 0; i < 3; i++) await answer(page);
    await page.locator('.results-score').waitFor();
  };

  const checks = {
    'retry starts over after reloading the results': async () => {
      const page = await open('quiz/mesut_nlp_vize/0');
      await finish(page);
      await page.reload();
      await page.locator('#retryBtn').click();
      assert.equal(await progress(page), '1 / 3');
      assert.equal(await answered(page), 0);
      await finish(page); // and the restarted quiz can be finished again
    },
    'a finished quiz starts over from the unit list': async () => {
      const page = await open('quiz/mesut_nlp_vize/0');
      await finish(page);
      await page.reload();
      await page.locator('#backToUnitsBtn').click();
      await page.locator('.unit-card[data-unit="0"]').click();
      assert.equal(await progress(page), '1 / 3');
      assert.equal(await answered(page), 0);
    },
    'browser back keeps the progress': async () => {
      const page = await open('course/mantik_devreleri');
      await page.locator('.unit-card').first().click();
      await answer(page);
      await answer(page);
      await page.goBack();
      await page.locator('.unit-card').first().click();
      assert.equal(await progress(page), '3 / 11');
      await page.goBack();
      await page.locator('.unit-card').first().waitFor();
      await page.reload();
      await page.locator('.unit-card').first().click();
      assert.equal(await progress(page), '3 / 11');
      await page.locator('#prevBtn').click();
      assert.ok(await answered(page));
    },
    'the exit button discards the progress as its dialog says': async () => {
      const page = await open('quiz/mantik_devreleri/1');
      await answer(page);
      await page.locator('#backToUnits').click();
      await page.locator('.unit-card').first().waitFor();
      await page.reload();
      await page.locator('.unit-card').first().click();
      assert.equal(await progress(page), '1 / 11');
    },
    'back to an old results page returns to the unfinished quiz': async () => {
      const page = await open('quiz/mesut_nlp_vize/0');
      await finish(page);
      await page.locator('#backToUnitsBtn').click();
      await page.locator('.unit-card[data-unit="1"]').click();
      await answer(page);
      await page.goBack();
      await page.locator('.unit-card').first().waitFor();
      await page.goBack();
      assert.match(await progress(page), /^2 \//);
    },
    'every question starts on screen, answering does not move the page': async () => {
      const page = await open('quiz/mantik_devreleri/3');
      for (let i = 0; i < 14; i++) {
        await page.locator('.option-button').last().click();
        await page.evaluate(() => scrollTo({ top: 9999, behavior: 'instant' }));
        await page.locator('#nextBtn').click();
        const top = await page.locator('.question-text').evaluate(e => e.getBoundingClientRect().top);
        assert.ok(top >= 0 && top < 700, `question ${i + 2} starts at ${top}`);
      }
      await page.evaluate(() => scrollTo({ top: 150, behavior: 'instant' }));
      const before = await page.evaluate(() => scrollY);
      await page.locator('.option-button').first().evaluate(e => e.click());
      assert.ok(before > 0);
      assert.equal(await page.evaluate(() => scrollY), before);
    },
    'dropped script and stylesheet are requested again': async () => {
      const page = await open();
      const drops = { js: 0, css: 0 };
      await page.route(/\/assets\/.*\.(js|css)/, route => {
        const type = route.request().url().includes('.css') ? 'css' : 'js';
        return drops[type]++ < 2 ? route.abort('connectionreset') : route.continue();
      });
      await page.goto(`${base}/`);
      await page.locator('.course-card').first().waitFor();
      await page.waitForFunction(() => getComputedStyle(document.body).backgroundColor === 'rgb(10, 10, 15)');
      assert.ok(drops.js >= 3 && drops.css >= 3, JSON.stringify(drops)); // a live site can drop more by itself
    },
    'small text has at least 4.5:1 contrast': async () => {
      const page = await open('home');
      const lowest = () => page.evaluate(() => {
        const luminance = color => color.map(v => (v /= 255) <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4)
          .reduce((sum, v, i) => sum + v * [0.2126, 0.7152, 0.0722][i], 0);
        const mix = (under, [r, g, b, a = 1]) => under.map((v, i) => v * (1 - a) + [r, g, b][i] * a);
        const parse = value => value.match(/[\d.]+/g).map(Number);
        const ratios = [...document.querySelectorAll('.course-info, .progress-text, .question-number, .question-unit')].map(e => {
          const parents = [];
          for (let n = e; n; n = n.parentElement) parents.unshift(parse(getComputedStyle(n).backgroundColor));
          const back = parents.reduce(mix, [10, 10, 15]);
          const [a, b] = [luminance(mix(back, parse(getComputedStyle(e).color))), luminance(back)].sort((x, y) => y - x);
          return (a + 0.05) / (b + 0.05);
        });
        return Math.min(...ratios);
      });
      await page.locator('.course-card').first().waitFor();
      const home = await lowest();
      await page.goto(`${base}/#quiz/mantik_devreleri/3`);
      await page.locator('.question-unit').first().waitFor();
      const quiz = await lowest();
      assert.ok(home >= 4.5 && quiz >= 4.5, `home ${home.toFixed(2)}, quiz ${quiz.toFixed(2)}`);
    }
  };

  try {
    const results = await Promise.all(Object.entries(checks).map(([name, check]) =>
      check().then(() => console.log('PASS:', name), error => { console.log('FAIL:', name, '-', error.message.split('\n')[0]); return 1; })));
    if (results.some(Boolean)) process.exitCode = 1;
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exit(1); });
