import html
import json
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "data" / "articles.json").read_text(encoding="utf-8"))
REVIEW_DATE = DATA["reviewDate"]

FRESHNESS = {
    "current": "Основная идея актуальна",
    "partial": "Частично актуально",
    "stale": "Устарели цифры или процедуры",
    "unassessed": "Недостаточно текста",
}
CONTENT = {
    "full_archive": "Полный текст найден в Wayback Machine",
    "index_excerpt": "Доступны индексные фрагменты, но не полный текст",
    "title_only": "Подтверждена только запись в архивном sitemap",
}


def archive_url(article):
    if article.get("archiveUrl"):
        return article["archiveUrl"]
    return "https://web.archive.org/web/*/" + quote(article["originalUrl"], safe=":/")


def source_items(article):
    refs = {item["id"]: item for item in DATA["references"]}
    return [refs[key] for key in article["sourceIds"] if key in refs]


def markdown_link(label, url):
    safe_label = label.replace("]", "\\]")
    return f"[{safe_label}]({url})"


def build_markdown():
    lines = [
        "# Инвестиции в Польше: архив и проверка",
        "",
        f"**Дата проверки актуальности:** {REVIEW_DATE}.",
        "",
        "Русскоязычная электронная книга по публикациям inpoland-invest.pl. Пересказ подготовлен своими словами; исходные статьи целиком не воспроизводятся.",
        "",
        "## Что удалось найти",
        "",
        "Архивный post-sitemap содержит 28 адресов публикаций. Дополнительно найдена отдельная статья о подборке ETF, захваченная Wayback в мае 2025 года. Полный текст найден у 12 из 29 публикаций; по 17 доступны только индексные фрагменты или заголовок.",
        "",
        "Главная страница inpoland-invest.pl на дату проверки показывала постороннее казино-содержимое. Поэтому здесь даны архивные ссылки, а не переходы на нынешнюю главную страницу.",
        "",
        "Даты публикации помечены как неподтверждённые, если их не удалось подтвердить метаданными архивной страницы или индексированной записью. Дата проверки для всех глав — 4 декабря 2026 года.",
        "",
        "## Как читать оценки",
        "",
        "- «Частично актуально» означает, что общий принцип может сохранять смысл, но детали зависят от налогового года, брокера, продукта или рынка.",
        "- «Устарели цифры или процедуры» означает, что исторические комиссии, списки продуктов либо правила нельзя использовать как сегодняшнюю инструкцию.",
        "- «Недостаточно текста» означает, что найден только заголовок; выводы статьи не приписываются автору.",
        "- Эта книга справочная и не является персональной налоговой или инвестиционной рекомендацией.",
        "",
        "## Каталог",
        "",
        "| № | Публикация | Дата публикации | Актуальность | Доступность текста |",
        "|---:|---|---|---|---|",
    ]
    for article in DATA["articles"]:
        pub = article.get("publishedDate") or "не подтверждена"
        lines.append(f"| {article['id']} | {article['title']} | {pub} | {FRESHNESS[article['freshness']]} | {CONTENT[article['content']]} |")

    for article in DATA["articles"]:
        pub = article.get("publishedDate") or "не подтверждена"
        lines += [
            "",
            "---",
            "",
            f"## {article['id']:02d}. {article['title']}",
            "",
            f"> **Кратко.** {article['summary']}",
            "",
            f"**Тема:** {article['category']}  ",
            f"**Дата публикации:** {pub}. {article['dateBasis']}  ",
            f"**Доступность исходного текста:** {CONTENT[article['content']]}.  ",
            f"**Проверка актуальности:** {REVIEW_DATE}.",
            "",
            "### Изложение",
            "",
            article["exposition"],
            "",
            "### Что изменилось и что проверено",
            "",
            article["review"],
            "",
            "### Вывод",
            "",
            article["conclusion"],
            "",
            "### Архивная запись",
            "",
            markdown_link("Открыть архивную запись", archive_url(article)),
            "",
            "### Источники",
            "",
        ]
        refs = source_items(article)
        if refs:
            lines.extend(f"- {markdown_link(ref['title'], ref['url'])}" for ref in refs)
        else:
            lines.append("- Полный исходный текст не найден; оценка ограничена данными sitemap.")

    lines += ["", "---", "", "## Сводный список источников", ""]
    lines.extend(f"- {markdown_link(ref['title'], ref['url'])}" for ref in DATA["references"])
    lines += ["", "## Ограничения", "", DATA["catalog"]["basis"], "", DATA["catalog"]["liveDomainNote"], ""]
    return "\n".join(lines)


def link_html(label, url):
    return f'<a href="{html.escape(url, quote=True)}" target="_blank" rel="noopener">{html.escape(label)}</a>'


def build_html():
    chunks = ["""<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Инвестиции в Польше: архив и проверка</title>
<style>
@page { size: A4; margin: 18mm 17mm 20mm; @bottom-right { content: "Стр. " counter(page); color: #64716b; font: 9pt "Segoe UI", Arial, sans-serif; } }
* { box-sizing: border-box; }
body { color: #17221f; font: 10.2pt/1.53 "Segoe UI", Arial, sans-serif; }
h1,h2 { font-family: Georgia, "Times New Roman", serif; color: #103b33; }
h1 { font-size: 30pt; line-height: 1.08; margin: 0 0 14pt; }
h2 { font-size: 18pt; line-height: 1.2; margin: 0 0 10pt; }
h3 { font-size: 11pt; text-transform: uppercase; letter-spacing: .04em; color: #53645d; margin: 15pt 0 4pt; }
p { margin: 5pt 0 9pt; }
a { color: #164e42; text-decoration: underline; text-underline-offset: 2px; overflow-wrap: anywhere; }
.cover { min-height: 255mm; display: flex; flex-direction: column; justify-content: center; break-after: page; page-break-after: always; }
.eyebrow { color: #825c17; font-size: 9pt; text-transform: uppercase; letter-spacing: .12em; font-weight: 700; }
.lead { font-size: 13pt; max-width: 150mm; }
.note { background: #fff8e9; border-left: 4px solid #c28b36; padding: 9pt 12pt; margin: 12pt 0; }
.small { color: #62706b; font-size: 8.7pt; }
.chapter { break-before: page; page-break-before: always; }
.chapter-number { color: #825c17; font-weight: 700; font-size: 9pt; }
.summary { background: #edf2eb; border-radius: 5pt; padding: 9pt 11pt; margin: 10pt 0 14pt; }
.summary strong { color: #164e42; }
.meta { color: #62706b; font-size: 8.6pt; border-bottom: 1px solid #dce2dc; padding-bottom: 7pt; }
ul { padding-left: 17pt; } li { margin: 3pt 0; }
.sources { font-size: 8.7pt; }
.all-sources { break-before: page; page-break-before: always; }
table { border-collapse: collapse; width: 100%; font-size: 8pt; }
th,td { border-bottom: 1px solid #dce2dc; text-align: left; vertical-align: top; padding: 4pt; }
thead { display: table-header-group; }
</style></head><body>"""]
    chunks.append(f"""<section class="cover">
<p class="eyebrow">Архив публикаций · Польша · 2022–2025</p>
<h1>Инвестиции в Польше:<br>архив и проверка</h1>
<p class="lead">Книга по 29 найденным публикациям inpoland-invest.pl: краткое резюме, самостоятельное изложение, проверка актуальности и вывод.</p>
<p><strong>Проверено:</strong> 4 декабря 2026 года.</p>
<div class="note"><strong>Охват:</strong> 28 адресов из архивного sitemap и одна дополнительная статья из архивного снимка мая 2025 года. Полный текст доступен для 12 публикаций; по 17 остались индексные фрагменты или заголовки.</div>
<p class="small">Тексты исходных публикаций не копируются целиком. Недоступные утверждения не восстанавливаются по догадке.</p>
</section>
<section class="intro"><h2>Как читать книгу</h2>
<p>Для каждой публикации отдельно указаны дата выпуска, если ее удалось подтвердить, доступность исходного текста и дата проверки. Архивная ссылка ведет в Wayback Machine. Если сохраненного полного текста нет, это прямо отмечено; краткая заметка в таком случае описывает только подтвержденную тему.</p>
<p>Материал — справочный обзор, а не персональная налоговая или инвестиционная рекомендация. Налоговые и брокерские условия сверяйте по документам за год и договору, которые относятся к вашей ситуации.</p>
<p><strong>Главная страницы исходного домена на 4 декабря 2026 года показывала постороннее казино-содержимое.</strong> В книге используются архивные ссылки.</p>
</section>""")
    for article in DATA["articles"]:
        pub = article.get("publishedDate") or "не подтверждена"
        refs = source_items(article)
        refs_html = "".join(f"<li>{link_html(ref['title'],ref['url'])}</li>" for ref in refs)
        if not refs_html:
            refs_html = "<li>Полный исходный текст не найден; оценка ограничена данными sitemap.</li>"
        chunks.append(f"""<article class="chapter">
<p class="chapter-number">ПУБЛИКАЦИЯ {article['id']:02d} · {html.escape(article['category'].upper())}</p>
<h2>{html.escape(article['title'])}</h2>
<div class="summary"><strong>Кратко.</strong> {html.escape(article['summary'])}</div>
<p class="meta"><strong>Дата публикации:</strong> {html.escape(pub)}. {html.escape(article['dateBasis'])}<br>
<strong>Исходный текст:</strong> {html.escape(CONTENT[article['content']])}.<br>
<strong>Актуальность:</strong> {html.escape(FRESHNESS[article['freshness']])}. Проверено {REVIEW_DATE}.</p>
<h3>Изложение</h3><p>{html.escape(article['exposition'])}</p>
<h3>Что изменилось и что проверено</h3><p>{html.escape(article['review'])}</p>
<h3>Вывод</h3><p>{html.escape(article['conclusion'])}</p>
<h3>Архивная запись</h3><p>{link_html('Открыть архивную запись',archive_url(article))}</p>
<h3>Источники</h3><ul class="sources">{refs_html}</ul>
</article>""")
    all_refs = "".join(f"<li>{link_html(ref['title'],ref['url'])}</li>" for ref in DATA["references"])
    chunks.append(f"""<section class="all-sources"><h2>Сводный список источников</h2><p>Официальные налоговые справки и законы, брокерские тарифы, документы фондов и первоисточники книг.</p><ul class="sources">{all_refs}</ul>
<h2>Ограничения каталога</h2><p>{html.escape(DATA['catalog']['basis'])}</p><p>{html.escape(DATA['catalog']['liveDomainNote'])}</p></section></body></html>""")
    return "\n".join(chunks)


(ROOT / "inpoland-invest-guide.md").write_text(build_markdown(), encoding="utf-8")
(ROOT / "inpoland-invest-guide.html").write_text(build_html(), encoding="utf-8")
print("Созданы inpoland-invest-guide.md и inpoland-invest-guide.html")
