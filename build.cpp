#include <iostream>
#include <fstream>
#include <string>
//#include <curl/curl.h>
//#include <json/json.h>
//#include <filesystem>
#include <iostream>

#include <vector>
#include <map>
#include <sstream>
#include <stdexcept>
#include <cctype>

#include <cstring>

#include <string>
#include <cstdlib>

#ifdef _WIN32
    #include <windows.h>
    #include <fileapi.h>
    #include <direct.h>
    #define mkdir(path, mode) _mkdir(path)
#else
    #include <sys/stat.h>
    #include <sys/types.h>
    #include <unistd.h>
#endif


#ifdef _WIN32
    #include <windows.h>
#elif defined(__APPLE__)
    #include <mach-o/dyld.h>
    #include <limits.h>
#else
    #include <unistd.h>
    #include <limits.h>
#endif

#include <cstring>

#include <iostream>
#include <fstream>
#include <string>

//#include "http_downloader.h"
//c++ -o build build.cpp -g -I/opt/homebrew/Cellar/jsoncpp/1.9.6/include -L/opt/homebrew/lib -lcurl -ljsoncpp -std=c++17
//g++ -o build build.cpp -lcurl -std=c++17
//c++ -o build build.cpp -lcurl -std=c++17
//c++ -std=c++17 -arch x86_64 -arch arm64 -o build build.cpp http_downloader.mm -framework Foundation -framework Cocoa -mmacosx-version-min=10.10
//lldb ./build
//bt
//exit

//g++ -o build build.cpp -I/opt/homebrew/Cellar/jsoncpp/1.9.6/include -L/opt/homebrew/lib -lcurl -ljsoncpp -std=c++17


bool fileExists(const std::string& filename) {
    std::ifstream file(filename);
    return file.good();
}

// 更严谨的版本
bool fileExistsRobust(const std::string& filename) {
    std::ifstream file(filename);
    if (file.is_open()) {
        file.close();
        return true;
    }
    return false;
}

std::string getExecutableDirectory() {
    std::string path;

#if defined(_WIN32)
    // Windows
    char exePath[MAX_PATH];
    DWORD length = GetModuleFileNameA(nullptr, exePath, MAX_PATH);
    if (length > 0 && length < MAX_PATH) {
        char* lastSlash = strrchr(exePath, '\\');
        if (lastSlash) {
            *lastSlash = '\0';
        }
        path = exePath;
    }

#elif defined(__APPLE__)
    // macOS
    uint32_t size = 0;
    _NSGetExecutablePath(nullptr, &size);

    std::vector<char> buffer(size);
    if (_NSGetExecutablePath(buffer.data(), &size) == 0) {
        char realPath[PATH_MAX];
        if (realpath(buffer.data(), realPath) != nullptr) {
            std::string fullPath(realPath);
            size_t lastSlash = fullPath.find_last_of('/');
            if (lastSlash != std::string::npos) {
                path = fullPath.substr(0, lastSlash);
            }
        }
    }

#else
    // Linux 和其他 Unix 系统
    char exePath[PATH_MAX];
    ssize_t len = readlink("/proc/self/exe", exePath, sizeof(exePath) - 1);
    if (len != -1) {
        exePath[len] = '\0';
        char* lastSlash = strrchr(exePath, '/');
        if (lastSlash) {
            *lastSlash = '\0';
        }
        path = exePath;
    }
#endif

    return path;
}


std::string exeDir = getExecutableDirectory();


// JsonValue 类（完整实现）
class JsonValue {
public:
    enum Type { NULL_TYPE, BOOL, NUMBER, STRING, ARRAY, OBJECT };

    JsonValue() : type(NULL_TYPE) {}
    JsonValue(bool b) : type(BOOL), bool_value(b) {}
    JsonValue(double n) : type(NUMBER), number_value(n) {}
    JsonValue(const std::string& s) : type(STRING), string_value(s) {}
    JsonValue(const std::vector<JsonValue>& a) : type(ARRAY), array_value(a) {}
    JsonValue(const std::map<std::string, JsonValue>& o) : type(OBJECT), object_value(o) {}

    Type getType() const { return type; }

    bool asBool() const {
        if (type != BOOL) throw std::runtime_error("Not a boolean");
        return bool_value;
    }

    double asNumber() const {
        if (type != NUMBER) throw std::runtime_error("Not a number");
        return number_value;
    }

    std::string asString() const {
        if (type != STRING) throw std::runtime_error("Not a string");
        return string_value;
    }

    std::vector<JsonValue> asArray() const {
        if (type != ARRAY) throw std::runtime_error("Not an array");
        return array_value;
    }

    std::map<std::string, JsonValue> asObject() const {
        if (type != OBJECT) throw std::runtime_error("Not an object");
        return object_value;
    }

    bool hasKey(const std::string& key) const {
        return type == OBJECT && object_value.find(key) != object_value.end();
    }

    const JsonValue& operator[](const std::string& key) const {
        if (type != OBJECT) throw std::runtime_error("Not an object");
        auto it = object_value.find(key);
        if (it == object_value.end()) throw std::runtime_error("Key not found: " + key);
        return it->second;
    }

    JsonValue& operator[](const std::string& key) {
        if (type != OBJECT) throw std::runtime_error("Not an object");
        return object_value[key];
    }

    const JsonValue& operator[](size_t index) const {
        if (type != ARRAY) throw std::runtime_error("Not an array");
        if (index >= array_value.size()) throw std::runtime_error("Array index out of bounds");
        return array_value[index];
    }

private:
    Type type;
    bool bool_value;
    double number_value;
    std::string string_value;
    std::vector<JsonValue> array_value;
    std::map<std::string, JsonValue> object_value;
};

// JsonParser 类（完整实现）
class JsonParser {
public:
    JsonParser(const std::string& json) : json_str(json), pos(0) {}

    JsonValue parse() {
        skipWhitespace();
        return parseValue();
    }

private:
    std::string json_str;
    size_t pos;

    void skipWhitespace() {
        while (pos < json_str.size() && std::isspace(json_str[pos])) {
            pos++;
        }
    }

    char getCurrentChar() {
        if (pos >= json_str.size()) {
            throw std::runtime_error("Unexpected end of JSON");
        }
        return json_str[pos];
    }

    char getAndNext() {
        char c = getCurrentChar();
        pos++;
        return c;
    }

    JsonValue parseValue() {
        skipWhitespace();
        char c = getCurrentChar();

        if (c == '{') return parseObject();
        else if (c == '[') return parseArray();
        else if (c == '"') return parseString();
        else if (c == 't' || c == 'f') return parseBoolean();
        else if (c == 'n') return parseNull();
        else if (c == '-' || std::isdigit(c)) return parseNumber();
        else throw std::runtime_error("Unexpected character: " + std::string(1, c));
    }

    JsonValue parseObject() {
        std::map<std::string, JsonValue> obj;
        getAndNext(); // Skip '{'

        skipWhitespace();
        if (getCurrentChar() == '}') {
            getAndNext();
            return JsonValue(obj);
        }

        while (true) {
            skipWhitespace();
            std::string key = parseString().asString();

            skipWhitespace();
            if (getAndNext() != ':') {
                throw std::runtime_error("Expected ':' after key");
            }

            JsonValue value = parseValue();
            obj[key] = value;

            skipWhitespace();
            char c = getAndNext();
            if (c == '}') break;
            if (c != ',') throw std::runtime_error("Expected ',' or '}' in object");
        }

        return JsonValue(obj);
    }

    JsonValue parseArray() {
        std::vector<JsonValue> arr;
        getAndNext(); // Skip '['

        skipWhitespace();
        if (getCurrentChar() == ']') {
            getAndNext();
            return JsonValue(arr);
        }

        while (true) {
            arr.push_back(parseValue());

            skipWhitespace();
            char c = getAndNext();
            if (c == ']') break;
            if (c != ',') throw std::runtime_error("Expected ',' or ']' in array");
        }

        return JsonValue(arr);
    }

    JsonValue parseString() {
        std::string str;
        getAndNext(); // Skip opening '"'

        while (pos < json_str.size() && json_str[pos] != '"') {
            if (json_str[pos] == '\\') {
                pos++;
                if (pos >= json_str.size()) throw std::runtime_error("Unterminated string escape");

                switch (json_str[pos]) {
                    case '"': str += '"'; break;
                    case '\\': str += '\\'; break;
                    case '/': str += '/'; break;
                    case 'b': str += '\b'; break;
                    case 'f': str += '\f'; break;
                    case 'n': str += '\n'; break;
                    case 'r': str += '\r'; break;
                    case 't': str += '\t'; break;
                    default: throw std::runtime_error("Invalid escape sequence");
                }
            } else {
                str += json_str[pos];
            }
            pos++;
        }

        if (getCurrentChar() != '"') {
            throw std::runtime_error("Unterminated string");
        }
        getAndNext(); // Skip closing '"'

        return JsonValue(str);
    }

    JsonValue parseNumber() {
        std::string num_str;

        if (getCurrentChar() == '-') {
            num_str += getAndNext();
        }

        while (pos < json_str.size() && std::isdigit(getCurrentChar())) {
            num_str += getAndNext();
        }

        if (getCurrentChar() == '.') {
            num_str += getAndNext();
            while (pos < json_str.size() && std::isdigit(getCurrentChar())) {
                num_str += getAndNext();
            }
        }

        if (getCurrentChar() == 'e' || getCurrentChar() == 'E') {
            num_str += getAndNext();
            if (getCurrentChar() == '+' || getCurrentChar() == '-') {
                num_str += getAndNext();
            }
            while (pos < json_str.size() && std::isdigit(getCurrentChar())) {
                num_str += getAndNext();
            }
        }

        try {
            return JsonValue(std::stod(num_str));
        } catch (const std::exception&) {
            throw std::runtime_error("Invalid number format");
        }
    }

    JsonValue parseBoolean() {
        if (json_str.substr(pos, 4) == "true") {
            pos += 4;
            return JsonValue(true);
        } else if (json_str.substr(pos, 5) == "false") {
            pos += 5;
            return JsonValue(false);
        }
        throw std::runtime_error("Invalid boolean value");
    }

    JsonValue parseNull() {
        if (json_str.substr(pos, 4) == "null") {
            pos += 4;
            return JsonValue();
        }
        throw std::runtime_error("Invalid null value");
    }
};


bool getDownloadInfoFromJson(const std::string& jsonData, std::string& downloadUrl, std::string& digest, std::string& banben) {
    try {
        JsonParser parser(jsonData);
        JsonValue root = parser.parse();

        // 确保 "assets" 字段存在并且是数组类型
        if (root.getType() == JsonValue::OBJECT && root.hasKey("assets")) {
            const JsonValue& assetsValue = root["assets"];

            if (assetsValue.getType() == JsonValue::ARRAY) {
                std::vector<JsonValue> assets = assetsValue.asArray();

                // 遍历 assets 数组，查找包含 .tar.gz 的文件
                for (const auto& asset : assets) {
                    if (asset.getType() == JsonValue::OBJECT &&
                        asset.hasKey("name") &&
                        asset.hasKey("browser_download_url")) {

                        std::string name = asset["name"].asString();

                        // 调试信息
                        std::cout << "Checking asset: " << name << std::endl;

                        // 判断文件名是否包含 ".tar.gz" 或其他你需要的模式
                        if (name.find(".tar.gz") != std::string::npos) {
                            std::cout << "Found .tar.gz file: " << name << std::endl;

                            std::string downloadUrlCandidate = asset["browser_download_url"].asString();

                            // 检查是否存在 digest 字段
                            std::string assetDigest;
                            std::string banBenhao;
                            if (asset.hasKey("digest")) {
                                assetDigest = asset["digest"].asString();
                            } else {
                                std::cout << "Warning: No digest field found for asset: " << name << std::endl;
                            }
                            if (asset.hasKey("created_at")) {
                                banBenhao = asset["created_at"].asString();
                            } else {
                                std::cout << "Warning: No banBen field found for asset: " << name << std::endl;
                            }

                            // 确保有有效的下载链接
                            if (!downloadUrlCandidate.empty()) {
                                downloadUrl = downloadUrlCandidate;
                                digest = assetDigest;
                                banben = banBenhao;
                                std::cout << "Successfully found download info:" << std::endl;
                                std::cout << "  URL: " << downloadUrl << std::endl;
                                std::cout << "  Digest: " << digest << std::endl;
                                std::cout << "  Banbenhao: " << banben << std::endl;
                                return true;
                            } else {
                                std::cerr << "Asset has empty download URL: " << name << std::endl;
                            }
                        }
                    }
                }

                std::cerr << "No .tar.gz asset found in assets array." << std::endl;
                return false;
            } else {
                std::cerr << "'assets' field is not an array." << std::endl;
                return false;
            }
        } else {
            std::cerr << "No 'assets' field found in JSON." << std::endl;
            return false;
        }

    } catch (const std::exception& e) {
        std::cerr << "Failed to parse JSON response: " << e.what() << std::endl;
        return false;
    }
}



bool loadJsonFromFile(const std::string& filePath, std::string& jsonData) {
    std::ifstream file(filePath);
    if (!file.is_open()) {
        std::cerr << "Failed to open JSON file: " << filePath << std::endl;
        return false;
    }

    // 读取文件内容
    jsonData.assign((std::istreambuf_iterator<char>(file)),
                     std::istreambuf_iterator<char>());
    return true;
}

// 读取已保存的digest值
bool readSavedDigest(std::string& savedDigest) {
    std::ifstream digestFile(exeDir + "/saved_digest.txt");
    if (digestFile.is_open()) {
        std::getline(digestFile, savedDigest);
        digestFile.close();
        return true;
    }
    return false;
}

// 保存新的digest值
void saveDigest(const std::string& digest) {
    std::ofstream digestFile(exeDir + "/saved_digest.txt");
    if (digestFile.is_open()) {
        digestFile << digest;
        digestFile.close();
    }
}
// 保存新的digest值
void saveV(const std::string& digest) {
    std::ofstream digestFile(exeDir + "/saved_ver.txt");
    if (digestFile.is_open()) {
        digestFile << digest;
        digestFile.close();
    }
}
//// 下载文件
//bool downloadFile(const std::string& fileUrl, const std::string& outputFile) {
//    CURL* curl;
//    CURLcode res;
//    FILE* file;
//
//    curl_global_init(CURL_GLOBAL_DEFAULT);
//    curl = curl_easy_init();
//
//    if (!curl) {
//        std::cerr << "Failed to initialize curl." << std::endl;
//        curl_global_cleanup();
//        return false;
//    }
//
//    file = fopen(outputFile.c_str(), "wb");
//    if (!file) {
//        std::cerr << "Failed to open file for writing: " << outputFile << std::endl;
//        curl_easy_cleanup(curl);
//        curl_global_cleanup();
//        return false;
//    }
//
//    struct curl_slist* headers = NULL;
//    headers = curl_slist_append(headers, "Accept: application/octet-stream");
//    headers = curl_slist_append(headers, "User-Agent: yt-dlp-client/1.0");
//
//    curl_easy_setopt(curl, CURLOPT_URL, fileUrl.c_str());
//    curl_easy_setopt(curl, CURLOPT_FOLLOWLOCATION, 1L);  // 启用跟随重定向
//    curl_easy_setopt(curl, CURLOPT_HTTPHEADER, headers);  // 设置请求头部
//    curl_easy_setopt(curl, CURLOPT_WRITEFUNCTION, nullptr);  // 使用默认写入方式
//    curl_easy_setopt(curl, CURLOPT_WRITEDATA, file);  // 将下载内容写入文件
//
//    // 禁用 SSL 验证（根据需要）
//    curl_easy_setopt(curl, CURLOPT_SSL_VERIFYPEER, 0L);
//    curl_easy_setopt(curl, CURLOPT_SSL_VERIFYHOST, 0L);
//
//    res = curl_easy_perform(curl);
//    if (res != CURLE_OK) {
//        std::cerr << "curl_easy_perform() failed: " << curl_easy_strerror(res) << std::endl;
//        fclose(file);  // 关闭文件
//        curl_easy_cleanup(curl);
//        curl_slist_free_all(headers);
//        curl_global_cleanup();
//        return false;
//    }
//
//    fclose(file);  // 关闭文件
//    curl_easy_cleanup(curl);
//    curl_slist_free_all(headers);  // 清理请求头部
//    curl_global_cleanup();
//    return true;
//}

// 辅助函数：检查命令是否存在
bool hasCommand(const std::string& command) {
#ifdef _WIN32
    std::string testCommand = "where " + command + " >nul 2>&1";
#else
    std::string testCommand = "command -v " + command + " >/dev/null 2>&1";
#endif
    return system(testCommand.c_str()) == 0;
}

// 辅助函数：创建目录（跨平台）
bool createDirectory(const std::string& path) {
#ifdef _WIN32
    return _mkdir(path.c_str()) == 0;
#else
    return mkdir(path.c_str(), 0755) == 0;
#endif
}
// 解压 tar.gz 文件
bool extractTarGzFilebak(const std::string& tarGzFile, const std::string& outputDir) {
    std::string command = "tar -xzf " + tarGzFile + " -C " + outputDir;
    int result = system(command.c_str());
    return (result == 0);
}
// 跨平台解压 tar.gz 文件
bool extractTarGzFile(const std::string& tarGzFile, const std::string& outputDir) {
    // 确保输出目录存在
    createDirectory(outputDir);

    std::string command;

#ifdef _WIN32
    // Windows: 使用 PowerShell 或第三方工具
    if (hasCommand("tar")) {
        // 如果有 GNU tar (比如 Git Bash 或 WSL)
        command = "tar -xzf \"" + tarGzFile + "\" -C \"" + outputDir + "\"";
    } else if (hasCommand("7z")) {
        // 使用 7-Zip
        command = "7z x \"" + tarGzFile + "\" -o\"" + outputDir + "\" -y";
    } else if (hasCommand("powershell")) {
        // 使用 PowerShell (Windows 10+)
        command = "powershell -command \"Expand-Archive -Path '" + tarGzFile + "' -DestinationPath '" + outputDir + "' -Force\"";
    } else {
        std::cerr << "No suitable extraction tool found on Windows. Please install 7-Zip or enable WSL." << std::endl;
        return false;
    }
#else
    // Linux/macOS: 使用 tar
    command = "tar -xzf \"" + tarGzFile + "\" -C \"" + outputDir + "\"";
#endif

    int result = system(command.c_str());
    return (result == 0);
}



// 执行 test.sh 脚本
bool executeScript(const std::string& scriptPath) {
    std::string command = "bash " + scriptPath;
    int result = system(command.c_str());
    //return (result == 0);
    return true;
}

// 拷贝 test.sh 脚本到解压后的目录
// 使用系统命令拷贝文件（跨平台处理）
bool copyTestScript(const std::string& sourcePath, const std::string& destPath) {
    std::string command;
    #ifdef _WIN32
        command = "copy " + sourcePath + " " + destPath + "\\make.sh";
    #else
        command = "cp " + sourcePath + " " + destPath + "/make.sh";
    #endif

    int result = system(command.c_str());
    if (result == 0) {
        std::cout << "make.sh copied successfully to " << destPath << std::endl;
        return true;
    }
    return false;
}

bool copyTestScript2(const std::string& sourcePath, const std::string& destPath) {
    std::string command;
    #ifdef _WIN32
        command = "copy " + sourcePath + " " + destPath + "\\c.py";
    #else
        command = "cp " + sourcePath + " " + destPath + "/c.py";
    #endif

    int result = system(command.c_str());
    if (result == 0) {
        std::cout << "c.py copied successfully to " << destPath << std::endl;
        return true;
    }
    return false;
}

bool updateVersionSimple(const std::string& filename,
                        const std::string& newMainVersion,
                        const std::string& newYtDlpVersion) {
    std::ifstream inputFile(filename);
    if (!inputFile) {
        std::cerr << "无法打开文件: " << filename << std::endl;
        return false;
    }

    std::string tempFilename = filename + ".tmp";
    std::ofstream outputFile(tempFilename);
    if (!outputFile) {
        std::cerr << "无法创建临时文件" << std::endl;
        inputFile.close();
        return false;
    }

    std::string line;
    bool found = false;
    bool updated = false;

    while (std::getline(inputFile, line)) {
        // 查找目标行
        size_t pos1 = line.find("wxStaticText* versionTexte");
        size_t pos2 = line.find("主程序版本号");

        if (pos1 != std::string::npos && pos2 != std::string::npos) {
            found = true;

            // 查找主程序版本号位置
            size_t mainVersionStart = line.find("主程序版本号:v:") + std::string("主程序版本号:v:").length();
            size_t mainVersionEnd = line.find("[", mainVersionStart);

            // 查找yt-dlp版本号位置
            size_t ytDlpStart = line.find("[yt-dlp:") + std::string("[yt-dlp:").length();
            size_t ytDlpEnd = line.find("]", ytDlpStart);

            if (mainVersionStart != std::string::npos && mainVersionEnd != std::string::npos &&
                ytDlpStart != std::string::npos && ytDlpEnd != std::string::npos) {

                // 构建新行
                std::string newLine = line.substr(0, mainVersionStart) +
                                    newMainVersion +
                                    line.substr(mainVersionEnd, ytDlpStart - mainVersionEnd - std::string("[yt-dlp:").length()) +
                                    "[yt-dlp:" + newYtDlpVersion +
                                    line.substr(ytDlpEnd);

                if (newLine != line) {
                    line = newLine;
                    updated = true;
                    std::cout << "找到并更新了版本号行" << std::endl;
                }
            }
        }
        outputFile << line << "\n";
    }

    inputFile.close();
    outputFile.close();

    // 后续处理同方法二
    if (!found) {
        std::cout << "未找到包含版本号的目标行" << std::endl;
        std::remove(tempFilename.c_str());
        return false;
    }

    if (updated) {
        if (std::remove(filename.c_str()) != 0) {
            std::cerr << "删除原文件失败" << std::endl;
            return false;
        }
        if (std::rename(tempFilename.c_str(), filename.c_str()) != 0) {
            std::cerr << "重命名临时文件失败" << std::endl;
            return false;
        }
        std::cout << "版本号更新成功!" << std::endl;
        return true;
    } else {
        std::remove(tempFilename.c_str());
        std::cout << "版本号未改变" << std::endl;
        return false;
    }
}

#include <cstdio>
#include <memory>
#include <stdexcept>
#include <array>

std::string execCommandstr(const char* cmd) {
    std::array<char, 128> buffer;
    std::string result;
    std::unique_ptr<FILE, decltype(&pclose)> pipe(popen(cmd, "r"), pclose);
    if (!pipe) {
        throw std::runtime_error("popen() failed!");
    }
    while (fgets(buffer.data(), buffer.size(), pipe.get()) != nullptr) {
        result += buffer.data();
    }
    return result;
}
int main(int argc, char* argv[]) {
//int main(int argc, char* argv[]) {
    // 1. 获取最新的 GitHub 发布的 JSON 数据
    std::cout << "exeDir:::::::::::::: " << exeDir << std::endl;
    int arg,aig;
    //std::string argdir;
    if (argc > 1) {
        try {
            arg = std::stoi(argv[1]);  // 将 argv[1] 转换为整数
            //argdir = std::stoi(argv[2]);
        } catch (const std::invalid_argument& e) {
            std::cout << "Invalid argument: " << argv[1] << " is not a number." << std::endl;
        }
    }else{
    	arg = 0;
    	//argdir = 0;
    }
    if (argc > 2) {
        try {
            aig = std::stoi(argv[2]);  // 将 argv[1] 转换为整数
            //argdir = std::stoi(argv[2]);
        } catch (const std::invalid_argument& e) {
            std::cout << "Invalid argument: " << argv[2] << " is not a number." << std::endl;
        }
    }else{
    	aig = 0;
    	//argdir = 0;
    }
    ////std::string jsonData = getLatestReleaseJson();
    //HTTPDownloader::DownloadConfig jsonConfig;
    //jsonConfig.maxRetries = 2;
    //jsonConfig.timeoutSeconds = 30;
    //jsonConfig.verifySSL = false;  // 启用SSL验证
    //jsonConfig.headers = {
    //    {"User-Agent", "yt-dlp-client/1.0"}
    //};
    //
    //std::string jsonData = HTTPDownloader::downloadString(
    //    "https://api.github.com/repos/yt-dlp/yt-dlp-nightly-builds/releases/latest",
    //    jsonConfig
    //);
    std::string commandgetstr = "curl -s https://api.github.com/repos/yt-dlp/yt-dlp-nightly-builds/releases/latest";
    std::string jsonData = execCommandstr(commandgetstr.c_str());
    if (jsonData.empty()) {
        std::cerr << "Failed to retrieve the latest release data." << std::endl;
        return 1;
    }else{
        std::string outputFilejson = exeDir + "/latest_release.json";
        // 保存到文件
        std::ofstream outputFilejson1(outputFilejson.c_str(), std::ios::binary);
        if (outputFilejson1.is_open()) {
            outputFilejson1 << jsonData;
            outputFilejson1.close();
            std::cout << "Successfully downloaded release info (" << jsonData.size() << " bytes)" << std::endl;
        }
    }

    // 2. 提取下载链接和digest
    std::string downloadUrl, currentDigest, banBen;
    if (!getDownloadInfoFromJson(jsonData, downloadUrl, currentDigest, banBen)) {
        std::cerr << "Failed to extract download URL and digest, banBen from the JSON data." << std::endl;
        return 1;
    }

    // 3. 比较digest是否相同
    std::cout << "downloadUrl::::::::::::::" << downloadUrl << std::endl;
    std::cout << "currentDigest::::::::::::::" << currentDigest << std::endl;
    std::cout << "banBen::::::::::::::" << banBen << std::endl;
    std::string savedDigest;
    if (readSavedDigest(savedDigest)) {
        if (savedDigest == currentDigest) {
            std::cout << "savedDigest::::::::::::::" << savedDigest << std::endl;
            std::cout << "currentDigest::::::::::::::" << currentDigest << std::endl;
            std::cout << "No need to download, digest is the same." << std::endl;
            return 0;
        }
    }
    std::cout << "savedDigest::::::::::::::" << savedDigest << std::endl;
    std::cout << "currentDigest::::::::::::::" << currentDigest << std::endl;

    // 4. 下载 .tar.gz 文件
    std::string outputFile = exeDir + "/yt-dlp.tar.gz";

    //std::cout << "\n  Downloading with manual config..." << std::endl;

    std::string commandgetfile = "curl -s -L -f -k --connect-timeout 30 -H \"User-Agent: yt-dlp-client/1.0\" \"" + downloadUrl + "\" -o \"" + outputFile + "\"";
//curl -s -L -f --connect-timeout 30 -H "User-Agent: yt-dlp-client/1.0" -k "https://github.com/yt-dlp/yt-dlp-nightly-builds/releases/download/2025.11.23.005251/yt-dlp.tar.gz" -o ./yyy.tar.gz
    std::cout << "开始下载: " << downloadUrl << std::endl;
    int result = std::system(commandgetfile.c_str());
    if (result == 0) {
    //HTTPDownloader::DownloadConfig manualConfig;
    //manualConfig.maxRetries = 5;
    //manualConfig.timeoutSeconds = 30;
    //manualConfig.verifySSL = false;  // 禁用SSL验证
    //manualConfig.headers = {
    //    {"User-Agent", "yt-dlp-client/1.0"}
    //};
    //
    //if (HTTPDownloader::downloadFile(
    //    downloadUrl,
    //    outputFile,
    //    manualConfig
    //)) {
    //if (downloadFile(downloadUrl, outputFile)) {
        std::cout << "File downloaded successfully: " << outputFile << std::endl;
        // 5. 保存新的digest
        //saveDigest(currentDigest);
            std::string command;
            #ifdef _WIN32
            command = "cmd /c del /f /q " + outputFile;
            #else
            command = "rm -rf " + outputFile + " &";
            #endif
        if (extractTarGzFile(outputFile, exeDir)) {
            system(command.c_str());
            std::cout << "Extracted successfully." << std::endl;
            // 8. 拷贝 test.sh 脚本到解压后的目录
            std::string sourceScript;
            sourceScript = exeDir + "/ss/make.sh";
            std::string sourceScript2;
            sourceScript2 = exeDir + "/ss/c.py";
            std::string destDir = exeDir + "/yt-dlp";

            std::string command2;
            #ifdef _WIN32
            command2 = "cmd /c del /f /q " + destDir;
            #else
            command2 = "rm -rf " + destDir + " &";
            #endif
            if (copyTestScript(sourceScript, destDir) && copyTestScript2(sourceScript2, destDir)) {
                // 9. 执行解压后的 test.sh 脚本
                std::string scriptPath;
                if (arg == 1) {
                    scriptPath = exeDir + "/ss/make.sh 1";
                }else{
                    scriptPath = exeDir + "/ss/make.sh";
                }
                if (executeScript(scriptPath)) {
                    std::cout << "Script executed successfully." << std::endl;
                    saveDigest(currentDigest);
                    saveV(banBen);
                    system(command2.c_str());
                    if (aig == 1) {
                        std::string newMainVersion = banBen;
                        std::string newYtDlpVersion = banBen;
                        std::string filename = "./MyFrame.mm";
                        std::string filename2 = "./hello.mm";
                        if (fileExists(filename)){
                            if (updateVersionSimple(filename, newMainVersion, newYtDlpVersion)) {
                                std::cout << "更新成功:" << filename << std::endl;
                            }
                        }
                        if (fileExists(filename2)){
                            if (updateVersionSimple(filename2, newMainVersion, newYtDlpVersion)) {
                                std::cout << "更新成功:" << filename2 << std::endl;
                            }
                        }
                    }
                } else {
                    system(command.c_str());
                    std::cerr << "Failed to execute script." << std::endl;
                }
            } else {
            	std::cerr << "Error copying maket.sh/c.py: " << std::endl;
            	system(command.c_str());
            }
        } else {
            system(command.c_str());
            std::cerr << "Failed to extract the tar.gz file." << std::endl;
            return 1;
        }
    } else {
        std::cerr << "Failed to download file." << std::endl;
        return 1;
    }

    return 0;
}
