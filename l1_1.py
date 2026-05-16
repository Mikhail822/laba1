from decimal import Decimal, InvalidOperation
import math
import random
from datetime import datetime, timedelta
import itertools


# --- Декораторы для заданий 14 и 15 ---
def non_empty(func):
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        if isinstance(result, list):
            # Фильтруем пустые строки и None
            return [x for x in result if x != "" and x is not None]
        return result
    return wrapper


def pre_process(a=0.97):
    def decorator(func):
        def wrapper(s, *args, **kwargs):
            # Создаем копию списка, чтобы не мутировать оригинал
            filtered_signal = list(s)
            # Применяем фильтр s[i] = s[i] - a * s[i-1] с конца, чтобы не портить предыдущие значения
            for i in range(len(filtered_signal) - 1, 0, -1):
                filtered_signal[i] = round(filtered_signal[i] - a * filtered_signal[i - 1], 4)
            # Для s[0] s[i-1] не существует в рамках задачи, оставляем без изменений или s[0] = s[0]
            return func(filtered_signal, *args, **kwargs)
        return wrapper
    return decorator


# --- Генераторы для заданий 11, 12, 13 ---
def frange(start, stop, step):
    current = start
    # Используем round, чтобы избежать проблем с точностью float (например, 1.1000000000000001)
    # Определяем количество знаков после запятой по шагу
    precision = len(str(step).split('.')[1]) if '.' in str(step) else 1
    while current < stop if step > 0 else current > stop:
        yield round(current, precision)
        current += step


def get_frames(signal, size=1024, overlap=0.5):
    step = int(size * (1 - overlap))
    if step <= 0:
        raise ValueError("Степень перекрытия слишком велика или размер окна слишком мал.")
    
    for i in range(0, len(signal), step):
        frame = signal[i:i + size]
        if len(frame) == size:  # Обычно возвращают только полные окна
            yield frame


def extra_enumerate(x):
    total_sum = sum(x)
    cum = 0
    for i, elem in enumerate(x):
        cum += elem
        frac = cum / total_sum if total_sum != 0 else 0
        yield i, elem, cum, round(frac, 4)


# --- Реализации тестовых функций для демонстрации декораторов ---
@non_empty
def get_pages():
    return ['chapter1', '', 'contents', None, 'line1']


@pre_process(a=0.93)
def plot_signal(s):
    return s


# --- Главное Меню и Задачи ---
def main():
    while True:
        print("\n" + "="*50)
        print("ГЛАВНОЕ МЕНЮ (Выберите номер задания):")
        print("1.  Конвертер валют (руб/коп)")
        print("2.  Проверка списка на возрастание")
        print("3.  Маскирование номера дебетовой карты")
        print("4.  Сортировка слов по длине")
        print("5.  Перевод слов с заглавной буквы в ВЕРХНИЙ РЕГИСТР")
        print("6.  Символы, встречающиеся ровно один раз")
        print("7.  Генератор ссылок (добавление http:// и .com)")
        print("8.  Дополнение массива нулями до степени двойки")
        print("9.  Имитация банкомата")
        print("10. Проверка надежности пароля")
        print("11. Генератор frange()")
        print("12. Оконная декомпозиция (get_frames)")
        print("13. Генератор extra_enumerate()")
        print("14. Декоратор @non_empty")
        print("15. Декоратор @pre_process")
        print("16. Футбольные группы и календарь игр")
        print("0.  ВЫХОД")
        print("="*50)
        
        choice = input("Введите номер задачи: ").strip()
        
        if choice == '0':
            print("Выход из программы. До свидания!")
            break
            
        elif choice == '1':
            print("\n--- Задание 1 ---")
            user_input = input("Введите вещественное число: ")
            try:
                sanitized = user_input.replace(",", ".")
                amount = Decimal(sanitized)
                if amount < 0:
                    raise ValueError("Некорректный формат!")
                rubles = int(amount)
                kopecks = int((amount - rubles) * 100)
                print(f"Результат: «{rubles} руб. {kopecks:02d} коп.»")
            except (InvalidOperation, ValueError):
                print("Некорректный формат!")
                
        elif choice == '2':
            print("\n--- Задание 2 ---")
            # Программно заданный список
            my_list = [1, 3, 5, 8, 12]
            print(f"Проверяемый список: {my_list}")
            
            # Проверяем, строго ли возрастает последовательность
            is_increasing = all(my_list[i] < my_list[i+1] for i in range(len(my_list)-1))
            print(f"Результат: {is_increasing}")
            
        elif choice == '3':
            print("\n--- Задание 3 ---")
            card_num = input("Введите 16-значный номер карты: ").replace(" ", "")
            if len(card_num) == 16 and card_num.isdigit():
                hidden_card = f"{card_num[:4]} **** **** {card_num[12:]}"
                print(f"Результат: {hidden_card}")
            else:
                print("Ошибка: Номер должен состоять ровно из 16 цифр!")
                
        elif choice == '4':
            print("\n--- Задание 4 ---")
            text = input("Введите текст: ")
            # Очистим немного от базовых знаков препинания для корректного разделения
            for char in ",.!?()\"';:":
                text = text.replace(char, " ")
            words = text.split()
            
            long_words = [w for w in words if len(w) > 7]
            mid_words = [w for w in words if 4 <= len(w) <= 7]
            short_words = [w for w in words if len(w) < 4]
            
            print("\nРезультат сортировки:")
            print(f"Больше 7 символов: {', '.join(long_words)}")
            print(f"От 4 до 7 символов: {', '.join(mid_words)}")
            print(f"Остальные слова:   {', '.join(short_words)}")
            
        elif choice == '5':
            print("\n--- Задание 5 ---")
            text = input("Введите предложение (например: «город Донецк, река Кальмиус»):\n")
            words_and_delimiters = []
            current_word = ""
            
            # Разбираем строку, сохраняя пробелы и запятые
            for char in text:
                if char.isalnum():
                    current_word += char
                else:
                    if current_word:
                        if current_word[0].isupper():
                            current_word = current_word.upper()
                        words_and_delimiters.append(current_word)
                        current_word = ""
                    words_and_delimiters.append(char)
            if current_word:
                if current_word[0].isupper():
                    current_word = current_word.upper()
                words_and_delimiters.append(current_word)
                
            res = "".join(words_and_delimiters)
            print(f"Результат: {res}")
            
        elif choice == '6':
            print("\n--- Задание 6 ---")
            text = input("Введите текст: ")
            # Находим уникальные символы (учитывая регистр и пробелы)
            unique_chars = [char for char in text if text.count(char) == 1]
            print(f"Символы, входящие ровно 1 раз: {unique_chars}")
            
        elif choice == '7':
            print("\n--- Задание 7 ---")
            addresses = ["www.google.com", "www.yandex.ru", "github.com", "www.wikipedia.org", "www.apple"]
            print(f"Исходный список адресов:\n{addresses}")
            
            # Генератор списка с условиями
            updated_addresses = [
                (f"http://{addr}" if not addr.endswith(".com") else f"http://{addr}") 
                if addr.startswith("www.") and addr.endswith(".com") 
                else (f"http://{addr}.com" if addr.startswith("www.") else addr) 
                for addr in addresses
            ]
            # Более читаемый эквивалент внутри генератора:
            updated_addresses = [
                f"http://{addr}" if addr.endswith(".com") else f"http://{addr}.com"
                for addr in addresses if addr.startswith("www.")
            ]
            # Но по заданию нужно обработать ВЕСЬ список (или отфильтровать? Сделаем обработку подходящих):
            updated_addresses = [
                f"http://{addr}" if addr.endswith(".com") else f"http://{addr}.com" 
                if addr.startswith("www.") else addr # Если не начинается на www, оставляем как есть
                for addr in addresses
            ]
            # Корректная логика: если начинается на www -> добавляем http://. Потом смотрим конец, если не .com -> добавляем .com
            updated_addresses = [
                (f"http://{addr}" if addr.endswith(".com") else f"http://{addr}.com") 
                if addr.startswith("www.") else addr 
                for addr in addresses
            ]
            
            print(f"Измененный список:\n{updated_addresses}")
            
        elif choice == '8':
            print("\n--- Задание 8 ---")
            n = random.randint(1, 10000)
            print(f"Сгенерировано n = {n}")
            # Создаем массив случайных чисел размера n
            arr = [random.randint(1, 100) for _ in range(n)]
            
            # Ищем ближайшую сверху степень двойки
            next_power_of_two = 1
            while next_power_of_two < n:
                next_power_of_two *= 2
                
            zeros_to_add = next_power_of_two - n
            arr.extend([0] * zeros_to_add)
            
            print(f"Ближайшая степень двойки: {next_power_of_two}")
            print(f"Добавлено нулей: {zeros_to_add}")
            print(f"Итоговый размер массива: {len(arr)}")
            
        elif choice == '9':
            print("\n--- Задание 9 ---")
            # Структура данных для купюр (Достоинство: Количество)
            atm_vault = {1000: 10, 500: 5, 100: 20, 50: 10, 10: 50}
            print(f"Доступные купюры в банкомате: {atm_vault}")
            
            try:
                requested_amount = int(input("Введите запрашиваемую сумму: "))
                if requested_amount <= 0:
                    raise ValueError
                
                temp_amount = requested_amount
                dispensed_notes = {}
                
                # Обходим купюры от большего достоинства к меньшему
                for nominal in sorted(atm_vault.keys(), reverse=True):
                    if temp_amount >= nominal:
                        needed = temp_amount // nominal
                        actual = min(needed, atm_vault[nominal])
                        if actual > 0:
                            dispensed_notes[nominal] = actual
                            temp_amount -= actual * nominal
                
                if temp_amount == 0:
                    # Форматируем вывод как в примере: 5*1000 + 3*100...
                    result_str = " + ".join([f"{count}*{nominal}" for nominal, count in dispensed_notes.items()])
                    print(f"Выдано: {result_str}")
                else:
                    print("Операция не может быть выполнена! (Недостаточно купюр или неверная сумма)")
            except ValueError:
                print("Некорректная сумма!")
                
        elif choice == '10':
            print("\n--- Задание 10 (Творческое) ---")
            password = input("Введите пароль для проверки: ")
            
            score = 0
            feedback = []
            
            if len(password) >= 8: score += 1
            else: feedback.append("Пароль слишком короткий (меньше 8 символов)")
                
            if any(c.islower() for c in password): score += 1
            else: feedback.append("Добавьте строчные буквы (a-z)")
                
            if any(c.isupper() for c in password): score += 1
            else: feedback.append("Добавьте заглавные буквы (A-Z)")
                
            if any(c.isdigit() for c in password): score += 1
            else: feedback.append("Добавьте цифры (0-9)")
                
            if any(c in "!@#$%^&*()-_=+[{]};:'\",<.>/?|\\" for c in password): score += 1
            else: feedback.append("Добавьте спецсимволы (например, !, @, #, $)")
            
            print(f"Оценка надежности: {score}/5")
            if score == 5:
                print("Надежность: ОТЛИЧНАЯ! Пароль очень сильный.")
            elif score >= 3:
                print("Надежность: СРЕДНЯЯ. Стоит улучшить.")
            else:
                print("Надежность: СЛАБАЯ! Пароль уязвим.")
            if feedback:
                print("Рекомендации:")
                for item in feedback: print(f" - {item}")
                
        elif choice == '11':
            print("\n--- Задание 11 ---")
            print("Тест генератора frange(1, 5, 0.1):")
            for x in frange(1, 5, 0.1):
                print(x, end=" ")
            print()
            
        elif choice == '12':
            print("\n--- Задание 12 ---")
            # Демонстрационный сигнал (список от 1 до 15)
            signal = list(range(1, 16))
            print(f"Входной сигнал: {signal}")
            size = 4
            overlap = 0.5
            print(f"Параметры декомпозиции: size={size}, overlap={overlap}")
            
            for frame in get_frames(signal, size=size, overlap=overlap):
                print(frame)
                
        elif choice == '13':
            print("\n--- Задание 13 ---")
            x = [1, 3, 4, 2]
            print(f"Исходный список: {x}")
            for i, elem, cum, frac in extra_enumerate(x):
                print(f"Элемент: {elem}, Накопленная сумма: {cum}, Доля: {frac}")
                
        elif choice == '14':
            print("\n--- Задание 14 ---")
            print("Вызов функции get_pages(), обернутой в @non_empty...")
            print("Исходный список внутри функции: ['chapter1', '', 'contents', None, 'line1']")
            print(f"Результат работы декоратора: {get_pages()}")
            
        elif choice == '15':
            print("\n--- Задание 15 ---")
            signal_data = [10, 20, 30, 40]
            print(f"Исходный сигнал: {signal_data}")
            print("Результат работы @pre_process(a=0.93):")
            processed = plot_signal(signal_data)
            print(processed)
            
        elif choice == '16':
            print("\n--- Задание 16 ---")
            teams = [f"Команда_{i}" for i in range(1, 17)]
            random.shuffle(teams)
            
            # Формируем 4 группы по 4 команды
            groups = [teams[i:i+4] for i in range(0, 16, 4)]
            
            print("=== СФОРМИРОВАННЫЕ ГРУППЫ ===")
            for idx, group in enumerate(groups, 1):
                print(f"Группа {chr(64+idx)}: {', '.join(group)}")
            
            print("\n=== КАЛЕНДАРЬ ИГР ===")
            # Генерируем все уникальные матчи внутри каждой группы
            all_matches = []
            for group in groups:
                all_matches.extend(list(itertools.combinations(group, 2)))
            
            # Перемешаем матчи, чтобы они шли вразнобой
            random.shuffle(all_matches)
            
            # Начальная дата: 14 сентября 2016 года, 22:45
            current_date = datetime(2016, 9, 14, 22, 45)
            
            # Допустим, за один игровой день (среду) играется несколько матчей (например, 4)
            matches_per_day = 4
            for i, match in enumerate(all_matches):
                if i > 0 and i % matches_per_day == 0:
                    # Каждые 2 недели
                    current_date += timedelta(weeks=2)
                
                date_str = current_date.strftime("%d/%m/%Y, %H:%M")
                print(f"{date_str} | {match[0]} VS {match[1]}")
                
        else:
            print("Неверный ввод! Пожалуйста, выберите число от 0 до 16.")


if __name__ == "__main__":
    main()