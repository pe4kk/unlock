const {chromium} = require("playwright");
(async () => {
  const [, , dossier, nom] = process.argv, b = await chromium.launch({channel: "msedge"}), p = await b.newPage({locale: "fr-FR", viewport: {width: 1280, height: 900}});
  p.on("pageerror", e => { console.log("ERREUR DE PAGE", e.message); process.exitCode = 1; });
  await p.goto("http://127.0.0.1:8765/"); await p.waitForTimeout(4000);
  await p.screenshot({path: `${dossier}/page_${nom}.png`});
  await p.click("#reglages"); await p.waitForTimeout(2500);
  await p.screenshot({path: `${dossier}/parametres_${nom}.png`});
  console.log(await p.evaluate(() => document.getElementById("pc").innerText.slice(0, 900)));
  if (!await p.evaluate(() => document.querySelectorAll("#pc button").length > 2)) process.exitCode = 1;
  await b.close();
})();
