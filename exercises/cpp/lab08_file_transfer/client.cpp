/*
 * Lab 08 – File Transfer Protocol Client (C++)
 *
 * Commands:
 *   list                  – list files on server
 *   download <filename>   – download a file from server
 *   upload <filepath>     – upload a local file to server
 *   quit                  – close connection
 *
 * Compile: g++ -o client client.cpp
 * Run:     ./client
 */

#include <iostream>
#include <fstream>
#include <string>
#include <cstring>
#include <cstdio>
#include <sys/stat.h>
#include <sys/socket.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <unistd.h>

const char* HOST       = "127.0.0.1";
const int   PORT       = 5005;
const int   BUFSIZE    = 4096;
const char* CLIENT_DIR = "client_files/";

bool send_all(int fd, const char* buf, size_t n) {
    size_t sent = 0;
    while (sent < n) {
        int r = send(fd, buf + sent, n - sent, 0);
        if (r <= 0) return false;
        sent += r;
    }
    return true;
}

void download_file(int sock_fd, const std::string& filename) {
    std::string cmd = "DOWNLOAD " + filename;
    send(sock_fd, cmd.c_str(), cmd.size(), 0);

    char hdr[256]{};
    recv(sock_fd, hdr, sizeof(hdr) - 1, 0);
    std::string header(hdr);

    if (header.substr(0, 5) == "ERROR") {
        std::cout << "[Client] " << header << "\n";
        return;
    }

    long filesize = 0;
    sscanf(hdr, "OK %ld", &filesize);

    // Signal ready
    send(sock_fd, "READY", 5, 0);

    mkdir(CLIENT_DIR, 0755);
    std::string savepath = std::string(CLIENT_DIR) + filename;
    std::ofstream f(savepath, std::ios::binary);
    char buf[BUFSIZE];
    long received = 0;
    while (received < filesize) {
        int chunk = recv(sock_fd, buf, std::min((long)BUFSIZE, filesize - received), 0);
        if (chunk <= 0) break;
        f.write(buf, chunk);
        received += chunk;
    }
    std::cout << "[Client] Downloaded '" << filename << "' (" << received << " bytes) -> " << savepath << "\n";
}

void upload_file(int sock_fd, const std::string& filepath) {
    // Get filename from path
    std::string filename = filepath.substr(filepath.find_last_of("/\\") + 1);

    struct stat st;
    if (stat(filepath.c_str(), &st) != 0) {
        std::cout << "[Client] File not found: " << filepath << "\n";
        return;
    }
    long filesize = st.st_size;

    std::string cmd = "UPLOAD " + filename;
    send(sock_fd, cmd.c_str(), cmd.size(), 0);

    // Wait for server READY
    char ack[16]{};
    recv(sock_fd, ack, 5, 0);
    if (std::string(ack, 5) != "READY") {
        std::cout << "[Client] Server not ready.\n";
        return;
    }

    // Send size header
    std::string size_hdr = "SIZE " + std::to_string(filesize) + "\n";
    send(sock_fd, size_hdr.c_str(), size_hdr.size(), 0);

    // Wait for READY again
    memset(ack, 0, sizeof(ack));
    recv(sock_fd, ack, 5, 0);
    if (std::string(ack, 5) != "READY") return;

    std::ifstream f(filepath, std::ios::binary);
    char buf[BUFSIZE];
    long sent = 0;
    while (sent < filesize) {
        f.read(buf, BUFSIZE);
        int chunk = f.gcount();
        if (!send_all(sock_fd, buf, chunk)) break;
        sent += chunk;
    }

    // Wait for DONE
    char done[8]{};
    recv(sock_fd, done, 4, 0);
    std::cout << "[Client] Upload done. Server: " << done << " (" << sent << " bytes)\n";
}

int main() {
    mkdir(CLIENT_DIR, 0755);

    int sock_fd = socket(AF_INET, SOCK_STREAM, 0);
    struct sockaddr_in addr{};
    addr.sin_family      = AF_INET;
    addr.sin_port        = htons(PORT);
    addr.sin_addr.s_addr = inet_addr(HOST);

    connect(sock_fd, (struct sockaddr*)&addr, sizeof(addr));
    std::cout << "[FTP Client] Connected to " << HOST << ":" << PORT << "\n";
    std::cout << "Commands: list | download <file> | upload <file> | quit\n\n";

    char buf[BUFSIZE];
    while (true) {
        std::string input;
        std::cout << "[Client] > ";
        std::getline(std::cin, input);
        if (input.empty()) continue;

        std::string cmd = input.substr(0, input.find(' '));
        std::string arg = (input.find(' ') != std::string::npos)
                          ? input.substr(input.find(' ') + 1) : "";

        if (cmd == "quit") {
            send(sock_fd, "QUIT", 4, 0);
            memset(buf, 0, BUFSIZE);
            recv(sock_fd, buf, 3, 0);
            std::cout << "[Client] Server: " << buf << "\n";
            break;
        } else if (cmd == "list") {
            send(sock_fd, "LIST", 4, 0);
            memset(buf, 0, BUFSIZE);
            recv(sock_fd, buf, BUFSIZE - 1, 0);
            std::cout << "[Client] Files on server:\n" << buf << "\n";
        } else if (cmd == "download") {
            if (arg.empty()) { std::cout << "Usage: download <filename>\n"; continue; }
            download_file(sock_fd, arg);
        } else if (cmd == "upload") {
            if (arg.empty()) { std::cout << "Usage: upload <filepath>\n"; continue; }
            upload_file(sock_fd, arg);
        } else {
            std::cout << "Unknown command.\n";
        }
    }

    close(sock_fd);
    std::cout << "[Client] Disconnected.\n";
    return 0;
}
