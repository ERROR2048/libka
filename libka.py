import os


class Person:
    def __init__(self, name: str):
        self._name = name

    @property
    def name(self):
        return self._name

    def get_role(self):
        return "Неизвестная роль"

    def show_menu(self):
        print("Меню не определено.")

    def __str__(self):
        return f"{self.get_role()}: {self._name}"


class Librarian(Person):
    def __init__(self, name: str):
        super().__init__(name)

    def get_role(self):
        return "Библиотекарь"

    def show_menu(self):
        print("\n" + "=" * 50)
        print(f"  Меню библиотекаря ({self._name})")
        print("=" * 50)
        print("1. Добавить новую книгу")
        print("2. Удалить книгу из системы")
        print("3. Зарегистрировать нового пользователя")
        print("4. Просмотреть список всех пользователей")
        print("5. Просмотреть список всех книг (с их статусами)")
        print("0. Выйти")
        print("-" * 50)


class User(Person):
    def __init__(self, name: str, borrowed_books: list = None):
        super().__init__(name)
        self.__borrowed_books = borrowed_books if borrowed_books else []

    def get_role(self):
        return "Пользователь"

    def show_menu(self):
        print("\n" + "=" * 50)
        print(f"  Меню пользователя ({self._name})")
        print("=" * 50)
        print("1. Просмотреть доступные книги")
        print("2. Взять книгу")
        print("3. Вернуть книгу")
        print("4. Просмотреть список взятых мной книг")
        print("0. Выйти")
        print("-" * 50)

    def get_borrowed_books(self):
        return list(self.__borrowed_books)

    def borrow_book(self, book_title: str):
        self.__borrowed_books.append(book_title)

    def return_book(self, book_title: str):
        if book_title in self.__borrowed_books:
            self.__borrowed_books.remove(book_title)
            return True
        return False

    def has_book(self, book_title: str):
        return book_title in self.__borrowed_books


class Book:
    STATUS_AVAILABLE = "доступна"
    STATUS_BORROWED = "выдана"

    def __init__(self, title: str, author: str, status: str = None):
        self.__title = title
        self.__author = author
        self.__status = status if status else Book.STATUS_AVAILABLE

    @property
    def title(self):
        return self.__title

    @property
    def author(self):
        return self.__author

    @property
    def status(self):
        return self.__status

    def set_borrowed(self):
        self.__status = Book.STATUS_BORROWED

    def set_available(self):
        self.__status = Book.STATUS_AVAILABLE

    def is_available(self):
        return self.__status == Book.STATUS_AVAILABLE

    def __str__(self):
        return f'"{self.__title}" — {self.__author} [{self.__status}]'


class DataManager:
    BOOKS_FILE = "books.txt"
    USERS_FILE = "users.txt"
    LIBRARIANS_FILE = "librarians.txt"

    @staticmethod
    def load_books() -> list:
        books = []
        if not os.path.exists(DataManager.BOOKS_FILE):
            return books
        with open(DataManager.BOOKS_FILE, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = line.split("|")
                if len(parts) == 3:
                    title, author, status = parts
                    books.append(Book(title.strip(), author.strip(), status.strip()))
        return books

    @staticmethod
    def save_books(books: list):
        with open(DataManager.BOOKS_FILE, "w", encoding="utf-8") as f:
            for book in books:
                f.write(f"{book.title}|{book.author}|{book.status}\n")

    @staticmethod
    def load_users() -> list:
        users = []
        if not os.path.exists(DataManager.USERS_FILE):
            return users
        with open(DataManager.USERS_FILE, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = line.split("|")
                name = parts[0].strip()
                borrowed = []
                if len(parts) > 1 and parts[1].strip():
                    borrowed = [b.strip() for b in parts[1].split(",") if b.strip()]
                users.append(User(name, borrowed))
        return users

    @staticmethod
    def save_users(users: list):
        with open(DataManager.USERS_FILE, "w", encoding="utf-8") as f:
            for user in users:
                borrowed_str = ",".join(user.get_borrowed_books())
                f.write(f"{user.name}|{borrowed_str}\n")

    @staticmethod
    def load_librarians() -> list:
        librarians = []
        if not os.path.exists(DataManager.LIBRARIANS_FILE):
            return librarians
        with open(DataManager.LIBRARIANS_FILE, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    librarians.append(Librarian(line))
        return librarians

    @staticmethod
    def save_librarians(librarians: list):
        with open(DataManager.LIBRARIANS_FILE, "w", encoding="utf-8") as f:
            for lib in librarians:
                f.write(f"{lib.name}\n")


class Library:
    def __init__(self):
        self.__books = DataManager.load_books()
        self.__users = DataManager.load_users()
        self.__librarians = DataManager.load_librarians()

    def save_all(self):
        DataManager.save_books(self.__books)
        DataManager.save_users(self.__users)
        DataManager.save_librarians(self.__librarians)

    def add_book(self, title: str, author: str):
        for book in self.__books:
            if book.title.lower() == title.lower() and book.author.lower() == author.lower():
                print(f'\n  Книга "{title}" автора {author} уже существует в системе.')
                return
        new_book = Book(title, author)
        self.__books.append(new_book)
        self.save_all()
        print(f'\n  Книга "{title}" автора {author} успешно добавлена.')

    def remove_book(self, title: str):
        for book in self.__books:
            if book.title.lower() == title.lower():
                if not book.is_available():
                    print(f'\n  Книга "{title}" сейчас выдана. Сначала дождитесь возврата.')
                    return
                self.__books.remove(book)
                self.save_all()
                print(f'\n  Книга "{title}" удалена из системы.')
                return
        print(f'\n  Книга "{title}" не найдена.')

    def register_user(self, name: str):
        for user in self.__users:
            if user.name.lower() == name.lower():
                print(f'\n  Пользователь "{name}" уже зарегистрирован.')
                return
        new_user = User(name)
        self.__users.append(new_user)
        self.save_all()
        print(f'\n  Пользователь "{name}" успешно зарегистрирован.')

    def show_all_users(self):
        if not self.__users:
            print("\n  Пользователей нет.")
            return
        print("\n" + "=" * 40)
        print("  Список пользователей")
        print("=" * 40)
        for i, user in enumerate(self.__users, 1):
            borrowed = user.get_borrowed_books()
            if borrowed:
                books_str = ", ".join(borrowed)
                print(f"  {i}. {user.name} (книги: {books_str})")
            else:
                print(f"  {i}. {user.name} (книг нет)")
        print("-" * 40)

    def show_all_books(self):
        if not self.__books:
            print("\n  Книг в библиотеке нет.")
            return
        print("\n" + "=" * 55)
        print("  Список всех книг")
        print("=" * 55)
        for i, book in enumerate(self.__books, 1):
            print(f"  {i}. {book}")
        print("-" * 55)

    def show_available_books(self):
        available = [b for b in self.__books if b.is_available()]
        if not available:
            print("\n  Нет доступных книг.")
            return
        print("\n" + "=" * 55)
        print("  Доступные книги")
        print("=" * 55)
        for i, book in enumerate(available, 1):
            print(f'  {i}. "{book.title}" — {book.author}')
        print("-" * 55)

    def borrow_book(self, user_name: str, book_title: str):
        user = self.__find_user(user_name)
        if not user:
            print(f'\n  Пользователь "{user_name}" не найден.')
            return

        book = self.__find_book(book_title)
        if not book:
            print(f'\n  Книга "{book_title}" не найдена в библиотеке.')
            return

        if not book.is_available():
            print(f'\n  Книга "{book_title}" уже выдана другому пользователю.')
            return

        book.set_borrowed()
        user.borrow_book(book.title)
        self.save_all()
        print(f'\n  Книга "{book_title}" выдана пользователю {user_name}.')

    def return_book(self, user_name: str, book_title: str):
        user = self.__find_user(user_name)
        if not user:
            print(f'\n  Пользователь "{user_name}" не найден.')
            return

        if not user.has_book(book_title):
            print(f'\n  У пользователя "{user_name}" нет книги "{book_title}".')
            return

        book = self.__find_book(book_title)
        if book:
            book.set_available()

        user.return_book(book_title)
        self.save_all()
        print(f'\n  Книга "{book_title}" возвращена в библиотеку.')

    def show_user_books(self, user_name: str):
        user = self.__find_user(user_name)
        if not user:
            print(f'\n  Пользователь "{user_name}" не найден.')
            return
        borrowed = user.get_borrowed_books()
        if not borrowed:
            print(f'\n  У пользователя "{user_name}" нет взятых книг.')
            return
        print(f'\n  Книги пользователя "{user_name}":')
        for i, title in enumerate(borrowed, 1):
            print(f"  {i}. {title}")

    def __find_user(self, name: str):
        for user in self.__users:
            if user.name.lower() == name.lower():
                return user
        return None

    def __find_book(self, title: str):
        for book in self.__books:
            if book.title.lower() == title.lower():
                return book
        return None

    def find_librarian(self, name: str):
        for lib in self.__librarians:
            if lib.name.lower() == name.lower():
                return lib
        return None

    def find_user_public(self, name: str):
        return self.__find_user(name)

    def add_librarian(self, name: str):
        lib = Librarian(name)
        self.__librarians.append(lib)
        self.save_all()


def librarian_session(library: Library, librarian: Librarian):
    while True:
        librarian.show_menu()
        choice = input("Выберите действие: ").strip()

        if choice == "1":
            title = input("Введите название книги: ").strip()
            author = input("Введите автора книги: ").strip()
            if title and author:
                library.add_book(title, author)
            else:
                print("\n  Название и автор не могут быть пустыми.")

        elif choice == "2":
            library.show_all_books()
            title = input("Введите название книги для удаления: ").strip()
            if title:
                library.remove_book(title)
            else:
                print("\n  Название не может быть пустым.")

        elif choice == "3":
            name = input("Введите имя нового пользователя: ").strip()
            if name:
                library.register_user(name)
            else:
                print("\n  Имя не может быть пустым.")

        elif choice == "4":
            library.show_all_users()

        elif choice == "5":
            library.show_all_books()

        elif choice == "0":
            print("\n  Выход из меню библиотекаря.")
            break

        else:
            print("\n  Неверный ввод. Попробуйте снова.")


def user_session(library: Library, user: User):
    while True:
        user.show_menu()
        choice = input("Выберите действие: ").strip()

        if choice == "1":
            library.show_available_books()

        elif choice == "2":
            library.show_available_books()
            title = input("Введите название книги, которую хотите взять: ").strip()
            if title:
                library.borrow_book(user.name, title)
            else:
                print("\n  Название не может быть пустым.")

        elif choice == "3":
            library.show_user_books(user.name)
            title = input("Введите название книги, которую хотите вернуть: ").strip()
            if title:
                library.return_book(user.name, title)
            else:
                print("\n  Название не может быть пустым.")

        elif choice == "4":
            library.show_user_books(user.name)

        elif choice == "0":
            print("\n  Выход из меню пользователя.")
            break

        else:
            print("\n  Неверный ввод. Попробуйте снова.")


def main():
    print("=" * 55)
    print("  СИСТЕМА УПРАВЛЕНИЯ БИБЛИОТЕКОЙ")
    print("=" * 55)

    library = Library()

    while True:
        print("\n" + "=" * 40)
        print("  Выберите роль:")
        print("=" * 40)
        print("  1. Библиотекарь")
        print("  2. Пользователь")
        print("  0. Выход из программы")
        print("-" * 40)

        role_choice = input("Ваш выбор: ").strip()

        if role_choice == "1":
            name = input("Введите ваше имя (библиотекарь): ").strip()
            if not name:
                print("\n  Имя не может быть пустым.")
                continue

            librarian = library.find_librarian(name)
            if not librarian:
                print(f'\n  Библиотекарь "{name}" не найден. Регистрируем...')
                library.add_librarian(name)
                librarian = library.find_librarian(name)

            print(f"\n  Добро пожаловать, {librarian}!")
            librarian_session(library, librarian)

        elif role_choice == "2":
            name = input("Введите ваше имя (пользователь): ").strip()
            if not name:
                print("\n  Имя не может быть пустым.")
                continue

            user = library.find_user_public(name)
            if not user:
                print(f'\n  Пользователь "{name}" не зарегистрирован.')
                print("    Обратитесь к библиотекарю для регистрации.")
                continue

            print(f"\n Добро пожаловать, {user}!")
            user_session(library, user)

        elif role_choice == "0":
            library.save_all()
            print("\n  Данные сохранены. До свидания!")
            break

        else:
            print("\n  Неверный ввод. Попробуйте снова.")


if __name__ == "__main__":
    main()