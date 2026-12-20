# Откуда берутся компоненты

Срез на 2026-12-20. Ссылки «проект» и «сейчас» ведут к авторам. Снимок указывает на конкретный коммит, по которому проверялся источник. Установленная версия может отличаться. Привязка к коммиту обязательна для загрузки справочников. Установщик никогда не запускает код из последней ветки автоматически.

Таблицы собирает `python sources.py --write`. Файлы JSON в `catalog/` и `integrations/code-mode/catalog.json` служат источником данных. Команда `python sources.py --updates` сверяет GitHub и реестры пакетов без записи.

## Подключения Codex

`direct` означает основной профиль исходного стека. Переносимый профиль включает внешние серверы только явно. Для строк с именем профиля используйте `codex -p имя` после настройки доступа. Локальные адаптеры Jev и code-mode устанавливаются владельцем среды. Ссылка Jev ведёт к поставщику модели.

| MCP | Область | Подключение | Источник |
| --- | --- | --- | --- |
| `chrome-devtools` | direct | локальная настройка | [источник](https://github.com/ChromeDevTools/chrome-devtools-mcp) |
| `context7` | direct | локальная настройка | [источник](https://github.com/upstash/context7) |
| `node_repl` | direct | среда Codex | [документация](https://learn.chatgpt.com/docs/plugins) |
| `jev-workflow` | direct | свой адаптер | [провайдер](https://opencode.ai/docs/console/go/) |
| `code-mode` | direct | свой адаптер | движок предоставляется отдельно |
| `figma` | figma | именованный профиль | [источник](https://developers.figma.com/docs/figma-mcp-server/) |
| `openaiDeveloperDocs` | openai-docs | именованный профиль | [источник](https://developers.openai.com/learn/docs-mcp) |
| `gitlab` | gitlab | локальная настройка | [источник](https://docs.gitlab.com/user/model_context_protocol/mcp_server/) |
| `notebooklm-mcp` | notebook | именованный профиль | [источник](https://github.com/jacob-bd/gemini-notebook-mcp-cli) |

## Серверы за code-mode

Адреса, ключи, команды запуска и локальные политики доступа задаёт оператор. Все маршруты ленивые. Имена разрешённых и запрещённых инструментов сохранены в каталоге. Звёздочка означает, что на машине использовалась сборка или рабочая копия с локальными отличиями. Для DuckDB требуется собственная обёртка с разрешением только SELECT. Пакет MotherDuck служит зависимостью.

| Маршрут | Транспорт | Наблюдаемая версия | Источники |
| --- | --- | --- | --- |
| `serena` | stdio | v2.1.0 | [сервер](https://github.com/oraios/serena) |
| `codebase-memory` | stdio | 0.12.1 | [сервер](https://github.com/DeusData/codebase-memory-mcp) |
| `gitlab` | stdio | 2.3.30 | [сервер](https://github.com/zereight/gitlab-mcp) · [продукт](https://docs.gitlab.com/api/rest/) |
| `deepwiki` | streamable-http | сервис | [сервер](https://docs.devin.ai/work-with-devin/deepwiki-mcp) |
| `notebooklm-mcp` | stdio | 0.11.4 | [сервер](https://github.com/jacob-bd/gemini-notebook-mcp-cli) · [продукт](https://support.google.com/gemininotebook/) |
| `v8std` | streamable-http | сервис | [сервер](https://github.com/zeegin/v8std) · [продукт](https://v8std.ru/mcp/) |
| `1c-syntax-helper` | streamable-http | 39c9a81335bb * | [сервер](https://github.com/Antonio1C/1c-syntax-helper-mcp) · [продукт](https://1c-dn.com/1c_enterprise/1c_programming_language/) |
| `bsl-ls` | stdio | 1.0.7 | [сервер](https://github.com/1c-syntax/bsl-language-server) |
| `b24-dev-mcp` | streamable-http | сервис | [сервер](https://github.com/bitrix24/mcp-rest-doc) · [продукт](https://apidocs.bitrix24.com/ai-tools/mcp.html) |
| `duckdb` | stdio | 1.1.1 | [зависимость](https://github.com/motherduckdb/mcp-server-motherduck) · [продукт](https://duckdb.org/docs/current/sql/introduction) |
| `exa` | stdio | 3.5.1 | [сервер](https://github.com/exa-labs/exa-mcp-server) · [продукт](https://exa.ai/docs/search/quickstart) |
| `kubernetes` | stdio | v0.1.3 | [сервер](https://github.com/containers/kubernetes-mcp-server) · [продукт](https://kubernetes.io/docs/reference/using-api/) |
| `grafana` | stdio | v2.3.0+dirty * | [сервер](https://github.com/grafana/mcp-grafana) · [продукт](https://grafana.com/docs/grafana/latest/developer-resources/api-reference/http-api/) |
| `nomad` | stdio | v1.4.0 | [сервер](https://github.com/suyash1603/nomad-mcp-server) · [продукт](https://developer.hashicorp.com/nomad/api-docs) |
| `proxmox` | stdio | 1.4.4 | [сервер](https://github.com/GethosTheWalrus/proxmox-mcp) · [продукт](https://www.proxmox.com/en/about/open-source/developers#proxmox-api) |
| `zabbix` | stdio | V2.0.0 | [сервер](https://github.com/mpeirone/zabbix-mcp-server) · [продукт](https://www.zabbix.com/documentation/current/en/manual/api) |
| `mssql` | stdio | 2.0.3 | [сервер](https://github.com/PiyapatRag/mssql-mcp-server) · [продукт](https://learn.microsoft.com/en-us/sql/sql-server/) |
| `atlassian` | stdio | 0.24.7 | [сервер](https://github.com/sooperset/mcp-atlassian) · [продукт](https://developer.atlassian.com/cloud/jira/platform/rest/v3/intro/) · [продукт](https://developer.atlassian.com/cloud/confluence/rest/v2/intro/) |
| `bitrix24` | stdio | db97cb41e747 * | [сервер](https://github.com/bit2beat/bitrix24-mcp) · [продукт](https://apidocs.bitrix24.com/) |
| `shadcn` | stdio | 4.24.1 | [сервер](https://github.com/shadcn-ui/ui) · [сервер](https://ui.shadcn.com/docs/mcp) |
| `ssh` | stdio | 2.30.0 | [сервер](https://github.com/tufantunc/ssh-mcp) · [продукт](https://www.openssh.org/manual.html) |

## Плагины

Столбец «Активен» отражает исходный профиль. Доступность каталога и версии зависят от клиента и аккаунта. Для управляемых компонентов ссылка на документацию описывает способ получения. Приложения ищите в [каталоге ChatGPT](https://chatgpt.com/plugins) по имени. Семь закрытых подключений обозначены только по назначению. Их реальные имена, адреса, идентификаторы и реквизиты остаются у владельца.

Включайте только нужные варианты. Прямой Context7 основной, приложение служит резервом. Установленный Claude-вариант отключён. В Windows сборка TokenEconomizer регистрируется отдельно под именем `tokeneconomizer-codex-windows`. Выберите одну установку для каждого профиля.

| Имя | Каталог | Версия | Активен | Поставка | Источник |
| --- | --- | --- | --- | --- | --- |
| `finance-1` | account-managed | — | да | свой доступ | закрытый |
| `finance-2` | account-managed | — | да | свой доступ | закрытый |
| `git-service-1` | account-managed | — | да | свой доступ | закрытый |
| `messaging-1` | account-managed | — | да | свой доступ | закрытый |
| `messaging-2` | account-managed | — | да | свой доступ | закрытый |
| `travel-1` | account-managed | — | да | свой доступ | закрытый |
| `travel-2` | account-managed | — | да | свой доступ | закрытый |
| `design` | claude-cowork | 1.2.0 | нет | внешний | [источник](https://github.com/anthropics/knowledge-work-plugins/tree/main/design) |
| `claude-code-setup` | claude-plugins-official | 1.0.1 | нет | внешний | [источник](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/claude-code-setup) |
| `code-simplifier` | claude-plugins-official | 1.0.0 | нет | внешний | [источник](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/code-simplifier) |
| `context7` | claude-plugins-official | — | нет | внешний | [источник](https://github.com/anthropics/claude-plugins-official/tree/main/external_plugins/context7) |
| `frontend-design` | claude-plugins-official | 1.1.1 | нет | внешний | [источник](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/frontend-design) |
| `browser` | openai-bundled | 26.1215.41732 | да | клиент | [документация](https://learn.chatgpt.com/docs/plugins) |
| `chrome` | openai-bundled | 26.1215.41732 | да | клиент | [документация](https://learn.chatgpt.com/docs/plugins) |
| `codex-app-tools` | openai-bundled | 26.1215.41732 | да | клиент | [документация](https://learn.chatgpt.com/docs/plugins) |
| `computer-use` | openai-bundled | 26.1215.41732 | да | клиент | [документация](https://learn.chatgpt.com/docs/plugins) |
| `plan` | openai-bundled | 0.45.2 | да | клиент | [документация](https://learn.chatgpt.com/docs/plugins) |
| `unified-computer-use` | openai-bundled | 26.1215.41732 | да | клиент | [документация](https://learn.chatgpt.com/docs/plugins) |
| `visualize` | openai-bundled | 1.1.0 | да | клиент | [документация](https://learn.chatgpt.com/docs/plugins) |
| `codex` | openai-codex | 1.0.6 | нет | внешний | [источник](https://github.com/openai/codex-plugin-cc) |
| `Context7` | openai-curated-remote | 1.0.0 | да | приложение | [источник](https://github.com/upstash/context7) |
| `Mobbin` | openai-curated-remote | 1.5.0 | да | приложение | [источник](https://mobbin.com/blog/how-to-use-mobbin-mcp) |
| `defense-factory` | openai-curated-remote | 0.1.19 | да | каталог | [источник](https://github.com/openai/plugins/tree/main/plugins/defense-factory) |
| `figma` | openai-curated-remote | 28.0.0 | да | каталог | [источник](https://github.com/openai/plugins/tree/main/plugins/figma) |
| `github` | openai-curated-remote | 0.1.13-77c10e110b37 | да | каталог | [источник](https://github.com/openai/plugins/tree/main/plugins/github) |
| `gmail` | openai-curated-remote | 0.1.10 | да | каталог | [источник](https://github.com/openai/plugins/tree/main/plugins/gmail) |
| `google-calendar` | openai-curated-remote | 1.2.7 | да | каталог | [источник](https://github.com/openai/plugins/tree/main/plugins/google-calendar) |
| `google-contacts` | openai-curated-remote | 1.0.0 | да | каталог | [документация](https://learn.chatgpt.com/docs/plugins) · [сервис](https://developers.google.com/people/v1/contacts) |
| `google-drive` | openai-curated-remote | 0.1.32 | да | каталог | [источник](https://github.com/openai/plugins/tree/main/plugins/google-drive) |
| `openai-templates` | openai-curated-remote | 0.1.1 | да | каталог | [документация](https://learn.chatgpt.com/docs/plugins) |
| `pages` | openai-curated-remote | 0.1.50 | да | каталог | [документация](https://learn.chatgpt.com/docs/plugins) |
| `plugin-creator` | openai-curated-remote | 0.1.28 | да | каталог | [документация](https://learn.chatgpt.com/docs/plugins) |
| `plugin-management` | openai-curated-remote | 0.1.2-proactive.1 | да | каталог | [документация](https://learn.chatgpt.com/docs/plugins) |
| `product-design` | openai-curated-remote | 0.1.57 | да | каталог | [источник](https://github.com/openai/plugins/tree/main/plugins/product-design) |
| `sales` | openai-curated-remote | 1.1.7 | да | каталог | [документация](https://learn.chatgpt.com/docs/plugins) |
| `sites` | openai-curated-remote | 1.1.7 | да | каталог | [документация](https://learn.chatgpt.com/docs/plugins) |
| `video-tool` | openai-curated-remote | 0.3.6 | да | каталог | [документация](https://learn.chatgpt.com/docs/plugins) |
| `visualize` | openai-curated-remote | 1.1.1 | да | каталог | [документация](https://learn.chatgpt.com/docs/plugins) |
| `work-pets` | openai-curated-remote | 0.1.10 | да | каталог | [документация](https://learn.chatgpt.com/docs/plugins) |
| `write-like-me` | openai-curated-remote | 0.1.1 | да | каталог | [документация](https://learn.chatgpt.com/docs/plugins) |
| `documents` | openai-primary-runtime | 26.1218.11356 | да | клиент | [документация](https://learn.chatgpt.com/docs/plugins) |
| `pdf` | openai-primary-runtime | 26.1218.11356 | да | клиент | [документация](https://learn.chatgpt.com/docs/plugins) |
| `presentations` | openai-primary-runtime | 26.1218.11356 | да | клиент | [документация](https://learn.chatgpt.com/docs/plugins) |
| `spreadsheets` | openai-primary-runtime | 26.1218.11356 | да | клиент | [документация](https://learn.chatgpt.com/docs/plugins) |
| `template-creator` | openai-primary-runtime | 26.1218.11356 | да | клиент | [документация](https://learn.chatgpt.com/docs/plugins) |
| `cc` | sendbird | 2.1.0 | нет | внешний | [источник](https://github.com/sendbird/codex-marketplace) |
| `tokeneconomizer` | tokeneconomizer | 0.1.0 | да | локальная сборка | [источник](https://github.com/microsoft/TokenEconomizer) |

### Зарегистрированные Git-каталоги

Показаны ревизии локальной регистрации и состояние публичной ветки при сверке. Для отключённых плагинов обновление каталога не означает согласия на запуск.

| Каталог | Локальная ревизия | Публичная ветка |
| --- | --- | --- |
| [openai-codex](https://github.com/openai/codex-plugin-cc) | [`db52e28f4d9d`](https://github.com/openai/codex-plugin-cc/commit/db52e28f4d9ded852ab3942cea316258ae4ef346) | [`db52e28f4d9d`](https://github.com/openai/codex-plugin-cc/commit/db52e28f4d9ded852ab3942cea316258ae4ef346) |
| [claude-plugins-official](https://github.com/anthropics/claude-plugins-official) | [`3b600518a637`](https://github.com/anthropics/claude-plugins-official/commit/3b600518a637492d37c9877aeb49c2a55d939c04) | [`c9308d8f85c0`](https://github.com/anthropics/claude-plugins-official/commit/c9308d8f85c0dd11919e9c9620743e5246980241) |
| [sendbird](https://github.com/sendbird/codex-marketplace) | [`b614ba66b819`](https://github.com/sendbird/codex-marketplace/commit/b614ba66b8194f71a4c5e64c916a91fc2f8ee600) | [`0305e8da4798`](https://github.com/sendbird/codex-marketplace/commit/0305e8da4798a10144c549abaedefd98e8df48a9) |

## Навыки из клиента и плагинов

Список получен через `skills/list`. Указано доступное множество, включая навыки с явным вызовом. Имена из двух поставок visualize объединены в одно пространство. Эти материалы устанавливает их поставщик.

| Владелец | Количество | Имена |
| --- | --- | --- |
| `Mobbin` | 4 | `best-practices`, `plain-writing`, `redesign-screen`, `search` |
| `codex-system` | 6 | `create-statusline`, `imagegen`, `openai-docs`, `review-agent`, `skill-creator`, `skill-installer` |
| `computer-use` | 1 | `computer-use` |
| `defense-factory` | 25 | `assess-patch-risk`, `attack-path-analysis`, `check-skills`, `cloud-findings`, `codex-security-cloud`, `deep-security-scan`, `define-security-policy`, `finding-discovery`, `fix-finding`, `local-deep-security-scan`, `local-security-diff-scan`, `local-security-scan`, `optimize-container`, `propose-security-hardening`, `publish-findings`, `resolve-dependency-alert`, `security-diff-scan`, `security-scan`, `threat-model`, `threat-model-visualize`, `track-findings`, `triage-finding`, `validation`, `verify-fix`, `vulnerability-writeup` |
| `documents` | 1 | `documents` |
| `figma` | 19 | `figma-3d-transforms`, `figma-add-prototyping`, `figma-code-connect`, `figma-code-workflows`, `figma-create-new-file`, `figma-design-to-code`, `figma-generate-design`, `figma-generate-diagram`, `figma-generate-library`, `figma-generative-plugins`, `figma-implement-motion`, `figma-shaders`, `figma-spec`, `figma-swiftui`, `figma-use`, `figma-use-figjam`, `figma-use-motion`, `figma-use-slides`, `figma-weave-workflows` |
| `google-drive` | 5 | `google-docs`, `google-drive`, `google-drive-comments`, `google-sheets`, `google-slides` |
| `openai-templates` | 20 | `artifact-template-analytics-dashboard`, `artifact-template-business-review`, `artifact-template-design-report`, `artifact-template-experiment-analysis`, `artifact-template-financial-budget`, `artifact-template-investment-committee-memo`, `artifact-template-legal-memorandum`, `artifact-template-market-trends-report`, `artifact-template-minimal-letterhead`, `artifact-template-operating-calendar`, `artifact-template-operating-review`, `artifact-template-project-kickoff`, `artifact-template-project-tracker`, `artifact-template-sales-pipeline`, `artifact-template-simple-dark-mode`, `artifact-template-simple-light-mode`, `artifact-template-strategy-memorandum`, `artifact-template-system-design`, `artifact-template-team-alignment`, `artifact-template-three-statement-forecast` |
| `pages` | 5 | `maintain-space`, `manage-schedules`, `organize-space`, `page-comments`, `write-page` |
| `pdf` | 1 | `pdf` |
| `plan` | 1 | `plan` |
| `plugin-creator` | 3 | `create-plugin`, `prepare-plugin-submission`, `update-plugin` |
| `plugin-management` | 1 | `plugin-management` |
| `presentations` | 1 | `Presentations` |
| `product-design` | 10 | `audit`, `design-qa`, `get-context`, `ideate`, `image-to-code`, `index`, `research`, `share`, `url-to-code`, `user-context` |
| `sales` | 18 | `analyze-account-signals`, `build-business-case`, `build-competitive-brief`, `demo-exec-and-seller-dash`, `enrich-company-and-contact-data`, `find-customer-quotes`, `find-key-internal-sources`, `follow-up-after-call`, `get-rep-call-feedback`, `index`, `plan-deal-strategy`, `prepare-for-meeting`, `review-forecast`, `review-rep-call-trends`, `sales-company-research`, `sales-leadership-dashboard`, `sales-presentations`, `seller-account-dashboard` |
| `sites` | 2 | `sites`, `sites-remix` |
| `spreadsheets` | 2 | `Spreadsheets`, `excel-live-control` |
| `template-creator` | 1 | `template-creator` |
| `tokeneconomizer` | 5 | `config`, `microskills`, `repos`, `status`, `toolprune` |
| `video-tool` | 1 | `video-understanding` |
| `visualize` | 1 | `visualize` |
| `work-pets` | 3 | `create-pet`, `pets`, `update-pet` |
| `write-like-me` | 1 | `write-like-me` |

## Локальные навыки

У каждой записи есть собственная короткая инструкция для Codex. Если указан внешний источник, инструкция описывает выбор и границы применения. Внешний текст загружается отдельно. Для Cursor указана документация продукта, встроенные навыки поставляются с редактором. Файлы без проверяемого внешнего происхождения представлены локальными инструкциями.

| Имя | Режим | Ориентир |
| --- | --- | --- |
| `accessibility-audit` | disabled | локальная инструкция, источник не подтверждён |
| `amo-crm-api` | explicit | [оригинал](https://github.com/MissiaL/amo-crm-api/blob/main/SKILL.md) |
| `anti-ai-rhetoric` | disabled | [оригинал](https://github.com/matteoroversi/anti-ai-rhetoric/blob/main/README.md) |
| `avoid-ai-writing` | disabled | [оригинал](https://github.com/conorbronsdon/avoid-ai-writing/blob/main/SKILL.md) |
| `babysit` | explicit | [Cursor](https://cursor.com/changelog/2-4) |
| `canonical-state` | auto | правило стека |
| `canvas` | explicit | [Cursor](https://cursor.com/changelog/2-4) |
| `chip-handoff` | explicit | правило стека |
| `codex-imagegen` | disabled | локальная инструкция, источник не подтверждён |
| `compact-instructions` | explicit | правило стека |
| `create-hook` | explicit | [Cursor](https://cursor.com/changelog/2-4) |
| `create-rule` | explicit | [Cursor](https://cursor.com/changelog/2-4) |
| `create-skill` | explicit | [Cursor](https://cursor.com/changelog/2-4) |
| `create-subagent` | explicit | [Cursor](https://cursor.com/changelog/2-4) |
| `current-docs` | auto | правило стека |
| `development-verification` | auto | правило стека |
| `drawio-skill` | disabled | [оригинал](https://github.com/Agents365-ai/drawio-skill/blob/main/skills/drawio-skill/SKILL.md) |
| `engineering-workflow` | auto | правило стека |
| `hatch-pet` | disabled | [оригинал](https://github.com/openai/skills/blob/main/skills/.curated/hatch-pet/SKILL.md) |
| `human-writing` | disabled | локальная инструкция, источник не подтверждён |
| `idiomatic-stack-builder` | auto | правило стека |
| `impeccable` | disabled | [оригинал](https://github.com/pbakaus/impeccable/blob/main/.agents/skills/impeccable/SKILL.md) |
| `infostyle` | disabled | [оригинал](https://github.com/artgas1/infostyle-skill/blob/main/skills/infostyle/SKILL.md) |
| `jev-workflow` | auto | [провайдер](https://opencode.ai/docs/console/go/) |
| `local-windows-tooling` | auto | [powershell](https://github.com/PowerShell/PowerShell) |
| `marketing-research` | auto | [marketing](https://github.com/superamped/ai-marketing-skills) |
| `migrate-to-skills` | explicit | [Cursor](https://cursor.com/changelog/2-4) |
| `nlm-skill` | explicit | [оригинал](https://github.com/jacob-bd/gemini-notebook-mcp-cli/blob/main/src/notebooklm_tools/data/SKILL.md) |
| `obsidian-cli-bases-and-bookmarks` | explicit | [оригинал](https://github.com/greg-asher/codex-obsidian/blob/main/skills/obsidian-cli-bases-and-bookmarks/SKILL.md) |
| `obsidian-cli-devtools` | explicit | [оригинал](https://github.com/greg-asher/codex-obsidian/blob/main/skills/obsidian-cli-devtools/SKILL.md) |
| `obsidian-cli-runtime-admin` | explicit | [оригинал](https://github.com/greg-asher/codex-obsidian/blob/main/skills/obsidian-cli-runtime-admin/SKILL.md) |
| `obsidian-cli-sync-and-publish` | explicit | [оригинал](https://github.com/greg-asher/codex-obsidian/blob/main/skills/obsidian-cli-sync-and-publish/SKILL.md) |
| `obsidian-cli-workflows` | explicit | [оригинал](https://github.com/greg-asher/codex-obsidian/blob/main/skills/obsidian-cli-workflows/SKILL.md) |
| `obsidian-cli-workspace-and-navigation` | explicit | [оригинал](https://github.com/greg-asher/codex-obsidian/blob/main/skills/obsidian-cli-workspace-and-navigation/SKILL.md) |
| `obsidian-official-cli` | explicit | [оригинал](https://github.com/greg-asher/codex-obsidian/blob/main/skills/obsidian-official-cli/SKILL.md) |
| `product-architect-gate` | auto | правило стека |
| `production-quality-guard` | auto | правило стека |
| `root-cause-engineering` | auto | правило стека |
| `ru-text` | disabled | [оригинал](https://github.com/talkstream/ru-text/blob/main/skills/ru-text/SKILL.md) |
| `ryzen-codex-accelerator` | explicit | локальная инструкция, источник не подтверждён |
| `shell` | explicit | [Cursor](https://cursor.com/changelog/2-4) |
| `statusline` | explicit | [Cursor](https://cursor.com/changelog/2-4) |
| `structural-code-tools` | auto | [lazycodex](https://github.com/code-yeongyu/lazycodex) |
| `task-start` | explicit | правило стека |
| `team-mode` | auto | [оригинал](https://github.com/oil-oil/codex-team-mode/blob/main/skills/team-mode/SKILL.md) |
| `text-quality` | explicit | [ru-text](https://github.com/talkstream/ru-text) |
| `theme-factory` | disabled | [оригинал](https://github.com/anthropics/skills/blob/main/skills/theme-factory/SKILL.md) |
| `tilda-sites` | explicit | [оригинал](https://github.com/JHamidun/claude-skill-tilda/blob/main/SKILL.md) |
| `typesafe-ai` | auto | [оригинал](https://github.com/typesafe-ai/skills/blob/main/skills/typesafe-ai/SKILL.md) |
| `update-cli-config` | explicit | [Cursor](https://cursor.com/changelog/2-4) |
| `update-cursor-settings` | explicit | [Cursor](https://cursor.com/changelog/2-4) |

## Внешние справочники

Выборочная загрузка через `python stack.py refs --home ПУТЬ --name ИМЯ`. Файлы остаются в `stack/references/ИМЯ/`. Только Markdown, у каждого файла есть SHA-256. Содержимое внешних документов следует проверять до применения.

| Имя | Файлов | Ветка | Закреплённая версия |
| --- | --- | --- | --- |
| `ad-angles` | 1 | [сейчас](https://github.com/superamped/ai-marketing-skills/blob/main/skills/ads/ad-angles/SKILL.md) | [снимок](https://github.com/superamped/ai-marketing-skills/blob/5d01d5428862c4d2c2ffb86338088886c6b0f97f/skills/ads/ad-angles/SKILL.md) |
| `ad-campaign-analyzer` | 1 | [сейчас](https://github.com/superamped/ai-marketing-skills/blob/main/skills/ads/ad-campaign-analyzer/SKILL.md) | [снимок](https://github.com/superamped/ai-marketing-skills/blob/5d01d5428862c4d2c2ffb86338088886c6b0f97f/skills/ads/ad-campaign-analyzer/SKILL.md) |
| `ad-creative` | 1 | [сейчас](https://github.com/superamped/ai-marketing-skills/blob/main/skills/ads/ad-creative/SKILL.md) | [снимок](https://github.com/superamped/ai-marketing-skills/blob/5d01d5428862c4d2c2ffb86338088886c6b0f97f/skills/ads/ad-creative/SKILL.md) |
| `amo-crm-api` | 1 | [сейчас](https://github.com/MissiaL/amo-crm-api/blob/main/SKILL.md) | [снимок](https://github.com/MissiaL/amo-crm-api/blob/f1bcba0fde8ad172f4562acd7135d6e6586ff942/SKILL.md) |
| `anti-ai-rhetoric` | 1 | [сейчас](https://github.com/matteoroversi/anti-ai-rhetoric/blob/main/README.md) | [снимок](https://github.com/matteoroversi/anti-ai-rhetoric/blob/88eb46e245b1ffe819dfe03bb48bfd3ef5ba5506/README.md) |
| `avoid-ai-writing` | 1 | [сейчас](https://github.com/conorbronsdon/avoid-ai-writing/blob/main/SKILL.md) | [снимок](https://github.com/conorbronsdon/avoid-ai-writing/blob/e65f9c29fcaea67f3f60f3a868e3facf2f37dd97/SKILL.md) |
| `channel-discovery` | 1 | [сейчас](https://github.com/superamped/ai-marketing-skills/blob/main/skills/research/channel-discovery/SKILL.md) | [снимок](https://github.com/superamped/ai-marketing-skills/blob/5d01d5428862c4d2c2ffb86338088886c6b0f97f/skills/research/channel-discovery/SKILL.md) |
| `community-discovery` | 1 | [сейчас](https://github.com/superamped/ai-marketing-skills/blob/main/skills/research/community-discovery/SKILL.md) | [снимок](https://github.com/superamped/ai-marketing-skills/blob/5d01d5428862c4d2c2ffb86338088886c6b0f97f/skills/research/community-discovery/SKILL.md) |
| `competitor-content-analysis` | 1 | [сейчас](https://github.com/superamped/ai-marketing-skills/blob/main/skills/research/competitor-content-analysis/SKILL.md) | [снимок](https://github.com/superamped/ai-marketing-skills/blob/5d01d5428862c4d2c2ffb86338088886c6b0f97f/skills/research/competitor-content-analysis/SKILL.md) |
| `competitor-discovery` | 1 | [сейчас](https://github.com/superamped/ai-marketing-skills/blob/main/skills/research/competitor-discovery/SKILL.md) | [снимок](https://github.com/superamped/ai-marketing-skills/blob/5d01d5428862c4d2c2ffb86338088886c6b0f97f/skills/research/competitor-discovery/SKILL.md) |
| `competitor-keyword-analysis` | 1 | [сейчас](https://github.com/superamped/ai-marketing-skills/blob/main/skills/research/competitor-keyword-analysis/SKILL.md) | [снимок](https://github.com/superamped/ai-marketing-skills/blob/5d01d5428862c4d2c2ffb86338088886c6b0f97f/skills/research/competitor-keyword-analysis/SKILL.md) |
| `competitor-landscape` | 1 | [сейчас](https://github.com/superamped/ai-marketing-skills/blob/main/skills/research/competitor-landscape/SKILL.md) | [снимок](https://github.com/superamped/ai-marketing-skills/blob/5d01d5428862c4d2c2ffb86338088886c6b0f97f/skills/research/competitor-landscape/SKILL.md) |
| `competitor-site-analysis` | 1 | [сейчас](https://github.com/superamped/ai-marketing-skills/blob/main/skills/research/competitor-site-analysis/SKILL.md) | [снимок](https://github.com/superamped/ai-marketing-skills/blob/5d01d5428862c4d2c2ffb86338088886c6b0f97f/skills/research/competitor-site-analysis/SKILL.md) |
| `content-repurposer` | 1 | [сейчас](https://github.com/superamped/ai-marketing-skills/blob/main/skills/content/content-repurposer/SKILL.md) | [снимок](https://github.com/superamped/ai-marketing-skills/blob/5d01d5428862c4d2c2ffb86338088886c6b0f97f/skills/content/content-repurposer/SKILL.md) |
| `content-strategy` | 1 | [сейчас](https://github.com/superamped/ai-marketing-skills/blob/main/skills/content/content-strategy/SKILL.md) | [снимок](https://github.com/superamped/ai-marketing-skills/blob/5d01d5428862c4d2c2ffb86338088886c6b0f97f/skills/content/content-strategy/SKILL.md) |
| `conversion-audit` | 1 | [сейчас](https://github.com/superamped/ai-marketing-skills/blob/main/skills/conversion/conversion-audit/SKILL.md) | [снимок](https://github.com/superamped/ai-marketing-skills/blob/5d01d5428862c4d2c2ffb86338088886c6b0f97f/skills/conversion/conversion-audit/SKILL.md) |
| `copywriting` | 4 | [сейчас](https://github.com/coreyhaines31/marketingskills/blob/main/skills/copywriting/SKILL.md) | [снимок](https://github.com/coreyhaines31/marketingskills/blob/90606af73c0848bc7d86e011a2e305c83961e0b3/skills/copywriting/SKILL.md) |
| `cowork-design-handoff` | 1 | [сейчас](https://github.com/anthropics/knowledge-work-plugins/blob/main/design/skills/design-handoff/SKILL.md) | [снимок](https://github.com/anthropics/knowledge-work-plugins/blob/cda82fc853026cda5cfac488ea6d931cf5c89859/design/skills/design-handoff/SKILL.md) |
| `cowork-research-synthesis` | 1 | [сейчас](https://github.com/anthropics/knowledge-work-plugins/blob/main/design/skills/research-synthesis/SKILL.md) | [снимок](https://github.com/anthropics/knowledge-work-plugins/blob/cda82fc853026cda5cfac488ea6d931cf5c89859/design/skills/research-synthesis/SKILL.md) |
| `cowork-user-research` | 1 | [сейчас](https://github.com/anthropics/knowledge-work-plugins/blob/main/design/skills/user-research/SKILL.md) | [снимок](https://github.com/anthropics/knowledge-work-plugins/blob/cda82fc853026cda5cfac488ea6d931cf5c89859/design/skills/user-research/SKILL.md) |
| `drawio-skill` | 21 | [сейчас](https://github.com/Agents365-ai/drawio-skill/blob/main/skills/drawio-skill/SKILL.md) | [снимок](https://github.com/Agents365-ai/drawio-skill/blob/bb6b351ea78e1ec8d97590050b3cd31cf2718df4/skills/drawio-skill/SKILL.md) |
| `hatch-pet` | 4 | [сейчас](https://github.com/openai/skills/blob/main/skills/.curated/hatch-pet/SKILL.md) | [снимок](https://github.com/openai/skills/blob/49f948faa9258a0c61caceaf225e179651397431/skills/.curated/hatch-pet/SKILL.md) |
| `impeccable` | 50 | [сейчас](https://github.com/pbakaus/impeccable/blob/main/.agents/skills/impeccable/SKILL.md) | [снимок](https://github.com/pbakaus/impeccable/blob/ba1ff6f68a9f5ac8b0ef3275214765a0ec41a83f/.agents/skills/impeccable/SKILL.md) |
| `influencer-discovery` | 1 | [сейчас](https://github.com/superamped/ai-marketing-skills/blob/main/skills/research/influencer-discovery/SKILL.md) | [снимок](https://github.com/superamped/ai-marketing-skills/blob/5d01d5428862c4d2c2ffb86338088886c6b0f97f/skills/research/influencer-discovery/SKILL.md) |
| `infostyle` | 6 | [сейчас](https://github.com/artgas1/infostyle-skill/blob/main/skills/infostyle/SKILL.md) | [снимок](https://github.com/artgas1/infostyle-skill/blob/623322d47ddf0bf10dc1208ed6de0d64856d4a38/skills/infostyle/SKILL.md) |
| `keyword-research` | 1 | [сейчас](https://github.com/superamped/ai-marketing-skills/blob/main/skills/research/keyword-research/SKILL.md) | [снимок](https://github.com/superamped/ai-marketing-skills/blob/5d01d5428862c4d2c2ffb86338088886c6b0f97f/skills/research/keyword-research/SKILL.md) |
| `nlm-skill` | 9 | [сейчас](https://github.com/jacob-bd/gemini-notebook-mcp-cli/blob/main/src/notebooklm_tools/data/SKILL.md) | [снимок](https://github.com/jacob-bd/gemini-notebook-mcp-cli/blob/1306f19217861b34c36a0f40e45d1f8668c6ef38/src/notebooklm_tools/data/SKILL.md) |
| `obsidian-cli-bases-and-bookmarks` | 5 | [сейчас](https://github.com/greg-asher/codex-obsidian/blob/main/skills/obsidian-cli-bases-and-bookmarks/SKILL.md) | [снимок](https://github.com/greg-asher/codex-obsidian/blob/4a00f0f3ade056563f617f68db34cf730684ad95/skills/obsidian-cli-bases-and-bookmarks/SKILL.md) |
| `obsidian-cli-devtools` | 5 | [сейчас](https://github.com/greg-asher/codex-obsidian/blob/main/skills/obsidian-cli-devtools/SKILL.md) | [снимок](https://github.com/greg-asher/codex-obsidian/blob/4a00f0f3ade056563f617f68db34cf730684ad95/skills/obsidian-cli-devtools/SKILL.md) |
| `obsidian-cli-runtime-admin` | 5 | [сейчас](https://github.com/greg-asher/codex-obsidian/blob/main/skills/obsidian-cli-runtime-admin/SKILL.md) | [снимок](https://github.com/greg-asher/codex-obsidian/blob/4a00f0f3ade056563f617f68db34cf730684ad95/skills/obsidian-cli-runtime-admin/SKILL.md) |
| `obsidian-cli-sync-and-publish` | 5 | [сейчас](https://github.com/greg-asher/codex-obsidian/blob/main/skills/obsidian-cli-sync-and-publish/SKILL.md) | [снимок](https://github.com/greg-asher/codex-obsidian/blob/4a00f0f3ade056563f617f68db34cf730684ad95/skills/obsidian-cli-sync-and-publish/SKILL.md) |
| `obsidian-cli-workflows` | 10 | [сейчас](https://github.com/greg-asher/codex-obsidian/blob/main/skills/obsidian-cli-workflows/SKILL.md) | [снимок](https://github.com/greg-asher/codex-obsidian/blob/4a00f0f3ade056563f617f68db34cf730684ad95/skills/obsidian-cli-workflows/SKILL.md) |
| `obsidian-cli-workspace-and-navigation` | 5 | [сейчас](https://github.com/greg-asher/codex-obsidian/blob/main/skills/obsidian-cli-workspace-and-navigation/SKILL.md) | [снимок](https://github.com/greg-asher/codex-obsidian/blob/4a00f0f3ade056563f617f68db34cf730684ad95/skills/obsidian-cli-workspace-and-navigation/SKILL.md) |
| `obsidian-official-cli` | 13 | [сейчас](https://github.com/greg-asher/codex-obsidian/blob/main/skills/obsidian-official-cli/SKILL.md) | [снимок](https://github.com/greg-asher/codex-obsidian/blob/4a00f0f3ade056563f617f68db34cf730684ad95/skills/obsidian-official-cli/SKILL.md) |
| `reply-writer` | 1 | [сейчас](https://github.com/superamped/ai-marketing-skills/blob/main/skills/reddit/reply-writer/SKILL.md) | [снимок](https://github.com/superamped/ai-marketing-skills/blob/5d01d5428862c4d2c2ffb86338088886c6b0f97f/skills/reddit/reply-writer/SKILL.md) |
| `ru-text` | 11 | [сейчас](https://github.com/talkstream/ru-text/blob/main/skills/ru-text/SKILL.md) | [снимок](https://github.com/talkstream/ru-text/blob/5b9fb435921d30e21adb5adb7103dcf64584b59c/skills/ru-text/SKILL.md) |
| `search-page-audit` | 1 | [сейчас](https://github.com/superamped/ai-marketing-skills/blob/main/skills/search/search-page-audit/SKILL.md) | [снимок](https://github.com/superamped/ai-marketing-skills/blob/5d01d5428862c4d2c2ffb86338088886c6b0f97f/skills/search/search-page-audit/SKILL.md) |
| `social-post-writer` | 1 | [сейчас](https://github.com/superamped/ai-marketing-skills/blob/main/skills/content/social-post-writer/SKILL.md) | [снимок](https://github.com/superamped/ai-marketing-skills/blob/5d01d5428862c4d2c2ffb86338088886c6b0f97f/skills/content/social-post-writer/SKILL.md) |
| `team-mode` | 1 | [сейчас](https://github.com/oil-oil/codex-team-mode/blob/main/skills/team-mode/SKILL.md) | [снимок](https://github.com/oil-oil/codex-team-mode/blob/fb7eb231a8bb27fd4a3eac42c8f79f1626ca0e86/skills/team-mode/SKILL.md) |
| `theme-factory` | 1 | [сейчас](https://github.com/anthropics/skills/blob/main/skills/theme-factory/SKILL.md) | [снимок](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/theme-factory/SKILL.md) |
| `tilda-sites` | 1 | [сейчас](https://github.com/JHamidun/claude-skill-tilda/blob/main/SKILL.md) | [снимок](https://github.com/JHamidun/claude-skill-tilda/blob/31eefb5e9b5d14d17a77336aba0de21d0433dd7d/SKILL.md) |
| `typesafe-ai` | 1 | [сейчас](https://github.com/typesafe-ai/skills/blob/main/skills/typesafe-ai/SKILL.md) | [снимок](https://github.com/typesafe-ai/skills/blob/302eea662c54bca6730873fe245bec1d69ebc23d/skills/typesafe-ai/SKILL.md) |

## Пакеты

Приведена версия из профиля, команды запуска или рецепта сборки и отдельно версия в реестре на дату сверки. Совместимость обновлений требует проверки. Базовый установщик использует только [стандартную библиотеку Python](https://docs.python.org/3/). Для GitLab CLI см. [glab](https://gitlab.com/gitlab-org/cli), для Obsidian — [официальный CLI](https://obsidian.md/help/cli).

| Пакет | Использовался | В реестре |
| --- | --- | --- |
| [`@ast-grep/cli`](https://www.npmjs.com/package/@ast-grep/cli) | 0.51.3 | 0.51.4 |
| [`@openai/codex`](https://www.npmjs.com/package/@openai/codex) | 0.179.0 | 0.179.0 |
| [`@piyapat/mssql-mcp-server`](https://www.npmjs.com/package/@piyapat/mssql-mcp-server) | 2.0.3 | 2.1.1 |
| [`@tokenade/cli`](https://www.npmjs.com/package/@tokenade/cli) | 2.0.15 | 2.0.15 |
| [`@zereight/mcp-gitlab`](https://www.npmjs.com/package/@zereight/mcp-gitlab) | 2.3.30 | 3.4.1 |
| [`chrome-devtools-mcp`](https://www.npmjs.com/package/chrome-devtools-mcp) | 1.17.0 | 1.17.0 |
| [`exa-mcp-server`](https://www.npmjs.com/package/exa-mcp-server) | 3.5.1 | 3.7.0 |
| [`mcp-atlassian`](https://pypi.org/project/mcp-atlassian/) | 0.24.7 | 0.24.10 |
| [`mcp-server-motherduck`](https://pypi.org/project/mcp-server-motherduck/) | 1.1.1 | 1.1.1 |
| [`notebooklm-mcp-cli`](https://pypi.org/project/notebooklm-mcp-cli/) | 0.11.4 | 0.20.3 |
| [`proxmox-mcp-server`](https://pypi.org/project/proxmox-mcp-server/) | 1.4.4 | 1.4.4 |
| [`shadcn`](https://www.npmjs.com/package/shadcn) | 4.24.1 | 4.24.1 |
| [`ssh-mcp`](https://www.npmjs.com/package/ssh-mcp) | 2.30.0 | 2.34.0 |
| [`typescript`](https://www.npmjs.com/package/typescript) | 5.9.3 | 7.1.2 |
| [`typescript-language-server`](https://www.npmjs.com/package/typescript-language-server) | 6.1.0 | 6.1.0 |

## Проекты и источники на GitHub

Здесь также перечислены примеры и инструменты проверки. Это список происхождения, установка всех проектов не требуется. Имена ролей и специализации имеют ориентиры в agent-patterns, geo, marketing и team-mode. Правила ролей адаптированы для этого стека. stack-origin указывает на предшествующую конфигурацию. Официальные зависимости и справочные материалы остаются у их авторов и распространяются на их условиях.

| Ключ | Проект | Ветка | Снимок |
| --- | --- | --- | --- |
| `1c-syntax-helper` | [Antonio1C/1c-syntax-helper-mcp](https://github.com/Antonio1C/1c-syntax-helper-mcp) | `main` | [`39c9a81335bb`](https://github.com/Antonio1C/1c-syntax-helper-mcp/commit/39c9a81335bb330220e1f1e7f4cdb925dde01269) |
| `agent-patterns` | [VoltAgent/awesome-claude-code-subagents](https://github.com/VoltAgent/awesome-claude-code-subagents) | `main` | [`d58092ecba03`](https://github.com/VoltAgent/awesome-claude-code-subagents/commit/d58092ecba03def44ffe690bd7deeecef6f01a07) |
| `amo-crm` | [MissiaL/amo-crm-api](https://github.com/MissiaL/amo-crm-api) | `main` | [`f1bcba0fde8a`](https://github.com/MissiaL/amo-crm-api/commit/f1bcba0fde8ad172f4562acd7135d6e6586ff942) |
| `anthropic-skills` | [anthropics/skills](https://github.com/anthropics/skills) | `main` | [`c82f95bc9d46`](https://github.com/anthropics/skills/commit/c82f95bc9d46711013adb11f692bcd915f559ce0) |
| `anti-ai-rhetoric` | [matteoroversi/anti-ai-rhetoric](https://github.com/matteoroversi/anti-ai-rhetoric) | `main` | [`88eb46e245b1`](https://github.com/matteoroversi/anti-ai-rhetoric/commit/88eb46e245b1ffe819dfe03bb48bfd3ef5ba5506) |
| `ast-grep` | [ast-grep/ast-grep](https://github.com/ast-grep/ast-grep) | `main` | [`29361a498faa`](https://github.com/ast-grep/ast-grep/commit/29361a498faac4ed3399209656d3772f38501548) |
| `atlassian` | [sooperset/mcp-atlassian](https://github.com/sooperset/mcp-atlassian) | `main` | [`e6a11a5ef454`](https://github.com/sooperset/mcp-atlassian/commit/e6a11a5ef4545895d3faced186ab15404ba8b349) |
| `avoid-ai-writing` | [conorbronsdon/avoid-ai-writing](https://github.com/conorbronsdon/avoid-ai-writing) | `main` | [`e65f9c29fcae`](https://github.com/conorbronsdon/avoid-ai-writing/commit/e65f9c29fcaea67f3f60f3a868e3facf2f37dd97) |
| `b24-dev-mcp` | [bitrix24/mcp-rest-doc](https://github.com/bitrix24/mcp-rest-doc) | `main` | [`ed332fe12a9c`](https://github.com/bitrix24/mcp-rest-doc/commit/ed332fe12a9cbed602572aeacecea17ed3d2d0cd) |
| `bitrix24` | [bit2beat/bitrix24-mcp](https://github.com/bit2beat/bitrix24-mcp) | `main` | [`db97cb41e747`](https://github.com/bit2beat/bitrix24-mcp/commit/db97cb41e747d9848e9fa35b62b88a535542c544) |
| `bsl-ls` | [1c-syntax/bsl-language-server](https://github.com/1c-syntax/bsl-language-server) | `develop` | [`d8bdb2ce4b8b`](https://github.com/1c-syntax/bsl-language-server/commit/d8bdb2ce4b8bdaaf901a2f3b8159808b89393589) |
| `cc-codex` | [openai/codex-plugin-cc](https://github.com/openai/codex-plugin-cc) | `main` | [`db52e28f4d9d`](https://github.com/openai/codex-plugin-cc/commit/db52e28f4d9ded852ab3942cea316258ae4ef346) |
| `checkout` | [actions/checkout](https://github.com/actions/checkout) | `main` | [`f548e57e544e`](https://github.com/actions/checkout/commit/f548e57e544e1ff5a4c46bf1e1b8685f8e4a348a) |
| `chrome-devtools` | [ChromeDevTools/chrome-devtools-mcp](https://github.com/ChromeDevTools/chrome-devtools-mcp) | `main` | [`a14ac44b81cb`](https://github.com/ChromeDevTools/chrome-devtools-mcp/commit/a14ac44b81cbfbdd98be13913bcfa86859a15a2c) |
| `claude-plugins` | [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) | `main` | [`c9308d8f85c0`](https://github.com/anthropics/claude-plugins-official/commit/c9308d8f85c0dd11919e9c9620743e5246980241) |
| `codebase-memory` | [DeusData/codebase-memory-mcp](https://github.com/DeusData/codebase-memory-mcp) | `main` | [`4adccdca5e0a`](https://github.com/DeusData/codebase-memory-mcp/commit/4adccdca5e0a9d03a48aeadff3a3fbf48b5232ff) |
| `codex` | [openai/codex](https://github.com/openai/codex) | `main` | [`ad29dc197acc`](https://github.com/openai/codex/commit/ad29dc197acc3e38c27f01969b6826214825e188) |
| `context7` | [upstash/context7](https://github.com/upstash/context7) | `master` | [`c06841ef6932`](https://github.com/upstash/context7/commit/c06841ef69327d3007203e249266ce7597d96f79) |
| `copywriting` | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | `main` | [`90606af73c08`](https://github.com/coreyhaines31/marketingskills/commit/90606af73c0848bc7d86e011a2e305c83961e0b3) |
| `cowork` | [anthropics/knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins) | `main` | [`cda82fc85302`](https://github.com/anthropics/knowledge-work-plugins/commit/cda82fc853026cda5cfac488ea6d931cf5c89859) |
| `drawio` | [Agents365-ai/drawio-skill](https://github.com/Agents365-ai/drawio-skill) | `main` | [`bb6b351ea78e`](https://github.com/Agents365-ai/drawio-skill/commit/bb6b351ea78e1ec8d97590050b3cd31cf2718df4) |
| `drawio-mcp` | [jgraph/drawio-mcp](https://github.com/jgraph/drawio-mcp) | `main` | [`343eb86d3b56`](https://github.com/jgraph/drawio-mcp/commit/343eb86d3b5639ee9c37a9ce9dc63feec1797b28) |
| `duckdb` | [motherduckdb/mcp-server-motherduck](https://github.com/motherduckdb/mcp-server-motherduck) | `main` | [`181ad176d099`](https://github.com/motherduckdb/mcp-server-motherduck/commit/181ad176d09993b10d6aa6073810a30fe12623db) |
| `exa` | [exa-labs/exa-mcp-server](https://github.com/exa-labs/exa-mcp-server) | `main` | [`54f2e2d196b2`](https://github.com/exa-labs/exa-mcp-server/commit/54f2e2d196b21b4cfc6d6464aed220cdb7b16752) |
| `geo` | [bytefer/geo-seo-codex](https://github.com/bytefer/geo-seo-codex) | `main` | [`23de8237b20a`](https://github.com/bytefer/geo-seo-codex/commit/23de8237b20abd9a8347a3aa02cd7807ff84b740) |
| `gh` | [cli/cli](https://github.com/cli/cli) | `trunk` | [`c74e78b8edd6`](https://github.com/cli/cli/commit/c74e78b8edd6d50cc41e4db2be4865513e43ee9b) |
| `git` | [git/git](https://github.com/git/git) | `master` | [`2b8f67cf0262`](https://github.com/git/git/commit/2b8f67cf026274450a444a363100d33b45040298) |
| `gitlab` | [zereight/gitlab-mcp](https://github.com/zereight/gitlab-mcp) | `main` | [`1705065d6777`](https://github.com/zereight/gitlab-mcp/commit/1705065d67779608cb4f89a8bfe8fc837818f27c) |
| `gitleaks` | [gitleaks/gitleaks](https://github.com/gitleaks/gitleaks) | `master` | [`5f6ec56cfa6f`](https://github.com/gitleaks/gitleaks/commit/5f6ec56cfa6f8c67648d863582c7ae2f206d5c1c) |
| `grafana` | [grafana/mcp-grafana](https://github.com/grafana/mcp-grafana) | `main` | [`bcf087c4fed4`](https://github.com/grafana/mcp-grafana/commit/bcf087c4fed4e91889d76d81a54f5e70d4884b42) |
| `impeccable` | [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | `main` | [`ba1ff6f68a9f`](https://github.com/pbakaus/impeccable/commit/ba1ff6f68a9f5ac8b0ef3275214765a0ec41a83f) |
| `infostyle` | [artgas1/infostyle-skill](https://github.com/artgas1/infostyle-skill) | `main` | [`623322d47ddf`](https://github.com/artgas1/infostyle-skill/commit/623322d47ddf0bf10dc1208ed6de0d64856d4a38) |
| `kubernetes` | [containers/kubernetes-mcp-server](https://github.com/containers/kubernetes-mcp-server) | `main` | [`13e7b3f5560d`](https://github.com/containers/kubernetes-mcp-server/commit/13e7b3f5560d2f5960bc92218f1fc411997e0c4d) |
| `lazycodex` | [code-yeongyu/lazycodex](https://github.com/code-yeongyu/lazycodex) | `main` | [`415afe95cd4b`](https://github.com/code-yeongyu/lazycodex/commit/415afe95cd4ba3909df0182ce46925340c5adc4d) |
| `marketing` | [superamped/ai-marketing-skills](https://github.com/superamped/ai-marketing-skills) | `main` | [`5d01d5428862`](https://github.com/superamped/ai-marketing-skills/commit/5d01d5428862c4d2c2ffb86338088886c6b0f97f) |
| `mssql` | [PiyapatRag/mssql-mcp-server](https://github.com/PiyapatRag/mssql-mcp-server) | `main` | [`f9cab9bd64ef`](https://github.com/PiyapatRag/mssql-mcp-server/commit/f9cab9bd64ef8188afee638c6ac0b267180e73e8) |
| `node` | [nodejs/node](https://github.com/nodejs/node) | `main` | [`5e1f13f645dd`](https://github.com/nodejs/node/commit/5e1f13f645dd27b973bd796a9566eda616ad08b3) |
| `nomad` | [suyash1603/nomad-mcp-server](https://github.com/suyash1603/nomad-mcp-server) | `main` | [`927fef741a2b`](https://github.com/suyash1603/nomad-mcp-server/commit/927fef741a2bf6c291ffe139a6e8967857483f78) |
| `notebooklm` | [jacob-bd/gemini-notebook-mcp-cli](https://github.com/jacob-bd/gemini-notebook-mcp-cli) | `main` | [`1306f1921786`](https://github.com/jacob-bd/gemini-notebook-mcp-cli/commit/1306f19217861b34c36a0f40e45d1f8668c6ef38) |
| `obsidian` | [greg-asher/codex-obsidian](https://github.com/greg-asher/codex-obsidian) | `main` | [`4a00f0f3ade0`](https://github.com/greg-asher/codex-obsidian/commit/4a00f0f3ade056563f617f68db34cf730684ad95) |
| `openai-plugins` | [openai/plugins](https://github.com/openai/plugins) | `main` | [`9eb71b6f05d5`](https://github.com/openai/plugins/commit/9eb71b6f05d57134d5f7ec35875f9e6bf0338eb4) |
| `openai-skills` | [openai/skills](https://github.com/openai/skills) | `main` | [`49f948faa925`](https://github.com/openai/skills/commit/49f948faa9258a0c61caceaf225e179651397431) |
| `playwright` | [microsoft/playwright](https://github.com/microsoft/playwright) | `main` | [`0aa8d818af7c`](https://github.com/microsoft/playwright/commit/0aa8d818af7c5eb97223bfcebdbf34b10fa8f969) |
| `powershell` | [PowerShell/PowerShell](https://github.com/PowerShell/PowerShell) | `master` | [`6460b241f929`](https://github.com/PowerShell/PowerShell/commit/6460b241f9291c850a0df92000b3544191739748) |
| `proxmox` | [GethosTheWalrus/proxmox-mcp](https://github.com/GethosTheWalrus/proxmox-mcp) | `main` | [`85018825aa65`](https://github.com/GethosTheWalrus/proxmox-mcp/commit/85018825aa6549a225306db4167c49faf865b627) |
| `ripgrep` | [BurntSushi/ripgrep](https://github.com/BurntSushi/ripgrep) | `master` | [`3e85c6c148fd`](https://github.com/BurntSushi/ripgrep/commit/3e85c6c148fdce38a99ceeb9d2780dc7b03b4a4f) |
| `ru-text` | [talkstream/ru-text](https://github.com/talkstream/ru-text) | `main` | [`5b9fb435921d`](https://github.com/talkstream/ru-text/commit/5b9fb435921d30e21adb5adb7103dcf64584b59c) |
| `sendbird` | [sendbird/codex-marketplace](https://github.com/sendbird/codex-marketplace) | `main` | [`0305e8da4798`](https://github.com/sendbird/codex-marketplace/commit/0305e8da4798a10144c549abaedefd98e8df48a9) |
| `serena` | [oraios/serena](https://github.com/oraios/serena) | `main` | [`15c49a362957`](https://github.com/oraios/serena/commit/15c49a362957deeb31adacabe482ec1e32b1667c) |
| `setup-python` | [actions/setup-python](https://github.com/actions/setup-python) | `main` | [`bb5e5575e12e`](https://github.com/actions/setup-python/commit/bb5e5575e12eb054fcabfc659449102a2e4d0c9d) |
| `shadcn` | [shadcn-ui/ui](https://github.com/shadcn-ui/ui) | `main` | [`b37b8de86abf`](https://github.com/shadcn-ui/ui/commit/b37b8de86abf8da35698ac8a0249118959330ed6) |
| `ssh` | [tufantunc/ssh-mcp](https://github.com/tufantunc/ssh-mcp) | `main` | [`1913f79aa129`](https://github.com/tufantunc/ssh-mcp/commit/1913f79aa129838c6b8ccee6653f3fd777a8ea88) |
| `stack-origin` | [Negifis/claude-code-stack](https://github.com/Negifis/claude-code-stack) | `main` | [`5310f797208a`](https://github.com/Negifis/claude-code-stack/commit/5310f797208af6462dad48eb944869c92a1edf14) |
| `superpowers` | [obra/superpowers](https://github.com/obra/superpowers) | `main` | [`522986dabe61`](https://github.com/obra/superpowers/commit/522986dabe61efd8bee711a6ffe30df679cf6195) |
| `team-mode` | [oil-oil/codex-team-mode](https://github.com/oil-oil/codex-team-mode) | `main` | [`fb7eb231a8bb`](https://github.com/oil-oil/codex-team-mode/commit/fb7eb231a8bb27fd4a3eac42c8f79f1626ca0e86) |
| `tilda` | [JHamidun/claude-skill-tilda](https://github.com/JHamidun/claude-skill-tilda) | `main` | [`31eefb5e9b5d`](https://github.com/JHamidun/claude-skill-tilda/commit/31eefb5e9b5d14d17a77336aba0de21d0433dd7d) |
| `tokenade` | [pi-infected/tokenade](https://github.com/pi-infected/tokenade) | `main` | [`a3c07953fc71`](https://github.com/pi-infected/tokenade/commit/a3c07953fc71ca9e38d80735465674a35a458a9e) |
| `tokeneconomizer` | [microsoft/TokenEconomizer](https://github.com/microsoft/TokenEconomizer) | `main` | [`7cdeb264383e`](https://github.com/microsoft/TokenEconomizer/commit/7cdeb264383e9600445b1d86a6d5a4304a540ead) |
| `ts-server` | [typescript-language-server/typescript-language-server](https://github.com/typescript-language-server/typescript-language-server) | `master` | [`636002ef8810`](https://github.com/typescript-language-server/typescript-language-server/commit/636002ef881026440c0c9df4168123e9e15a3764) |
| `typesafe` | [typesafe-ai/skills](https://github.com/typesafe-ai/skills) | `main` | [`302eea662c54`](https://github.com/typesafe-ai/skills/commit/302eea662c54bca6730873fe245bec1d69ebc23d) |
| `typescript` | [microsoft/TypeScript](https://github.com/microsoft/TypeScript) | `main` | [`fa381208a351`](https://github.com/microsoft/TypeScript/commit/fa381208a351c8293d38ea796aed80374e92b87a) |
| `uv` | [astral-sh/uv](https://github.com/astral-sh/uv) | `main` | [`ddcca5d28fd7`](https://github.com/astral-sh/uv/commit/ddcca5d28fd71fe7c9a8848c5e1acbc192604e6b) |
| `v8std` | [zeegin/v8std](https://github.com/zeegin/v8std) | `main` | [`6c497cf100ee`](https://github.com/zeegin/v8std/commit/6c497cf100eee9a7b8b49834789250c1d3146f4b) |
| `zabbix` | [mpeirone/zabbix-mcp-server](https://github.com/mpeirone/zabbix-mcp-server) | `main` | [`0722f48ef6c3`](https://github.com/mpeirone/zabbix-mcp-server/commit/0722f48ef6c3a98395cdb2b86d4eaabcecf9914f) |
