# Аудит контрактов для товарных позиций заказа

**Дата:** 2026-11-28  
**Ветка:** `develop`  
**База аудита:** `9cbd5775caf3981bb3b64f7301396263e0e4ff7b`  
**Тип:** GitHub-only анализ фактического backend-кода; runtime-код не изменялся.

## 1. Material — PARTIALLY_IMPLEMENTED

Фактические контракты:

- Domain: `Material(name, article, unit, description, archived)`.
- ORM: таблица `materials`; `article` уникальный и nullable; `unit` обязателен.
- Application: create/get/get_all/update/archive/restore.
- API: `/materials` — list/detail/create/update/archive/restore.
- Material не содержит цены, валюты, категории/типа товара, налоговых атрибутов или ссылки на прайс-лист.
- `get_all()` возвращает все записи без фильтрации архивных материалов.
- Роли в Application Service: OPERATOR, ADMIN, WAREHOUSE для создания/изменения/архивации.

Вывод: Material подходит как базовая номенклатура, но не как коммерческая позиция с ценой. Перед созданием товарной строки нужно определить поведение при выборе архивного материала; не добавлять цену в Material.

## 2. Warehouse — IMPLEMENTED STOCK CORE, MISSING ORDER-LINE ALLOCATION

Фактические контракты:

- `WarehouseStock` — количество и резерв в разрезе `warehouse_id + material_id`.
- ORM использует `Numeric(12, 3)`; Domain и Application работают с `float`. Денежные значения сюда не относятся.
- Доступно = `quantity - reserved_quantity`; Domain проверяет положительное количество и доступность при reserve/remove.
- Репозиторий блокирует родительский Warehouse и существующую Stock-строку через `SELECT ... FOR UPDATE`; блокировка Warehouse сериализует сценарий создания первой Stock-строки.
- `WarehouseMovement` хранит warehouse, material, type, quantity, optional `order_id`, optional comment.
- Типы: RECEIPT, ISSUE, RESERVATION, RELEASE, ADJUSTMENT. В Application создание ADJUSTMENT отклоняется.
- `WarehouseApplicationService` выполняет изменение остатка и создание движения в одной Unit of Work.
- Роли для складских операций: ADMIN, WAREHOUSE.
- `POST /warehouse-movements/` принимает order_id, но не идентификатор товарной строки.
- RESERVATION не создаёт самостоятельной записи allocation, связывающей количество с конкретной товарной строкой.
- ISSUE может выполняться напрямую из доступного остатка и не требует существующего резерва. Это позволяет немедленную выдачу, но не обеспечивает связь с обязательством конкретной товарной строки.
- Отдельного типа RETURN и TRANSFER в текущем enum нет.

Вывод: текущий складовой остаток нельзя дублировать в заказе. Для отложенной передачи потребуется новая allocation-связь резерва с OrderProductItem, Warehouse и количеством; она должна обновлять WarehouseStock и ledger атомарно. Для немедленной выдачи потребуется транзакционная проверка доступности и привязка факта выдачи к товарной строке. Нельзя считать одно поле order_id достаточной связью.

## 3. Order / OrderItem — СИ-КОНТУР, ТОВАРНОГО КОНТУРА НЕТ

Фактические контракты:

- Domain aggregate `Order` содержит Customer, номер, даты, статус и `items: list[OrderItem]`; отдельной коллекции товарных позиций нет.
- ORM `Order` имеет relationship только с `OrderItem` и производственными движениями.
- `OrderItem` содержит ссылки на Instrument/InstrumentType, quantity, requested_operations и комментарии; ORM также связывает позицию с Verification, Diagnostic и Repair.
- `OrderApplicationService.add_item()` разворачивает переданное quantity в несколько записей `OrderItem` с quantity=1. Поэтому текущий сценарий не подходит для 100 одинаковых товаров одной строкой.
- Mapper сохраняет/загружает только OrderItem; отдельный OrderProductItem отсутствует.
- Статусы включают NEW, REGISTERED, IN_WORK, WAITING, COMPLETED, ISSUED, CLOSED, CANCELLED.
- В Domain Order на проверенном commit есть переходы register/start_work/confirm_readiness/reopen_for_new_work. Методов выдачи и закрытия нет; наличие enum-значений ISSUED/CLOSED не доказывает реализованные use cases.
- Readiness evaluator опирается на запрошенные операции OrderItem и производственные execution records. Товарных обязательств он не видит.
- `OrderRepository.get_for_update()` и SQLAlchemy `SELECT ... FOR UPDATE` существуют. Application методы добавления/изменения OrderItem используют `get()`, а не `get_for_update()`; новый товарный lifecycle должен определить единый lock protocol для всех конкурирующих изменений Order и товарных строк.

Вывод: OrderProductItem должен быть отдельной сущностью/таблицей и отдельной частью aggregate/read model, не расширением OrderItem для СИ. Существующую готовность работ по СИ не переписывать. Проверки ISSUED/CLOSED проектировать как отдельные транзакционные use cases, учитывающие СИ, товарные обязательства и согласованные решения.

## 4. PriceList — PARTIALLY_IMPLEMENTED, НЕ ГОТОВ ДЛЯ SNAPSHOT ЦЕНЫ

Фактические контракты:

- Domain PriceList содержит name, type, currency, validity dates, active flag, description, items.
- Domain PriceListItem содержит service_code, name, Decimal price, unit, description.
- ORM PriceListItem использует Numeric(12, 2), но привязка позиции — `service_code`, а не универсальная ссылка на Material.
- Application позволяет добавлять, изменять цену/описание и удалять позиции; обнаруженного version/history/snapshot механизма нет.
- `PriceListMapper.to_domain()` и `to_model()` не преобразуют `items`, хотя ORM relationship и Domain collection существуют.
- `PriceListRead` не включает позиции; для строк есть отдельный router `/price-list-items`.
- PriceList Application Service не использует UnitOfWork и не содержит ролевой проверки; API требует аутентификацию и CSRF для изменений, но тесты проверяют именно эти зависимости, не ролевую матрицу.
- Выбор активного прайс-листа в repository фильтрует `is_active`; проверка периода действия в прочитанном query/repository-контракте не обнаружена.

Вывод: не использовать существующий PriceList как готовый источник цены товара и не строить на нём цену-снимок продажи без отдельного проектирования. До коммерческого использования отдельно исправить/проверить маппинг items интеграционными тестами и определить связь товарного каталога с ценовой позицией, валюту, точность, момент фиксации и immutable snapshot.

## 5. Document и бухгалтерские данные — НЕ ГОТОВЫЕ ИНТЕГРАЦИИ

Фактические контракты:

- ORM Document содержит optional order_id, optional document_template_id, name, optional file_path, comment.
- DocumentTemplate содержит name, document_type, version, template_path, description.
- В дереве backend на базе аудита нет Document domain/application/repository/API router/schema; ORM-модели сами по себе не образуют workflow загрузки/согласования/подписания.
- Поиск дерева backend по payment/invoice/accounting/finance не выявил соответствующих application/domain/API контуров. Финансовые модели и подтверждение оплаты не реализованы в проверенных путях.
- Отдельная связь Document с товарной строкой отсутствует.

Вывод: бухгалтерский контур должен передавать подтверждение оплаты через отдельно определённый контракт/интеграцию. Нельзя выдумывать endpoint или хранить сведения об оплате в комментарии к складу/заказу. Документы согласования/evidence можно связать с заказом на первом этапе только после определения безопасного Document workflow; текущая ORM-модель недостаточна для полноценного подтверждения.

## 6. Рекомендуемая последовательность проектирования

1. Утвердить минимальные поля OrderProductItem: order, material, requested quantity, unit snapshot/validation, lifecycle state derived from append-only decisions and operations; price snapshot — после определения коммерческого источника.
2. Определить append-only CustomerDecision с affected quantity, decision type, actor, customer representative, confirmation method, timestamp, reason/evidence reference. Отсутствие ответа не создаёт consent.
3. Определить замену как новую OrderProductItem со ссылкой на исходную; исходная позиция не удаляется и не переписывается.
4. Определить StockReservation allocation на конкретную товарную строку, склад и количество; связать reserve/release/issue ledger с allocation в одной UoW.
5. Отдельно определить немедленную выдачу без предварительного резерва и её атомарную проверку наличия.
6. Спроектировать sale operation отдельно от stock issue; sale before receipt допустима по согласованию, физическая выдача — только при наличии.
7. Зафиксировать бухгалтерский input contract для payment confirmation до включения оплаты в gate CLOSED.
8. Добавить отдельные use cases для ISSUED и CLOSED с lock Order и проверкой всех СИ/товарных обязательств.
9. Исправлять PriceList persistence и интеграцию только отдельной узкой задачей с тестами; не смешивать её с товарной сущностью.

## 7. Ограничения аудита

- Анализ выполнен чтением фактических файлов GitHub на указанном commit; локальные тесты и runtime-проверка не выполнялись.
- Не вносились изменения runtime-кода, API, БД, миграций, frontend или production.
- Этот checkpoint фиксирует фактические границы и пробелы, но не утверждает имена ORM/domain классов и API для ещё не реализованного товарного контура.
