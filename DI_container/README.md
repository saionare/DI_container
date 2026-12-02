три режима времени жизни зависимостей:
- **Singleton** — один экземпляр на весь контейнер.
- **Scoped** — один экземпляр в пределах одного HTTP-запроса (одного Scope).
- **Transient** — новый экземпляр при каждом разрешении зависимости.


```powershell
py -3.14 -m venv .venv
.venv\Scripts\activate
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn server:app --reload
```

в браузере:
- http://127.0.0.1:8000 — главная страница сервера.
- http://127.0.0.1:8000/docs — интерактивная документация Swagger UI.
- http://127.0.0.1:8000/demo — проверка трёх режимов.



## Тесты
```bash
python -m unittest discover -s tests -v
```

