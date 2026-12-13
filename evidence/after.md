# Результаты проверок

Коммит 1586c52

## black --check --diff src tests

~~~text
All done! ✨ 🍰 ✨
17 files would be left unchanged.
~~~

Код возврата 0

## flake8 src --extend-ignore=CCR001

~~~text
~~~

Код возврата 0

## flake8 src --max-cognitive-complexity=7 --select=CCR001

~~~text
~~~

Код возврата 0

## pyrefly check

~~~text
 INFO Checking project configured at `/home/runner/work/task6-static-analysis/task6-static-analysis/pyrefly.toml`
 INFO 0 errors
~~~

Код возврата 0

## vulture src vulture_whitelist.py

~~~text
~~~

Код возврата 0

## vulture tests vulture_tests.py

~~~text
~~~

Код возврата 0

## bandit -r src

~~~text
[main]	INFO	profile include tests: None
[main]	INFO	profile exclude tests: None
[main]	INFO	cli include tests: None
[main]	INFO	cli exclude tests: None
[main]	INFO	running on Python 3.12.16
Run started:2026-12-13 00:01:42.417630+00:00

Test results:
	No issues identified.

Code scanned:
	Total lines of code: 592
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 1

Run metrics:
	Total issues (by severity):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
	Total issues (by confidence):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
Files skipped (0):
~~~

Код возврата 0

## bandit -r tests -b evidence/bandit-tests.json

~~~text
[main]	INFO	profile include tests: None
[main]	INFO	profile exclude tests: None
[main]	INFO	cli include tests: None
[main]	INFO	cli exclude tests: None
[main]	INFO	running on Python 3.12.16
Run started:2026-12-13 00:01:42.660371+00:00

Test results:
	No issues identified.

Code scanned:
	Total lines of code: 1343
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 0

Run metrics:
	Total issues (by severity):
		Undefined: 0
		Low: 187
		Medium: 0
		High: 0
	Total issues (by confidence):
		Undefined: 0
		Low: 0
		Medium: 33
		High: 154
Files skipped (0):
~~~

Код возврата 0

## pytest -q

~~~text
........................................................................ [ 88%]
.........                                                                [100%]
81 passed in 8.41s
~~~

Код возврата 0

