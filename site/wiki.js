const sidebar = document.querySelector('.wiki-sidebar');
const search = document.querySelector('[data-wiki-index]');
const groups = [...document.querySelectorAll('.wiki-group')];
const results = document.querySelector('.wiki-results');
const resultStatus = results.querySelector('[role="status"]');
const resultList = results.querySelector('ul');
const english = document.documentElement.lang === 'en';
const indexUrl = new URL(search.dataset.wikiIndex, location.href);
let indexRequest;

if (matchMedia('(max-width: 760px)').matches) {
  sidebar.open = false;
}

document.querySelector('.header .language-switch').addEventListener('click', () => {
  try {
    localStorage.setItem('ud-language', english ? 'zh' : 'en');
  } catch {
    // The destination language is still encoded in the link.
  }
});

function loadIndex() {
  indexRequest ??= new Promise((resolve, reject) => {
    const script = document.createElement('script');
    script.src = indexUrl.href;
    script.onload = () => resolve(window.udSearchIndex);
    script.onerror = () => {
      script.remove();
      indexRequest = undefined;
      reject(new Error('Search index unavailable'));
    };
    document.head.append(script);
  });
  return indexRequest;
}

function findMatches(index, query) {
  const terms = query.split(/\s+/);
  const matches = [];
  for (const [url, title, section, text] of index) {
    const name = title.toLocaleLowerCase();
    const heading = section.toLocaleLowerCase();
    const body = text.toLocaleLowerCase();
    const all = name + ' ' + heading + ' ' + body;
    if (!terms.every((term) => all.includes(term))) continue;
    const score = (name.includes(query) ? 12 : 0) + (heading.includes(query) ? 9 : 0)
      + (body.includes(query) ? 5 : 0) + terms.filter((term) => heading.includes(term)).length;
    const offset = Math.max(0, body.indexOf(terms.find((term) => body.includes(term)) || query) - 38);
    const excerpt = (offset ? '…' : '') + text.slice(offset, offset + 135)
      + (text.length > offset + 135 ? '…' : '');
    matches.push({url, title, section, excerpt, score});
  }
  return matches.sort((a, b) => b.score - a.score);
}

search.addEventListener('input', async () => {
  const query = search.value.trim().toLocaleLowerCase();
  results.hidden = !query;
  groups.forEach((group) => { group.hidden = Boolean(query); });
  resultList.replaceChildren();
  if (!query) return;
  resultStatus.textContent = english ? 'Searching…' : '正在搜索…';
  try {
    const index = await loadIndex();
    if (search.value.trim().toLocaleLowerCase() !== query) return;
    const matches = findMatches(index, query);
    const shown = matches.slice(0, 24);
    resultStatus.textContent = matches.length
      ? english ? `Showing ${shown.length} of ${matches.length} matches` : `显示 ${shown.length} 条，共 ${matches.length} 条匹配`
      : english ? 'No matches. Try a shorter phrase.' : '未找到匹配内容，试试更短的关键词。';
    for (const {url, title, section, excerpt} of shown) {
      const item = document.createElement('li');
      const link = document.createElement('a');
      const context = document.createElement('small');
      const snippet = document.createElement('span');
      link.href = new URL(url, indexUrl).href;
      link.textContent = section;
      context.textContent = title === section ? '' : title;
      snippet.textContent = excerpt;
      link.append(context, snippet);
      item.append(link);
      resultList.append(item);
    }
  } catch {
    if (search.value.trim().toLocaleLowerCase() === query) {
      resultStatus.textContent = english ? 'Could not load the search index. Try again.' : '无法加载搜索索引，请重试。';
    }
  }
});
