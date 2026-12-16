# KAFEDRA — портал для преподавателей

На портале преподаватель сможет посмотреть расписание на день или неделю, узнать свою учебную нагрузку и сверить часы по каждой дисциплине и группе.

---

## Паспорт проекта

| Поле | Значение |
|------|----------|
| **Название** | KAFEDRA — портал для преподавателей (MVP) |
| **Цель** | Объединить расписание и план учебной нагрузки на одном сайте, чтобы преподаватель мог сверить часы за семестр без ручного подсчёта занятий. |
| **Руководитель / студент** | [Nataly221272](https://github.com/Nataly221272) |
| **Группа** | 24 |
| **Этап** | [Инициация и планирование](https://github.com/Nataly221272/KAFEDRA/milestone/1) → согласование требований → разработка MVP |
| **Тема** | Расписание занятий и учёт учебной нагрузки преподавателей кафедры |
| **Стек** | Python для обработки файлов Excel и Word. Для первой версии предварительно выбраны FastAPI, PostgreSQL, HTML, CSS и JavaScript. |

---

## Как запустить локально

Экран расписания доступен для проверки в ветке [feature/schedule-preview](https://github.com/Nataly221272/KAFEDRA/tree/feature/schedule-preview#как-запустить-локально). Инструкция по запуску находится в README этой ветки.

### Демо онлайн

Демонстрационная версия пока не опубликована.

---

## Структура репозитория

В README приведены паспорт проекта и ссылки на доску. В каталоге [docs](docs/) собраны материалы по инициации проекта и анализу требований.

### Требования к порталу

- [Паспорт проекта](docs/project-charter.md)
- [Вопросы к преподавателю и рабочие допущения](docs/interview.md)
- [Команда](docs/team.md)
- [Матрица ответственности RACI](docs/raci.md)
- [Реестр требований](docs/requirements.md)
- [Пользовательские истории](docs/user-stories.md)
- [Сравнение предложений и рецензия](docs/requirements-review.md)
- [Техническое задание](docs/technical-specification.md)
- [Журнал решений](docs/decisions.md)

[Requirements](https://github.com/users/Nataly221272/projects/3/views/3) — таблица для участников закрытого проекта. Пять задач планирования обязательны для завершения этапа. Приоритеты отдельных функций указаны в [реестре](docs/requirements.md).

---

## Управление проектом

### Labels

[Метки проекта](https://github.com/Nataly221272/KAFEDRA/labels) — `management`, `analysis`, `architecture`, `development`, `testing`, `risk`, `rework`.

### Milestone

[Инициация и планирование](https://github.com/Nataly221272/KAFEDRA/milestone/1) — до 22 декабря 2026 года.

### Issues

Работы сгруппированы по четырём результатам — требования и план, прототип, проверка и запуск.

### Project Board

[Доска проекта](https://github.com/users/Nataly221272/projects/3/views/1) · [Таблица задач](https://github.com/users/Nataly221272/projects/3/views/2)

Статусы задач — Backlog → Todo → In Progress → Review → Done.

### План разработки

- [Состав работ и трудозатраты](docs/wbs.md)
- [Связь требований с задачами](docs/traceability-matrix.md)
- [Календарный план и критический путь](docs/schedule.md)
- [Иерархия задач](https://github.com/Nataly221272/KAFEDRA/issues/8)
- [Таблица работ](https://github.com/users/Nataly221272/projects/3/views/4) и [Roadmap](https://github.com/users/Nataly221272/projects/3/views/5) для участников проекта

---|--------|-------|
| [#1](https://github.com/Nataly221272/KAFEDRA/issues/1) | Описать сверку нагрузки из Excel с расписанием в Word | analysis |
| [#2](https://github.com/Nataly221272/KAFEDRA/issues/2) | Определить цели и границы первой версии сайта | management, analysis |
| [#3](https://github.com/Nataly221272/KAFEDRA/issues/3) | Распределить роли и ответственность в проекте | management |
| [#6](https://github.com/Nataly221272/KAFEDRA/issues/6) | Сформулировать требования к расчёту часов и заявкам в деканат | analysis |
| [#4](https://github.com/Nataly221272/KAFEDRA/issues/4) | Составить календарный план разработки сайта | management |

---

## Разработка и проверка

- [Правила работы](AGENTS.md) и [обмен информацией](docs/communication-plan.md)
- [Затраты времени](docs/budget.md) и [таблица ресурсов](https://github.com/users/Nataly221272/projects/3/views/6)
- [Критерии готовности](docs/definition-of-done.md) и [проверка расписания](docs/test-plan.md)

## Контроль качества

- [Риски](docs/risk-register.md) и [изменения проекта](docs/change-register.md)
- [Результаты проверки расписания](docs/performance.md)
- [Версия с загрузкой Excel и Word](https://github.com/Nataly221272/KAFEDRA/tree/feature/file-import#как-запустить-локально) для локальной проверки

## Возможности MVP

- **Расписание.** Просмотр занятий на день или неделю по данным из документа Word.
- **Учебная нагрузка.** Просмотр плановых часов из таблицы Excel по дисциплинам и группам.
- **Сверка часов.** Подсчёт часов по расписанию за семестр и сравнение с плановой нагрузкой.

---

## Лицензия

Лицензия пока не выбрана.
