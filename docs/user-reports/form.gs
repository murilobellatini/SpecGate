// Google Form for people with no GitHub account. Setup: ../user-reports.md
// Questions: "Problem or idea" (paragraph), "Use case" (short). Posts only those two, only when the owner ticks "Publish".
const REPO = 'murilobellatini/SpecGate';

function publish(e) {
  const sheet = e.range.getSheet();
  const head = sheet.getRange(1, 1, 1, sheet.getLastColumn()).getValues()[0];
  const tick = head.indexOf('Publish') + 1;
  if (e.range.getColumn() !== tick || e.range.getRow() < 2 || e.value !== 'TRUE') return;
  const row = sheet.getRange(e.range.getRow(), 1, 1, head.length).getValues()[0];
  const problem = scrub(String(row[head.indexOf('Problem or idea')] || ''));
  const useCase = scrub(String(row[head.indexOf('Use case')] || ''));
  if (!problem) return;
  const response = UrlFetchApp.fetch('https://api.github.com/repos/' + REPO + '/issues', {
    method: 'post',
    contentType: 'application/json',
    headers: { Authorization: 'Bearer ' + PropertiesService.getScriptProperties().getProperty('GITHUB_TOKEN') },
    payload: JSON.stringify({
      title: problem.split('\n')[0].slice(0, 60),
      body: problem + '\nUse case: ' + useCase + '\n\n---\nSent with the web form.',
    }),
  });
  e.range.setNote(JSON.parse(response.getContentText()).html_url);
}

function scrub(text) {
  return text
    .replace(/[\w.+-]+@[\w-]+(\.[\w-]+)+/g, '[email]')
    .replace(/(https?:\/\/|git@)\S+/g, '[link]')
    .replace(/(\/home\/|\/Users\/|[A-Z]:\\Users\\)\S+/g, '[path]')
    .replace(/\b\d{1,3}(\.\d{1,3}){3}\b/g, '[address]')
    .replace(/\b[A-Za-z0-9+_-]{32,}\b/g, '[key]')
    .trim();
}
