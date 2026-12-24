# Разработка MVP

Требования и приёмка — в [спецификации](SPEC.md). Зависимости и критерии — в [GitHub Issues](https://github.com/bors1n/borsin-personal-site/issues).

| Задача | Состояние | Результат и проверка |
|---|---|---|
| [#1](https://github.com/bors1n/borsin-personal-site/issues/1) Инициализация Django | Готово локально | Коммит `782f5c3`. SQLite, русская главная, админка. 4 теста, mypy и сценарий входа в Edge прошли. |
| [#2](https://github.com/bors1n/borsin-personal-site/issues/2) Главная по брендбуку | Проверено | Главная и мобильное меню. HTTP-тесты и Edge на 7 ширинах. |
| [#3](https://github.com/bors1n/borsin-personal-site/issues/3) Первая заметка | Проверено | Цикл черновик → публикация → снятие. Предпросмотр и стабильный URL проверены. |
| [#4](https://github.com/bors1n/borsin-personal-site/issues/4) Markdown | Проверено | Markdown и частный предпросмотр. Сравнение рендера в тесте. |
| [#5](https://github.com/bors1n/borsin-personal-site/issues/5) Изображения | Проверено | Создание обложки в Edge, WebP без EXIF, фильтрация доступа при публикации и снятии. |
| [#6](https://github.com/bors1n/borsin-personal-site/issues/6) Лента | Проверено | Ссылки на реальные материалы, хронология и размеры S, M, L, XL. HTTP и Edge. |
| [#7](https://github.com/bors1n/borsin-personal-site/issues/7) Портфолио | Проверено | Отдельные страницы и статусы проектов. Сквозной тест прошёл. |
| [#8](https://github.com/bors1n/borsin-personal-site/issues/8) Избранный проект | Проверено | В админке выбирается один опубликованный проект. Замена и снятие проверены через HTTP. |
| [#9](https://github.com/bors1n/borsin-personal-site/issues/9) Разделы и теги | Проверено | Разделы, кликабельные теги и ограничение доступа к черновикам. HTTP. |
| [#10](https://github.com/bors1n/borsin-personal-site/issues/10) Поиск | Проверено | Поиск кириллицы без учёта регистра. Пустая выдача, переход и возврат проверены. |
| [#11](https://github.com/bors1n/borsin-personal-site/issues/11) Видеозаметки | Проверено | Четыре платформы, валидация URL и ссылка на оригинал. Проверка без запросов к платформам. |
| [#12](https://github.com/bors1n/borsin-personal-site/issues/12) Технические статьи | Проверено | Оглавление, время чтения, подсветка, формулы и Mermaid. HTTP и отрисовка в Edge. |
| [#13](https://github.com/bors1n/borsin-personal-site/issues/13) Галереи | Проверено | Галерея из Markdown с подписями и порядком. Предпросмотр, приватность вложений и 1 колонка на 320 px проверены. |
| [#14](https://github.com/bors1n/borsin-personal-site/issues/14) Обо мне | Проверено локально | Биография и переход с главной в Edge. Перед запуском нужны фото и публичные контакты. |
| [#15](https://github.com/bors1n/borsin-personal-site/issues/15) CV | Проверено локально | Страница CV и скачивание демонстрационного PDF в Edge. Нужен актуальный PDF. |
| [#16](https://github.com/bors1n/borsin-personal-site/issues/16) Статистика | Проверено | Просмотры и переходы по двум ссылкам, доступ к отчёту и CSV. Тесты прошли. |
| [#17](https://github.com/bors1n/borsin-personal-site/issues/17) SEO | Проверено | SEO-метаданные, превью ссылок, sitemap и запрет индексации тестовой версии. HTTP-тесты прошли. |
| [#18](https://github.com/bors1n/borsin-personal-site/issues/18) Резервное копирование | Проверено | 2 теста CLI и восстановления. Архив SQLite и медиа, атомарное сохранение. |
| [#19](https://github.com/bors1n/borsin-personal-site/issues/19) Docker Compose и CI | Проверено | [GitHub Actions](https://github.com/bors1n/borsin-personal-site/actions/runs/51497205962) подтвердил запуск контейнера, выдачу статики и сохранность SQLite и медиа после пересоздания. |
| [#20](https://github.com/bors1n/borsin-personal-site/issues/20) Приёмка и запуск | Локальная приёмка и CI пройдены | 26 автотестов, строгий mypy, миграции, сборка статики, Edge на 7 ширинах. Выпуск на VPS ждёт вводные. |

## Контекст для продолжения

- Правила работы с 24 декабря 2026 года. Один чат, одна спецификация за раз, без субагентов. После спецификации обновлять этот контекст с результатами, проверками и открытыми решениями.
- Текущая спецификация — [MVP](SPEC.md). Коммит `c3b12c1` отправлен в `origin/main`. Тесты и контейнерные проверки в CI прошли. Выпуск пропущен, пока `DEPLOY_PRODUCTION` выключен.
- Следующая работа — выпуск #20 по [инструкции развёртывания](DEPLOYMENT.md). Нужны выбранный и настроенный домен, доступ к выделенному каталогу VPS, согласованные материалы, публичные контакты и резюме. Формат CV проверен на демонстрационном PDF.
