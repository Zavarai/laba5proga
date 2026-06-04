#include <iostream>
#include <fstream>
#include <vector>
#include <string>
#include <cstdlib>
#include <ctime>

#ifdef _WIN32
#include <windows.h>
#endif

const int YEAR_MIN = 1980;
const int YEAR_MAX = 2025;
const int RATING_MIN = 1;
const int RATING_MAX = 10;
const size_t BUFFER_SIZE = 10000;

extern "C" __declspec(dllexport)
void generate_csv(
    const char* filename,
    unsigned long long target_size_mb
) {
    #ifdef _WIN32
    SetConsoleOutputCP(CP_UTF8);
    SetConsoleCP(CP_UTF8);
    #endif

    const unsigned long long target_size_bytes =
        target_size_mb * 1024ULL * 1024ULL;

    std::srand(static_cast<unsigned int>(std::time(nullptr)));

    std::vector<std::string> TITLES = {
        "Тихий_город", "Звездный_берег", "Ночной_экспресс", "Белый_ветер",
        "Последний_сеанс", "Огни_столицы", "Красная_линия", "Тайна_острова",
        "Дальняя_дорога", "Лунный_парк", "Старый_маяк", "Черный_театр",
        "Небесный_рейс", "Зимний_дождь", "Седьмой_кадр", "Песок_времени",
        "Золотой_билет", "Шумный_бульвар", "Тонкая_грань", "Эхо_моря"
    };

    std::vector<std::string> GENRES = {
        "Драма", "Комедия", "Фантастика", "Триллер", "Боевик",
        "Мелодрама", "Детектив", "Приключения", "Ужасы", "Анимация"
    };

    std::vector<std::string> DIRECTORS = {
        "Иван_Петров", "Мария_Соколова", "Алексей_Морозов", "Ольга_Романова",
        "Дмитрий_Крылов", "Елена_Лебедева", "Антон_Васильев", "Наталья_Орлова",
        "Сергей_Ильин", "Татьяна_Кузнецова"
    };

    std::vector<std::string> COUNTRIES = {
        "Россия", "Франция", "Италия", "Германия", "Испания",
        "Канада", "Япония", "Корея", "США", "Бразилия"
    };

    std::ofstream outfile(filename, std::ios::out | std::ios::binary);

    if (!outfile.is_open()) {
        std::cerr << "Ошибка: не удалось открыть файл.\n";
        return;
    }

    const unsigned char utf8_bom[] = {0xEF, 0xBB, 0xBF};
    outfile.write(reinterpret_cast<const char*>(utf8_bom), sizeof(utf8_bom));

    std::string header =
        "Название,Жанр,Год,Рейтинг,Режиссер,Страна\n";

    outfile.write(header.c_str(), header.size());

    unsigned long long current_size =
        sizeof(utf8_bom) + header.size();

    std::vector<std::string> buffer;
    buffer.reserve(BUFFER_SIZE);

    std::cout << "Генерация файла...\n";

    while (current_size < target_size_bytes) {
        for (size_t i = 0; i < BUFFER_SIZE; ++i) {
            std::string title =
                TITLES[std::rand() % TITLES.size()];

            std::string genre =
                GENRES[std::rand() % GENRES.size()];

            int year =
                YEAR_MIN +
                std::rand() % (YEAR_MAX - YEAR_MIN + 1);

            int rating =
                RATING_MIN +
                std::rand() % (RATING_MAX - RATING_MIN + 1);

            std::string director =
                DIRECTORS[std::rand() % DIRECTORS.size()];

            std::string country =
                COUNTRIES[std::rand() % COUNTRIES.size()];

            std::string line =
                title + "," +
                genre + "," +
                std::to_string(year) + "," +
                std::to_string(rating) + "," +
                director + "," +
                country + "\n";

            buffer.push_back(line);
            current_size += line.size();

            if (current_size >= target_size_bytes) {
                break;
            }
        }

        double progress =
            static_cast<double>(current_size) /
            target_size_bytes * 100.0;

        std::cout
            << "\rПрогресс: "
            << static_cast<int>(progress)
            << "% (" << (current_size / (1024 * 1024))
            << " МБ)"
            << std::flush;

        for (const std::string& line : buffer) {
            outfile.write(line.c_str(), line.size());
        }

        buffer.clear();
    }

    outfile.close();
    std::cout << "\nГенерация завершена.\n";
}

int main() {
    generate_csv("films.csv", 1024);
    return 0;
}
