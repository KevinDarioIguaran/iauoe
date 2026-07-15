#include <iostream>
#include <unordered_map>
#include <fstream>
#include <string>
#include <vector>

struct NameEntry {
    std::string hebrew;
    std::string transliteration;
    std::string replacement; // formato final: hebreo(translit)[pagano]
};

// Carga el diccionario desde un archivo TSV: pagano\thebreo\transliteracion
// Una entrada por línea. Si transliteración está vacía, se omite el paréntesis.
std::unordered_map<std::string, NameEntry> load(const std::string& path) {
    std::unordered_map<std::string, NameEntry> m;
    std::ifstream f(path);
    if (!f.is_open()) {
        std::cerr << "ERROR: No se pudo abrir el archivo de nombres: " << path << "\n";
        return m;
    }

    std::string line;
    while (std::getline(f, line)) {
        if (line.empty() || line[0] == '#') continue;

        // Formato: pagano\thebreo\transliteracion
        auto t1 = line.find('\t');
        if (t1 == std::string::npos) continue;
        auto t2 = line.find('\t', t1 + 1);
        if (t2 == std::string::npos) continue;

        std::string pagano          = line.substr(0, t1);
        std::string hebrew          = line.substr(t1 + 1, t2 - t1 - 1);
        std::string transliteration = line.substr(t2 + 1);

        if (pagano.empty() || hebrew.empty()) continue;

        // Construir reemplazo: hebreo(translit)[pagano]
        std::string replacement = hebrew;
        if (!transliteration.empty() && transliteration != "-") {
            replacement += "(" + transliteration + ")";
        }
        replacement += "[" + pagano + "]";

        m[pagano] = NameEntry{hebrew, transliteration, replacement};
    }

    std::cerr << "INFO: " << m.size() << " nombres cargados.\n";
    return m;
}

int main(int argc, char** argv) {
    if (argc < 2) {
        std::cerr << "Uso: correct_names_engine <archivo_nombres.tsv>\n";
        return 1;
    }

    auto dict = load(argv[1]);
    if (dict.empty()) {
        std::cerr << "ERROR: Diccionario vacío. Abortando.\n";
        return 1;
    }

    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    std::string line;
    long total = 0, changed = 0;

    while (std::getline(std::cin, line)) {
        if (line.empty()) break;

        auto tab = line.find('\t');
        if (tab == std::string::npos) continue;

        std::string key  = line.substr(0, tab);
        std::string text = line.substr(tab + 1);
        total++;

        std::string out = text;
        for (auto& kv : dict) {
            const std::string& buscar      = kv.first;
            const std::string& reemplazar  = kv.second.replacement;
            size_t pos = 0;
            while ((pos = out.find(buscar, pos)) != std::string::npos) {
                out.replace(pos, buscar.size(), reemplazar);
                pos += reemplazar.size();
            }
        }

        if (out != text) {
            std::cout << key << "\t" << out << "\n";
            changed++;
        }
    }

    std::cerr << "STATS total=" << total << " changed=" << changed << "\n";
    return 0;
}