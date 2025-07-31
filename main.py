import requests
import csv
from bs4 import BeautifulSoup

BASE_URL   = "http://185.244.219.162/phpmyadmin"
LOGIN_URL  = f"{BASE_URL}/index.php"
BROWSE_URL = (
    f"{BASE_URL}/index.php"
    "?route=/sql&server=1&db=testDB&table=users&pos=0"
)

USERNAME = "test"
PASSWORD = "JHFBdsyf2eg8*"

session = requests.Session()

# 1) GET /index.php → token + set_session
r1 = session.get(LOGIN_URL)
soup1 = BeautifulSoup(r1.text, "html.parser")
token      = soup1.find("input", {"name": "token"})["value"]
set_sess   = soup1.find("input", {"name": "set_session"})["value"]

# 2) POST /index.php?route=/ → логин
login_payload = {
    "set_session":  set_sess,
    "pma_username": USERNAME,
    "pma_password": PASSWORD,
    "server":       "1",
    "route":        "/",
    "token":        token,
}
r2 = session.post(f"{LOGIN_URL}?route=/",
                  data=login_payload,
                  headers={"Referer": LOGIN_URL},
                  allow_redirects=False)
if r2.status_code != 302:
    print("[-] Не удалось войти в phpMyAdmin")
    exit(1)

# 3) GET Browse-страницы
r3 = session.get(BROWSE_URL)
if r3.status_code != 200:
    print("[-] Не удалось загрузить страницу users")
    exit(1)

# 4) Парсим HTML и находим таблицу
soup3 = BeautifulSoup(r3.text, "html.parser")
table = soup3.select_one("table.table_results")
if not table:
    print("[-] Таблица результатов не найдена")
    exit(1)

# 5) Извлекаем только два последних столбца каждой строки
rows = []
for tr in table.find("tbody").find_all("tr"):
    tds = tr.find_all("td")
    if len(tds) < 2:
        continue
    # последние два <td> — это колонки id и name
    id_val   = tds[-2].get_text(strip=True)
    name_val = tds[-1].get_text(strip=True)
    # пропускаем, если id не число
    if not id_val.isdigit():
        continue
    rows.append({"id": id_val, "name": name_val})

with open("users.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
print("[+] Данные сохранены в users_dump.csv")

# 6) Вывод
print("\n[+] Содержимое таблицы users:")
for row in rows:
    print(row)

