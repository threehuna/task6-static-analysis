# Домашнее задание 6. Статический анализ и CI

[Аналитический отчёт](ANALYSIS.md) · [Результаты GitHub Actions](evidence/after.md) · [Все запуски](https://github.com/threehuna/task6-static-analysis/actions)

Для локальной проверки нужны Python 3.12, Java 21 и Bash. Запустите из корня проекта.

~~~bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt -r requirements-ci.txt
bash check.sh
~~~

Результат появится в report.md. Системные тесты сами запускают Java из папки server на свободном порту с временной базой. Если задан SERVER_URL, тесты используют указанный сервер и создают там тестовые записи.

После каждого push и pull request GitHub Actions публикует вывод в сводке запуска. В разделе Artifacts успешного запуска доступен архив static-analysis с файлом report.md. Снимок в evidence относится к первой успешной проверке кода. Для последующих изменений используйте отчёт соответствующего запуска.
