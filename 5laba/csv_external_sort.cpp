#include <iostream>
#include <fstream>
#include <vector>
#include <string>
#include <algorithm>
#include <queue>
#include <cstdio>
#include <chrono>

#ifdef _WIN32
#include <windows.h>
#endif

using namespace std;

const size_t CHUNK_SIZE = 100000;

struct Row {
    string key;
    string line;
};

struct HeapNode {
    string key;
    string line;
    int fileIndex;

    bool operator>(const HeapNode& other) const {
        return key > other.key;
    }
};

string extractKey(const string& line, int index) {
    size_t start = 0;
    int current = 0;

    while (true) {
        size_t end = line.find(',', start);

        if (current == index) {
            if (end == string::npos) {
                return line.substr(start);
            }

            return line.substr(start, end - start);
        }

        if (end == string::npos) {
            return "";
        }

        start = end + 1;
        current++;
    }
}

string normalizeNumber(const string& value, int index) {
    if (index == 2 || index == 3) {
        int number = stoi(value);
        string text = to_string(number);

        while (text.size() < 12) {
            text = "0" + text;
        }

        return text;
    }

    return value;
}

bool compareRows(const Row& a, const Row& b, int index) {
    if (index == 2 || index == 3) {
        return stoi(a.key) < stoi(b.key);
    }

    return a.key < b.key;
}

vector<string> splitFile(
    const string& inputFile,
    int keyIndex,
    string& header
) {
    ifstream file(inputFile, ios::binary);
    vector<string> tempFiles;

    getline(file, header);

    if (header.size() >= 3 &&
        (unsigned char)header[0] == 0xEF &&
        (unsigned char)header[1] == 0xBB &&
        (unsigned char)header[2] == 0xBF) {
        header = header.substr(3);
    }

    vector<Row> chunk;
    chunk.reserve(CHUNK_SIZE);
    string line;
    int fileNumber = 0;

    while (getline(file, line)) {
        chunk.push_back({
            normalizeNumber(extractKey(line, keyIndex), keyIndex),
            line
        });

        if (chunk.size() >= CHUNK_SIZE) {
            sort(
                chunk.begin(),
                chunk.end(),
                [&](const Row& a, const Row& b) {
                    return compareRows(a, b, keyIndex);
                }
            );

            string tempName =
                "temp_" + to_string(fileNumber++) + ".tmp";

            ofstream temp(tempName, ios::binary);

            for (const Row& row : chunk) {
                temp << row.line << '\n';
            }

            temp.close();
            tempFiles.push_back(tempName);
            chunk.clear();
        }
    }

    if (!chunk.empty()) {
        sort(
            chunk.begin(),
            chunk.end(),
            [&](const Row& a, const Row& b) {
                return compareRows(a, b, keyIndex);
            }
        );

        string tempName =
            "temp_" + to_string(fileNumber++) + ".tmp";

        ofstream temp(tempName, ios::binary);

        for (const Row& row : chunk) {
            temp << row.line << '\n';
        }

        temp.close();
        tempFiles.push_back(tempName);
    }

    file.close();
    return tempFiles;
}

void mergeFiles(
    const vector<string>& tempFiles,
    const string& outputFile,
    const string& header,
    int keyIndex
) {
    vector<ifstream*> files;

    for (const string& name : tempFiles) {
        files.push_back(new ifstream(name, ios::binary));
    }

    priority_queue<
        HeapNode,
        vector<HeapNode>,
        greater<HeapNode>
    > heap;

    for (int i = 0; i < files.size(); i++) {
        string line;

        if (getline(*files[i], line)) {
            heap.push({
                normalizeNumber(extractKey(line, keyIndex), keyIndex),
                line,
                i
            });
        }
    }

    ofstream output(outputFile, ios::binary);
    output << header << '\n';

    while (!heap.empty()) {
        HeapNode current = heap.top();
        heap.pop();

        output << current.line << '\n';

        string nextLine;

        if (getline(*files[current.fileIndex], nextLine)) {
            heap.push({
                normalizeNumber(extractKey(nextLine, keyIndex), keyIndex),
                nextLine,
                current.fileIndex
            });
        }
    }

    output.close();

    for (int i = 0; i < files.size(); i++) {
        files[i]->close();
        delete files[i];
        remove(tempFiles[i].c_str());
    }
}

bool checkSort(
    const string& fileName,
    int keyIndex
) {
    ifstream file(fileName, ios::binary);
    string header;
    getline(file, header);

    string prev;
    string current;

    if (!getline(file, prev)) {
        return true;
    }

    string prevKey =
        normalizeNumber(extractKey(prev, keyIndex), keyIndex);

    while (getline(file, current)) {
        string currentKey =
            normalizeNumber(extractKey(current, keyIndex), keyIndex);

        if (currentKey < prevKey) {
            return false;
        }

        prevKey = currentKey;
    }

    return true;
}

extern "C" {

__declspec(dllexport)
int sortCSV(
    const char* inputFile,
    const char* outputFile,
    int keyIndex
) {
    #ifdef _WIN32
    SetConsoleOutputCP(CP_UTF8);
    SetConsoleCP(CP_UTF8);
    #endif

    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    string header;

    auto startSplit =
        chrono::high_resolution_clock::now();

    vector<string> tempFiles =
        splitFile(inputFile, keyIndex, header);

    auto endSplit =
        chrono::high_resolution_clock::now();

    auto startMerge =
        chrono::high_resolution_clock::now();

    mergeFiles(tempFiles, outputFile, header, keyIndex);

    auto endMerge =
        chrono::high_resolution_clock::now();

    auto splitTime =
        chrono::duration_cast<chrono::milliseconds>(
            endSplit - startSplit
        );

    auto mergeTime =
        chrono::duration_cast<chrono::milliseconds>(
            endMerge - startMerge
        );

    cout << "\nРазбиение: "
         << splitTime.count() / 1000.0
         << " сек\n";

    cout << "Слияние: "
         << mergeTime.count() / 1000.0
         << " сек\n";

    if (checkSort(outputFile, keyIndex)) {
        cout << "\nСортировка выполнена успешно.\n";
        return 0;
    }

    cout << "\nОшибка сортировки.\n";
    return 1;
}

}
