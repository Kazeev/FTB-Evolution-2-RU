"""Сборка перевода FTB Evolution 2. Исходные папки доступны только для чтения."""

import argparse
import collections
import hashlib
import io
import json
import re
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

URL = "https://mediafilez.forgecdn.net/files/10421/160/ftb-evolution-2-russian-neoforge-26.1.2-1.9.0.jar"
SHA = "cc718512d896c713b23ad01104b4f7f4409a7d61ded3de46ceae7ff2534e1a51"
PROFILES = {
    "df5285f7533d4ee2cf89c9cc6164538757ef6b7072e442b67c4593cf1ca5b494": "FTB 1.12.0",
    "5f8f9d11ff7b122bb8073ebe25b754c531a8bbd6916440738a1117b1879924a0": "BMProjects (4450)",
}
LANG = Path("config/ftbquests/quests/lang")
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("folder", nargs="?", default=".")
parser.add_argument("--jar", type=Path, help="Локальный JAR перевода 1.9.0")
parser.add_argument("--server", action="store_true")
parser.add_argument("--check", action="store_true")
args = parser.parse_args()
root = Path(args.folder).resolve() / LANG


def load(f):
    return json.loads(re.sub(r",\s*(?=[\]}])", "", f.read_text("utf-8-sig")))


chapters = {
    p.relative_to(root / "en_us"): load(p) for p in (root / "en_us").rglob("*.json5")
}
english = {k: v for chapter in chapters.values() for k, v in chapter.items()}
digest = hashlib.sha256(
    json.dumps(english, sort_keys=True, ensure_ascii=False).encode()
).hexdigest()
profile = PROFILES.get(digest)
if (
    not profile
    or len(chapters) != 55
    or sum(map(len, chapters.values())) != len(english)
):
    sys.exit("Папка или версия квестов не поддерживается. Ничего не записано.")
print(profile, len(english))
if args.check:
    sys.exit(0)
if args.jar:
    raw = args.jar.read_bytes()
else:
    print("Загрузка Russian Localization 1.9.0 с ForgeCDN...")
    with urllib.request.urlopen(URL, timeout=60) as response:
        raw = response.read(32 * 1024 * 1024)
if hashlib.sha256(raw).hexdigest() != SHA:
    sys.exit("Не совпала контрольная сумма JAR. Установка остановлена.")
z = zipfile.ZipFile(io.BytesIO(raw))
t = json.loads(z.read("ftbevo2ru/quests.json"))


def fix(s):
    for a, b in [
        ("цертусового кварца", "истинного кварца"),
        ("Цертусовый кварц", "Истинный кварц"),
        ("цертусовый кварц", "истинный кварц"),
        ("цертусовому кварцу", "истинному кварцу"),
        ("цертусовым кварцем", "истинным кварцем"),
        ("зарождающиеся блоки цертуса", "зарождающихся блоков истинного кварца"),
    ]:
        s = s.replace(a, b)
    return s


custom = {
    "6F50BE": """Для создания заклинаний постройте &3алтарь создания&r. Он принимает ингредиенты по одному. Сделайте &aядро алтаря&r и шесть блоков &2магической стены&r. Готовая конструкция показана над заданием.
Раз в секунду алтарь проверяет форму. Если всё собрано правильно, ядро примет вид строительного блока.
{@pagebreak}
1. Выложите пол 5×5 с декоративным блоком в центре.
2. На противоположных краях возведите стены 3×3. В каждом ряду между двумя строительными блоками ставьте магическую стену.
3. Крыша 5×3 соединяет стены. В центре поместите ядро, по бокам от него по строительному блоку. Над каждой магической стеной поставьте ступеньку, вдоль длинных краёв по три ступеньки, в углах декоративные блоки.
4. Под крышей с внутренней стороны стен поставьте четыре перевёрнутые ступеньки.
Остальное пространство 5×5×5 оставьте пустым. Направление ступенек показано в компендиуме.
{@pagebreak}
В углу открытой стороны поставьте на пол кафедру для рецепта заклинания. На другом конце той же стороны, на блок выше, закрепите на стене рычаг. Он включает подачу этерия для сложных заклинаний.
{@pagebreak}
Число разных ингредиентов ограничено мощностью алтаря. Сложите очки материала каркаса и отделки. Используйте один материал каркаса с подходящими ступенями и одинаковую отделку во всех пяти точках.
Каркас даёт от 1 до 6 очков. Доски дают 1, камень 2, каменные кирпичи или полированный камень 3, ведьмины доски, призмарин или кварц 4, незерские кирпичи или полированный чернит 5, эндерняковые кирпичи или пурпур 6.
Отделка из стекла даёт 1, железа 4, золота 9, алмаза 11, блока солнечного камня 15.
Каменные кирпичи с золотом дают 12 очков, этого хватит на снаряд с эффектом копания. Максимум — 21.""",
    "1A850E": """&dЧёрный аурем&r создаёт тёмный этерий, вытягивая жизнь из существ в радиусе 2 блоков. Держите рядом живых мобов. Нежить и боссы невосприимчивы. Тёмный этерий нужен для призыва и срабатывания заклинаний при смерти.
{@pagebreak}
Нарисуйте магическим мелом узор осквернения вокруг обелиска по схеме в компендиуме. Поставьте четыре зажжённые свечи на отметках. Бросьте солнечный камень в радиусе 4 блоков, встаньте на обелиск и примените к себе заклинание огненного урона.
Для повышения уровня нужны те же колонны и катализаторы, что для призмы. Кварц замените незерскими кирпичами.
Аурем появляется на блок выше земли. Для кольца улучшения переставьте его на уровень земли. При разрушении он выпадает целиком.""",
    "5A8F4C": """&dОчиститель&r снимает чары и проклятия с помощью крови.
Чтобы перенести случайные чары на книгу, залейте 3 ведра крови и щёлкните по очистителю правой кнопкой сначала предметом, затем кровавой книгой (&cBlook&r). Все 3 ведра будут израсходованы.
Для снятия проклятия книга не нужна. Каждый уровень стоит 1 ведро крови. С кирки возмездия проклятия снять нельзя.""",
    "1B20BE": """&aЦентр кибернетических улучшений&r устанавливает 29 видов имплантов, включая полёт, броню, увеличение дальности и магнит для предметов.
Для постройки нужны десять ядер. Войдите в готовую машину, исследуйте улучшение и установите его, потратив указанные предметы и энергию.
{@pagebreak}
["", "Удерживайте ", {"keybind":"key.oritech.augment_screen","color":"yellow","hover_event":{"action":"show_text","value":"По умолчанию G"}}, ", наведите указатель на улучшение и отпустите клавишу, чтобы переключить его."]
&cВнимание!&r При разрушении центра исследования пропадут. Уже установленные импланты можно снова отсканировать кнопкой импорта.""",
    "724636": """Устанавливает гравитацию во всём чанке от 0 до 20, расходуя 1 FE за такт.
Меняются высота прыжка, скорость падения и урон от него. Эффект распространяется на стрелы, брошенные зелья, предметы, лодки, вагонетки и подожжённый динамит.
Без питания возвращается естественная гравитация — 9,81 на Земле, 1,62 на Луне и 0,5 на орбите. Настройки нескольких манипуляторов в одном чанке усредняются.""",
    "43D715": """Для действия пропитки держите в руке &aруку ведьмы&r. Она выпадает примерно из каждой второй ведьмы. Обряд призыва ведьмы поможет её найти.
Останки недавно погибших поблизости нежити, жителей и разбойников станут видны по частицам душ. Зажмите и отпустите правую кнопку мыши, чтобы за 500 единиц заряда поднять всех мертвецов в радиусе 8 блоков от точки прицела.
Сначала они сражаются за вас минуту. С повышением уровня время растёт, а на 10-м уровне ограничение исчезает. Для пополнения заряда проведите обряд зарядки.""",
}

extra = {
    "quest.1F9D424E8172A112.title": "&aАквариум",
    "quest.1F9D424E8172A112.quest_desc": [
        "Наполните &aаквариум&r водой из ведра. Присядьте и щёлкните по нему правой кнопкой мыши с полным пакетом в руке, чтобы выпустить рыбу.",
        "",
        "В этой сборке &eBetter Fishtanks&r отключает аквариум из Starcatcher.",
    ],
    "quest.1749497FC966AEFB.title": "&aПакет для рыбы",
    "quest.1749497FC966AEFB.quest_desc": [
        "Щёлкните по рыбе правой кнопкой мыши с &aпакетом для рыбы&r в руке. В каждом пакете помещается одна живая рыба."
    ],
    "quest.5D61821B89B22271.title": "&aКормление рыб",
    "quest.5D61821B89B22271.quest_desc": [
        "Когда рыбы начнут голодать, появится предупреждение. Приготовьте корм на &aстоле аквариумиста&r по рецепту из JEI.",
        "",
        "Положите его в ячейку &bкорма для рыб&r в аквариуме.",
    ],
    "quest.54BECF70662E7965.title": "Нанологическое ядро",
    "quest.54BECF70662E7965.quest_desc": [
        "Для следующего процессора понадобится &2пироксен&r. Его можно получить только из оливина.",
        "",
        "Обработайте сырой оливин. При зарядке промытого оливина в вольтовом инжекторе иногда выпадает пироксен. Для нанологического ядра поместите в дуговую печь 8 единиц пироксена, два логических ядра, ниобиевую пыль и 4 000 мВ аргона.",
    ],
}


def translate(k, v, existing):
    if (
        k in existing
        and type(existing[k]) is type(v)
        and re.search("[а-яА-ЯёЁ]", str(existing[k]))
    ):
        return existing[k]
    if k in extra:
        return extra[k]
    if (
        isinstance(v, list)
        and k[6:12] in custom
        and (profile.startswith("BM") or k[6:12] in ("1A850E", "1B20BE"))
    ):
        return custom[k[6:12]].splitlines()
    value = t[k]["text"]
    if type(value) is not type(v):
        raise ValueError(k)
    return [fix(x) for x in value] if isinstance(v, list) else fix(value)


result = {}
for name, chapter in chapters.items():
    path = root / "ru_ru" / name
    data = load(path) if path.exists() else {}
    data.update({k: translate(k, v, data) for k, v in chapter.items()})
    result[name] = data
dest = Path(tempfile.mkdtemp(prefix="FTB-RU-", dir=".")).resolve()
for name, data in result.items():
    path = dest / LANG / "ru_ru" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
if args.server:
    print("Готово. Перенесите config из", dest)
    sys.exit(0)
(dest / "resourcepacks").mkdir()
pack = dest / "resourcepacks" / "FTB-Evolution-2-RU-Local.zip"
prefix = "resourcepacks/russian/"
stats = collections.Counter()
with zipfile.ZipFile(pack, "w", zipfile.ZIP_DEFLATED) as out:
    for n in z.namelist():
        if n.endswith("/"):
            continue
        if n.startswith("META-INF/ftbevo2ru/licenses/") or n in [
            "THIRD-PARTY-NOTICES.md",
            "ftbevo2ru/source-attribution.json",
        ]:
            out.writestr(n, z.read(n))
            continue
        if not n.startswith(prefix):
            continue
        path = n[len(prefix) :]
        if path == "pack.png":
            continue
        s = z.read(n).decode("utf-8-sig").replace("\r\n", "\n")
        if path == "pack.mcmeta":
            data = json.loads(s)
            data["pack"][
                "description"
            ] = "FTB Evolution 2 • Русские справочники и интерфейсы • адаптация trickititit 1.9.0"
            s = json.dumps(data, ensure_ascii=False)
        if "/ae2guide/" in path or "/ae2/lang/" in path:
            s = fix(s)
        if path.endswith("certus_quartz_crystal_charged.md"):
            s = (
                s[: s.index("<ItemLink")]
                + 'Поместите <ItemLink id="certus_quartz_crystal" /> в <ItemLink id="charger" />, чтобы зарядить его.\n\nИз заряженного кристалла можно получить <ItemLink id="fluix_crystal" /> и [зарождающиеся блоки истинного кварца](../items-blocks-machines/budding_certus.md).\n\n'
                + s[s.index("## ") :]
            )
        if path.endswith(".json"):
            data = json.loads(s)
            if "/lang/" in path:
                stats["lang"] += len(data)
        stats[Path(path).suffix] += 1
        if "/patchouli_books/" in path:
            stats["books"] += 1
        out.writestr(path, s.encode())
print(stats)
with zipfile.ZipFile(pack) as check:
    assert check.testzip() == None
print("Готово. Перенесите config и resourcepacks из", dest)
