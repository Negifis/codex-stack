#!/usr/bin/env python3
"""Render provenance tables offline, or compare the recorded sources with public HEADs."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from urllib.parse import quote
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "docs/SOURCES.md"


def read(name):
    return json.loads((ROOT / "catalog" / (name + ".json")).read_text(encoding="utf-8"))


def link(label, url):
    return f"[{label}]({url})"


def revision(repo, sha):
    return link(f"`{sha[:12]}`", repo["url"] + "/commit/" + sha)


def table(lines, title, rows):
    lines += ["", "| " + " | ".join(title) + " |", "| " + " | ".join(["---"] * len(title)) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(row) + " |")


def document():
    db = read("github")
    repos = db["sources"]
    refs = read("references")
    plugins = read("plugins")
    managed = read("managed-skills")
    mcp = read("mcp")
    packages = read("packages")
    mode = read("../integrations/code-mode/catalog")["upstreams"]
    lines = [
        "# Откуда берутся компоненты", "",
        f"Срез на {db['checked']}. Ссылки «проект» и «сейчас» ведут к авторам. "
        "Снимок указывает на конкретный коммит, по которому проверялся источник. "
        "Установленная версия может отличаться. Привязка к коммиту обязательна для загрузки справочников. "
        "Установщик никогда не запускает код из последней ветки автоматически.", "",
        "Таблицы собирает `python sources.py --write`. Файлы JSON в `catalog/` и "
        "`integrations/code-mode/catalog.json` служат источником данных. "
        "Команда `python sources.py --updates` сверяет GitHub и реестры пакетов без записи.", "",
        "## Подключения Codex", "",
        "`direct` означает основной профиль исходного стека. Переносимый профиль включает внешние "
        "серверы только явно. Для строк с именем профиля используйте `codex -p имя` после настройки доступа. "
        "Локальные адаптеры Jev и code-mode устанавливаются владельцем среды. Ссылка Jev ведёт к поставщику модели.",
    ]
    method = {"opt-in": "локальная настройка", "host": "среда Codex", "local": "свой адаптер",
              "profile": "именованный профиль"}
    table(lines, ("MCP", "Область", "Подключение", "Источник"), (
        (f"`{k}`", v["scope"], method[v["provision"]],
         link("провайдер" if k == "jev-workflow" else "документация" if k == "node_repl" else "источник",
              v["source"]) if v["source"] else "движок предоставляется отдельно")
        for k, v in mcp.items()))
    lines += ["", "## Серверы за code-mode", "",
              "Адреса, ключи, команды запуска и локальные политики доступа задаёт оператор. "
              "Все маршруты ленивые. Имена разрешённых и запрещённых инструментов сохранены в каталоге. "
              "Звёздочка означает, что на машине использовалась сборка или рабочая копия с локальными отличиями. "
              "Для DuckDB требуется собственная обёртка с разрешением только SELECT. Пакет MotherDuck служит зависимостью."]
    labels = {"adapter": "сервер", "dependency": "зависимость", "service": "продукт"}
    table(lines, ("Маршрут", "Транспорт", "Наблюдаемая версия", "Источники"), (
        (f"`{k}`", v["transport"], v.get("observedVersion", "сервис") + (" *" if v.get("localVariation") else ""),
         " · ".join(link(labels[s["kind"]], s["url"]) for s in v["sources"])) for k, v in mode.items()))
    lines += ["", "## Плагины", "",
              "Столбец «Активен» отражает исходный профиль. Доступность каталога и версии зависят от клиента и аккаунта. "
              "Для управляемых компонентов ссылка на документацию описывает способ получения. "
              "Приложения ищите в [каталоге ChatGPT](https://chatgpt.com/plugins) по имени. "
              "Семь закрытых подключений обозначены только по назначению. Их реальные имена, "
              "адреса, идентификаторы и реквизиты остаются у владельца.",
              "", "Включайте только нужные варианты. Прямой Context7 основной, приложение служит резервом. "
              "Установленный Claude-вариант отключён. В Windows сборка TokenEconomizer регистрируется отдельно "
              "под именем `tokeneconomizer-codex-windows`. Выберите одну установку для каждого профиля."]
    methods = {"host": "клиент", "remote": "каталог", "private-slot": "свой доступ",
               "external": "внешний", "directory": "приложение", "adapter": "локальная сборка"}
    table(lines, ("Имя", "Каталог", "Версия", "Активен", "Поставка", "Источник"), (
        (f"`{p['name']}`", p["market"], p.get("observedVersion") or "—", "да" if p["enabled"] else "нет",
         methods[p["method"]], link("документация" if p["source"].startswith("https://learn.") else "источник",
                                    p["source"]) + (" · " + link("сервис", p["service"]) if "service" in p else "")
         if p["source"] else "закрытый")
        for p in plugins))
    lines += ["", "### Зарегистрированные Git-каталоги", "",
              "Показаны ревизии локальной регистрации и состояние публичной ветки при сверке. "
              "Для отключённых плагинов обновление каталога не означает согласия на запуск."]
    rows = []
    for key, meta in read("marketplaces").items():
        repo = repos[meta["source"]]
        rows.append((link(key, repo["url"]), revision(repo, meta["observedLocalRevision"]),
                     revision(repo, repo["observedHead"])))
    table(lines, ("Каталог", "Локальная ревизия", "Публичная ветка"), rows)
    lines += ["", "## Навыки из клиента и плагинов", "",
              "Список получен через `skills/list`. Указано доступное множество, включая навыки с явным вызовом. "
              "Имена из двух поставок visualize объединены в одно пространство. Эти материалы устанавливает их поставщик."]
    table(lines, ("Владелец", "Количество", "Имена"), (
        (f"`{k}`", str(len(items)), ", ".join(f"`{name}`" for name in items))
        for k, items in managed.items()))
    lines += ["", "## Локальные навыки", "",
              "У каждой записи есть собственная короткая инструкция для Codex. Если указан внешний источник, "
              "инструкция описывает выбор и границы применения. Внешний текст загружается отдельно. "
              "Для Cursor указана документация продукта, встроенные навыки поставляются с редактором. "
              "Файлы без проверяемого внешнего происхождения представлены локальными инструкциями."]
    rows = []
    for k, v in read("skills").items():
        note = "правило стека"
        if "reference" in v:
            ref = refs[v["reference"]]
            repo = repos[ref["source"]]
            note = link("оригинал", f"{repo['url']}/blob/{repo['branch']}/{ref['entry']}")
        elif v.get("host") == "Cursor":
            note = link("Cursor", "https://cursor.com/changelog/2-4")
        elif v.get("workflow"):
            source = v["workflow"]
            note = link("провайдер", mcp["jev-workflow"]["source"]) if source == "jev" else link(source, repos[source]["url"])
        elif v.get("sourceStatus") == "local-only":
            note = "локальная инструкция, источник не подтверждён"
        rows.append((f"`{k}`", v["mode"], note))
    table(lines, ("Имя", "Режим", "Ориентир"), rows)
    lines += ["", "## Внешние справочники", "",
              "Выборочная загрузка через `python stack.py refs --home ПУТЬ --name ИМЯ`. "
              "Файлы остаются в `stack/references/ИМЯ/`. Только Markdown, у каждого файла есть SHA-256. "
              "Содержимое внешних документов следует проверять до применения."]
    rows = []
    for k, ref in refs.items():
        repo = repos[ref["source"]]
        base = repo["url"] + "/blob/"
        rows.append((f"`{k}`", str(len(ref["docs"])),
                     link("сейчас", base + repo["branch"] + "/" + ref["entry"]),
                     link("снимок", base + repo["observedHead"] + "/" + ref["entry"])))
    table(lines, ("Имя", "Файлов", "Ветка", "Закреплённая версия"), rows)
    lines += ["", "## Пакеты", "",
              "Приведена версия из профиля, команды запуска или рецепта сборки и отдельно версия в реестре на дату сверки. "
              "Совместимость обновлений требует проверки. Базовый установщик использует только "
              "[стандартную библиотеку Python](https://docs.python.org/3/). Для GitLab CLI см. "
              "[glab](https://gitlab.com/gitlab-org/cli), для Obsidian — [официальный CLI](https://obsidian.md/help/cli)."]
    table(lines, ("Пакет", "Использовался", "В реестре"), (
        (link(f"`{k}`", v["url"]), v["observedVersion"], v["registryVersion"]) for k, v in packages.items()))
    lines += ["", "## Проекты и источники на GitHub", "",
              "Здесь также перечислены примеры и инструменты проверки. Это список происхождения, "
              "установка всех проектов не требуется. Имена ролей и специализации имеют ориентиры "
              "в agent-patterns, geo, marketing и team-mode. Правила ролей адаптированы для этого стека. "
              "stack-origin указывает на предшествующую конфигурацию. Официальные зависимости и справочные "
              "материалы остаются у их авторов и распространяются на их условиях."]
    table(lines, ("Ключ", "Проект", "Ветка", "Снимок"), (
        (f"`{k}`", link(repo["url"][19:], repo["url"]), f"`{repo['branch']}`",
         revision(repo, repo["observedHead"])) for k, repo in repos.items()))
    return "\n".join(lines) + "\n"


def probe(job):
    name, src = job
    try:
        if "observedHead" in src:
            url = src["url"]
            if not re.fullmatch(r"https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", url):
                raise ValueError("not a public GitHub URL")
            env = {k: v for k, v in os.environ.items()
                   if not k.upper().startswith("GIT_") and k.upper() != "SSH_ASKPASS"}
            env.update(GIT_TERMINAL_PROMPT="0", GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
            cmd = ["git", "-c", "credential.helper=", "-c", "http.followRedirects=false",
                   "ls-remote", "--symref", url + ".git", "HEAD"]
            with tempfile.TemporaryDirectory(prefix="upstream-check-") as scratch:
                # Never read an enclosing checkout's rewrites, helpers or HTTP headers.
                directory = Path(scratch).resolve()
                env["GIT_CEILING_DIRECTORIES"] = str(directory.parent)
                response = subprocess.run(cmd, capture_output=True, env=env, encoding="utf-8",
                                          cwd=directory, check=True, timeout=30)
            match = re.fullmatch(r"ref: refs/heads/(.+)\tHEAD\n([0-9a-f]{40})\tHEAD\n?", response.stdout)
            if not match:
                raise ValueError("unexpected HEAD")
            before = src["branch"] + "@" + src["observedHead"]
            after = match[1] + "@" + match[2]
        else:
            url = ("https://pypi.org/pypi/" + quote(name) + "/json" if src["url"].startswith("https://pypi.org/")
                   else "https://registry.npmjs.org/" + quote(name, safe="@") + "/latest")
            with urlopen(url, timeout=20) as reply:
                data = json.load(reply)
            before = src["registryVersion"]
            after = data.get("info", data)["version"]
        return name, before, after
    except (OSError, ValueError, KeyError, subprocess.SubprocessError):
        return name, None, None


def updates(names):
    jobs = {**{"github/" + k: v for k, v in read("github")["sources"].items()}, **read("packages")}
    if names and not set(names) <= jobs.keys():
        print("Use github/<source key> or an exact package name.", file=sys.stderr)
        return 2
    selected = [(k, jobs[k]) for k in sorted(set(names or jobs))]
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(probe, selected))
    changed = failed = 0
    for name, old, new in results:
        if old is None:
            failed += 1
            print("unavailable", name)
        elif old != new:
            changed += 1
            print("changed", name, old, "->", new)
    print(f"{len(results)} checked, {changed} changed, {failed} unavailable. No files updated.")
    return 2 if failed else 1 if changed else 0


def compare_plugins(data):
    """Compare only public IDs. Never log unknown names, values or source paths."""
    installed = data.get("installed") if isinstance(data, dict) else None
    if not isinstance(installed, list) or not all(isinstance(p, dict) and
            isinstance(p.get("name"), str) and isinstance(p.get("marketplaceName"), str) and
            isinstance(p.get("enabled"), bool) for p in installed):
        raise ValueError("unexpected plugin list")
    current = {(p["name"], p["marketplaceName"]): p for p in installed if p.get("enabled")}
    checked = missing = unexpected = different = manual = 0
    for spec in read("plugins"):
        if spec["method"] in {"directory", "private-slot"}:
            manual += 1
            continue
        name, market = spec["name"], spec["market"]
        keys = [(name, market)]
        if "portableMarket" in spec:
            keys.append((name, spec["portableMarket"]))
        hits = [current[key] for key in keys if key in current]
        checked += 1
        if len(hits) > 1 or (hits and not spec["enabled"]):
            unexpected += 1
            print("unexpected activation", f"{name}@{market}")
        elif not hits and spec["enabled"]:
            missing += 1
            print("not active", f"{name}@{market}")
        elif hits and spec.get("observedVersion") and hits[0].get("version") != spec["observedVersion"]:
            different += 1
            print("version differs", f"{name}@{market}")
    print(f"{checked} named entries, {missing} missing, {unexpected} unexpected, "
          f"{different} version changes, {manual} manual checks")
    return int(bool(missing or unexpected or different))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="regenerate docs/SOURCES.md from local metadata")
    mode.add_argument("--check", action="store_true", help="check the generated document offline (default)")
    mode.add_argument("--plugins", action="store_true", help="read codex plugin list --json from stdin")
    mode.add_argument("--updates", nargs="*", help="compare selected GitHub sources and packages, or all")
    args = parser.parse_args()
    if args.plugins:
        try:
            return compare_plugins(json.load(sys.stdin.buffer))
        except (ValueError, OSError):
            print("Expected codex plugin list --json on stdin.", file=sys.stderr)
            return 2
    if args.updates is not None:
        return updates(args.updates)
    content = document()
    if args.write:
        OUTPUT.parent.mkdir(exist_ok=True)
        OUTPUT.write_text(content, encoding="utf-8", newline="\n")
    if not OUTPUT.exists() or OUTPUT.read_text(encoding="utf-8") != content:
        print("Run python sources.py --write after reviewing source changes.", file=sys.stderr)
        return 1
    print("Source index matches the catalogs.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
