#include <iostream>
#include <fstream>
#include <string>
#include <sstream>
#include <unordered_map>
#include <unordered_set>
#include <algorithm>
#include <cctype>

std::string cleanWord(const std::string& raw) {
    std::string out;
    for (char c : raw) {
        if (std::isalnum(static_cast<unsigned char>(c))) {
            out += static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
        }
    }
    return out;
}

int main(int argc, char* argv[]) {
    if (argc < 2) return 1;
    std::ifstream file(argv[1]);
    if (!file.is_open()) return 1;

    std::unordered_map<std::string, int> lineFreq;
    std::unordered_map<std::string, int> wordFreq;
    std::unordered_set<std::string> stopWords = {"this", "that", "with", "from", "have", "very", "good", "product", "item"};

    std::string line;
    int total = 0, duplicates = 0;

    while (std::getline(file, line)) {
        size_t first = line.find_first_not_of(" \t\r\n");
        if (first == std::string::npos) continue;
        size_t last = line.find_last_not_of(" \t\r\n");
        line = line.substr(first, (last - first + 1));

        total++;
        if (++lineFreq[line] > 1) duplicates++;

        std::stringstream ss(line);
        std::string token;
        while (ss >> token) {
            std::string w = cleanWord(token);
            if (w.length() > 3 && stopWords.find(w) == stopWords.end()) {
                wordFreq[w]++;
            }
        }
    }

    std::string topWord = "none";
    int maxCount = 0;
    for (const auto& pair : wordFreq) {
        if (pair.second > maxCount) {
            maxCount = pair.second;
            topWord = pair.first;
        }
    }

    int dupRate = (total > 0) ? (duplicates * 100) / total : 0;
    std::cout << "TOTAL_REVIEWS=" << total << "\n";
    std::cout << "DUPLICATE_RATE=" << dupRate << "%\n";
    std::cout << "TOP_SPAM_WORD=" << topWord << " (" << maxCount << "x)\n";
    return 0;
}
