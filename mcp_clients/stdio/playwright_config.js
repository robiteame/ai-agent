module.exports = {
  browser: 'chromium',
  launchOptions: {
    headless: true, // 使用无头模式
    executablePath: undefined, // 使用 Playwright 自带的 Chromium
  },
  use: {
    browserName: 'chromium',
  }
};
