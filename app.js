const statusLabels={current:"Основная идея актуальна",partial:"Частично актуально",stale:"Устарели цифры или процедуры",unassessed:"Недостаточно текста"};
const availabilityLabels={full_archive:"Полный текст доступен в Wayback",index_excerpt:"Есть индексные фрагменты; полного текста нет",title_only:"Подтверждена только запись sitemap"};
const search=document.querySelector("#search"),category=document.querySelector("#category"),freshness=document.querySelector("#freshness"),availability=document.querySelector("#availability"),grid=document.querySelector("#articles"),resultCount=document.querySelector("#result-count");
let data;
const escapeHTML=value=>String(value??"").replace(/[&<>"']/g,ch=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[ch]));
const dateLabel=value=>value?new Date(value+"T00:00:00").toLocaleDateString("ru-RU"):"не подтверждена";
const archiveLink=article=>article.archiveUrl||`https://web.archive.org/web/*/${encodeURI(article.originalUrl)}`;
function renderReferences(){document.querySelector("#reference-list").innerHTML=data.references.map(ref=>`<li><a href="${escapeHTML(ref.url)}" target="_blank" rel="noopener">${escapeHTML(ref.title)}</a></li>`).join("")}
function renderArticles(){
  const query=search.value.trim().toLocaleLowerCase("ru");
  let items=data.articles.filter(article=>{
    const refText=article.sourceIds.map(id=>data.references.find(ref=>ref.id===id)?.title||"").join(" ");
    const haystack=[article.title,article.category,article.summary,article.exposition,article.review,article.conclusion,refText].join(" ").toLocaleLowerCase("ru");
    return (!query||haystack.includes(query))&&(!category.value||article.category===category.value)&&(!freshness.value||article.freshness===freshness.value)&&(!availability.value||article.content===availability.value);
  });
  items.sort((a,b)=>{if(!a.publishedDate&&!b.publishedDate)return a.id-b.id;if(!a.publishedDate)return 1;if(!b.publishedDate)return -1;return b.publishedDate.localeCompare(a.publishedDate)});
  resultCount.textContent=`${items.length} из ${data.articles.length}`;
  if(!items.length){grid.innerHTML=`<p class="empty">Ничего не найдено. Попробуйте убрать один из фильтров.</p>`;return}
  grid.innerHTML=items.map(article=>{
    const refs=article.sourceIds.map(id=>data.references.find(ref=>ref.id===id)).filter(Boolean);
    const refList=refs.length?'<h4>Источники проверки</h4><ul class="source-links">'+refs.map(ref=>'<li><a href="'+escapeHTML(ref.url)+'" target="_blank" rel="noopener">'+escapeHTML(ref.title)+'</a></li>').join("")+'</ul>':"";
    return `<article class="card"><div class="card-head"><div><span class="category">${escapeHTML(article.category)}</span><h3>${article.id}. ${escapeHTML(article.title)}</h3></div><span class="status ${escapeHTML(article.freshness)}">${escapeHTML(statusLabels[article.freshness])}</span></div>
      <p class="summary">${escapeHTML(article.summary)}</p><div class="meta"><span>Публикация: ${escapeHTML(dateLabel(article.publishedDate))}</span><span>Проверено: ${escapeHTML(dateLabel(data.reviewDate))}</span></div>
      <span class="availability">${escapeHTML(availabilityLabels[article.content])}</span><details><summary>Изложение и проверка</summary>
      <h4>О чём материал</h4><p>${escapeHTML(article.exposition)}</p><h4>Что изменилось и что проверено</h4><p>${escapeHTML(article.review)}</p><h4>Вывод</h4><p>${escapeHTML(article.conclusion)}</p>
      ${refList}<a class="archive-link" href="${escapeHTML(archiveLink(article))}" target="_blank" rel="noopener">Открыть архивную запись ↗</a></details></article>`;
  }).join("");
}
async function start(){
  try{
    const response=await fetch("./data/articles.json");if(!response.ok)throw new Error("Не удалось загрузить каталог");data=await response.json();
    document.querySelector("#stat-total").textContent=data.catalog.count;document.querySelector("#stat-full").textContent=data.catalog.fullArchiveCount;document.querySelector("#stat-limited").textContent=data.catalog.indexOnlyCount;
    [...new Set(data.articles.map(item=>item.category))].sort((a,b)=>a.localeCompare(b,"ru")).forEach(name=>category.insertAdjacentHTML("beforeend",`<option value="${escapeHTML(name)}">${escapeHTML(name)}</option>`));
    renderReferences();renderArticles();[search,category,freshness,availability].forEach(control=>control.addEventListener("input",renderArticles));[category,freshness,availability].forEach(control=>control.addEventListener("change",renderArticles));
  }catch(error){grid.innerHTML=`<p class="error">${escapeHTML(error.message)}. Откройте страницу через GitHub Pages или локальный веб-сервер.</p>`}
}
start();
